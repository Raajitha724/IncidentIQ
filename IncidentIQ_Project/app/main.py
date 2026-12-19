from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from . import db
from .agent import investigate, memory
ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="IncidentIQ", version="1.0.0")
app.mount("/static",StaticFiles(directory=ROOT/"static"),name="static")
class Incident(BaseModel):
    title:str=Field(min_length=3); service:str=Field(min_length=2)
    severity:str="HIGH"; symptoms:str=Field(min_length=5); logs:str=""
    root_cause:str=Field(min_length=3); resolution:str=Field(min_length=3)
class Query(BaseModel):
    service:str; severity:str="HIGH"; symptoms:str; logs:str=""
@app.on_event("startup")
def startup(): db.init_db()
@app.get("/")
def home(): return FileResponse(ROOT/"static"/"index.html")
@app.get("/api/health")
def health(): return {"status":"ok","hindsight_configured":memory.configured}
@app.get("/api/incidents")
def incidents(): return db.list_incidents()
@app.post("/api/incidents")
async def create(x:Incident):
    item=db.add_incident(x.model_dump())
    try: status=await memory.retain(item)
    except Exception as e: status={"mode":"hindsight-error","error":str(e)}
    return {"incident":item,"memory":status}
@app.post("/api/analyze")
async def analyze(x:Query): return await investigate(x.model_dump())
@app.get("/api/incidents/{iid}")
def get_one(iid):
    x=db.get_incident(iid)
    if not x: raise HTTPException(404,"Incident not found")
    return x
