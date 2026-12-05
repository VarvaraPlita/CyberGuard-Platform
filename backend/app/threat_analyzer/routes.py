from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.threat_analyzer.utils import analyze_threat
from app.stats.utils import increment_stat

router = APIRouter()

class ThreatInput(BaseModel):
    description: str

@router.post("/threat/analyze", summary="Analyze Threat Endpoint", tags=["Threat Analysis"])
def analyze_threat_endpoint(input_data: ThreatInput):
    try:
        result = analyze_threat(input_data.description)
        increment_stat("threat_analyses")
        return {"analysis": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))