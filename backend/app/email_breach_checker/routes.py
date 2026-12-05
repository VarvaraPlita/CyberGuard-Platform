from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr

from app.email_breach_checker.utils import check_email_breach
from app.stats.utils import increment_stat

router = APIRouter()


class EmailCheckRequest(BaseModel):
    email: EmailStr


@router.post("/check_email_breach")
def check_breach(request: EmailCheckRequest):
    try:
        result = check_email_breach(request.email)
        increment_stat("breach_checks")
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Breach check failed: {str(e)}")


@router.get("/check_email_breach")
def check_breach_get(email: EmailStr):
    try:
        result = check_email_breach(str(email))
        increment_stat("breach_checks")
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Breach check failed: {str(e)}")