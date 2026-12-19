import httpx
from .config import HINDSIGHT_BASE_URL, HINDSIGHT_API_KEY, HINDSIGHT_BANK_ID

class HindsightMemory:
    # Hindsight HTTP adapter. Confirm endpoint/payload details for the Hindsight deployment/version you use.
    def __init__(self):
        self.base, self.key, self.bank = HINDSIGHT_BASE_URL, HINDSIGHT_API_KEY, HINDSIGHT_BANK_ID
    @property
    def configured(self):
        return bool(self.key)
    def headers(self):
        h = {"Content-Type":"application/json"}
        if self.key: h["Authorization"] = f"Bearer {self.key}"
        return h
    async def retain(self, incident):
        if not self.configured:
            return {"mode":"local-demo","detail":"Hindsight not configured; local SQLite incident history is used."}
        text = (f"Incident {incident['id']} | Service: {incident['service']} | Severity: {incident['severity']}\n"
                f"Symptoms: {incident['symptoms']}\nLogs: {incident['logs']}\n"
                f"Root cause: {incident['root_cause']}\nResolution: {incident['resolution']}")
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.post(f"{self.base}/v1/default/banks/{self.bank}/memories",
                json={"bank_id":self.bank,"text":text}, headers=self.headers())
            r.raise_for_status()
            return {"mode":"hindsight","detail":r.json()}
    async def recall(self, query):
        if not self.configured: return {"mode":"local-demo","memories":[]}
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.post(f"{self.base}/v1/default/banks/{self.bank}/memories/recall",
                json={"query":query,"bank_id":self.bank,"max_tokens":1200}, headers=self.headers())
            r.raise_for_status()
            return {"mode":"hindsight","memories":r.json()}
