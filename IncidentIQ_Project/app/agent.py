
import json
import httpx

from .config import GROQ_API_KEY, GROQ_MODEL
from . import db
from .memory import HindsightMemory

memory = HindsightMemory()


async def investigate(data):
    query = f"{data['service']} {data['symptoms']} {data.get('logs', '')}"

    matches = db.find_similar(query)

    hindsight = {
        "mode": "local-demo",
        "memories": []
    }

    try:
        hindsight = await memory.recall(query)
    except Exception as e:
        hindsight = {
            "mode": "hindsight-error",
            "error": str(e),
            "memories": []
        }

    if GROQ_API_KEY:
        prompt = (
            "You are a cautious SRE incident-response agent. "
            "Analyze the incident and return ONLY valid JSON with these keys: "
            "likely_root_cause, confidence, evidence, safe_next_steps, "
            "prevention, related_memory. "
            "Evidence, safe_next_steps and prevention must be arrays. "
            "Never claim to have executed a fix. "
            "Never recommend destructive action without approval.\n"
            f"Incident: {data}\n"
            f"Prior incidents: {matches}\n"
            f"Hindsight recall: {hindsight}"
        )

        try:
            async with httpx.AsyncClient(timeout=45) as client:
                response = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {GROQ_API_KEY}"
                    },
                    json={
                        "model": GROQ_MODEL,
                        "messages": [
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ],
                        "temperature": 0.2
                    }
                )

                response.raise_for_status()

                answer = response.json()["choices"][0]["message"]["content"]

                answer = answer.strip()

                # Remove Markdown code fences if present
                if answer.startswith("```"):
                    answer = answer.split("\n", 1)[1]
                    answer = answer.rsplit("```", 1)[0].strip()

                analysis = json.loads(answer)

                return {
                    "analysis": analysis,
                    "memory_mode": hindsight.get("mode", "local-demo"),
                    "matched_incidents": matches
                }

        except Exception as e:
            llm_error = str(e)

    else:
        llm_error = (
            "GROQ_API_KEY is not set; "
            "deterministic demo analysis is being used."
        )

    # Fallback analysis if Groq is unavailable
    if matches:
        m = matches[0]

        analysis = {
            "likely_root_cause": m["root_cause"],
            "confidence": "medium",
            "evidence": [
                f"Similar incident {m['id']} affected {m['service']}.",
                "Current symptoms/logs overlap with stored incident details."
            ],
            "safe_next_steps": [
                f"Compare current settings with incident {m['id']}.",
                f"Validate the previous resolution: {m['resolution']}",
                "Check service health and recent changes before making modifications."
            ],
            "prevention": [
                "Add monitoring for the confirmed failure mode.",
                "Store the verified outcome after remediation."
            ],
            "related_memory": f"Recalled incident {m['id']}: {m['title']}"
        }

    else:
        analysis = {
            "likely_root_cause": (
                "Not enough historical evidence to identify a confirmed root cause."
            ),
            "confidence": "low",
            "evidence": [
                "No sufficiently similar incident was found in local incident history."
            ],
            "safe_next_steps": [
                "Check service and dependency health.",
                "Inspect the earliest relevant error in the logs.",
                "Compare the latest deployment/configuration with the last known-good version.",
                "Check connection, timeout, resource and permission limits."
            ],
            "prevention": [
                "Record the verified root cause and successful resolution.",
                "Create an alert or regression test for the confirmed failure mode."
            ],
            "related_memory": "No matching incident found."
        }

    return {
        "analysis": analysis,
        "memory_mode": hindsight.get("mode", "local-demo"),
        "matched_incidents": matches,
        "notice": llm_error
    }
