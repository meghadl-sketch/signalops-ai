from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel, Field
from engine import investigate,save,history,draft,ROOT,diagnostics
app=FastAPI(title='SignalOps AI',version='4.0')
class Incident(BaseModel):
    description:str=Field(min_length=1,max_length=2000)
    log:str=Field(max_length=20000)
@app.get('/',response_class=HTMLResponse)
def home(): return (ROOT/'index.html').read_text(encoding='utf-8')
@app.get('/favicon.ico',include_in_schema=False)
def icon(): return Response((ROOT/'icon.svg').read_text(),media_type='image/svg+xml')
@app.get('/health')
def health(): return {'status':'ok','mode':'synthetic'}
@app.get('/diagnostics')
def diag(): return diagnostics()
@app.post('/incidents')
def create(item:Incident):
    report=investigate(item.description,item.log); save(report); return report
@app.get('/incidents')
def list_incidents(): return history()
@app.post('/incidents/{incident_id}/draft')
def ai_draft(incident_id:str):
    report=next((r for r in history() if r['id']==incident_id),None)
    if not report: raise HTTPException(404,'Incident not found')
    try: return {'draft':draft(report),'verified':False,'requires_confirmation':True}
    except Exception: raise HTTPException(503,'Local Ollama unavailable or generation failed')

from agent import run_agent
from engine import review
from typing import Literal
class Decision(BaseModel):
    decision:Literal['approved','rejected','reinvestigate']
@app.post('/agent/incidents')
def agent_incident(item:Incident):
    try: report=run_agent(item.description,item.log)
    except Exception as e: raise HTTPException(503,'Agent workflow unavailable: '+type(e).__name__)
    save(report); return report
@app.post('/incidents/{incident_id}/review')
def decide(incident_id:str,item:Decision):
    try: return review(incident_id,item.decision)
    except KeyError: raise HTTPException(404,'Incident not found')
    except ValueError: raise HTTPException(409,'Incident already reviewed')
