from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from .predict import predict_phishing
from app.stats.utils import increment_stat

router = APIRouter()

class EmailInput(BaseModel):
    subject: str
    body: str

@router.post("/predict")
def check_phishing(email: EmailInput):
    try:
        result = predict_phishing(email.subject, email.body)
        increment_stat("emails_analyzed")
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))