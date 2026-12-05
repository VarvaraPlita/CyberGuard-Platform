import os
import tempfile
import traceback
from typing import Any, Dict

from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel

from app.url_sandbox.utils import analyze_url, analyze_urls_from_csv
from app.stats.utils import increment_stat

router = APIRouter()

class URLRequest(BaseModel):
    url: str

@router.post("/url-sandbox/analyze")
def analyze_single_url(request: URLRequest) -> Dict[str, Any]:
    try:
        result = analyze_url(request.url)
        increment_stat("urls_analyzed")
        return result
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/url-sandbox/upload-csv")
def analyze_csv(file: UploadFile = File(...)) -> Dict[str, Any]:
    tmp_path = None
    try:
        if not file or not file.filename:
            raise HTTPException(status_code=422, detail="CSV file is required.")

        if not file.filename.lower().endswith(".csv"):
            raise HTTPException(status_code=422, detail="Only CSV files are allowed.")

        suffix = os.path.splitext(file.filename)[1] or ".csv"

        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp_path = tmp.name
            tmp.write(file.file.read())

        results = analyze_urls_from_csv(tmp_path)

        for _ in results:
            increment_stat("urls_analyzed")

        return {"results": results}

    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        try:
            if tmp_path and os.path.exists(tmp_path):
                os.remove(tmp_path)
        except Exception:
            pass