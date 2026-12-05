import os
from typing import Any, Dict, List

import pandas as pd
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, '../../../datasets/breached_emails.csv')
df = pd.read_csv(DATA_PATH)

# XposedOrNot endpoints
XON_CHECK_URL = "https://api.xposedornot.com/v1/check-email/{email}"
XON_ANALYTICS_URL = "https://api.xposedornot.com/v1/breach-analytics"

# Optional toggle
USE_XON_API = os.getenv("USE_XON_API", "true").lower() == "true"
REQUEST_TIMEOUT = int(os.getenv("BREACH_API_TIMEOUT", "10"))

# Load CSV once
try:
    df = pd.read_csv(DATA_PATH)
    if "email" in df.columns:
        df["email"] = df["email"].astype(str).str.strip().str.lower()
except Exception:
    df = pd.DataFrame(columns=["email", "platform", "leaked_data", "breach_date"])


def _normalize_email(email: str) -> str:
    return (email or "").strip().lower()


def _local_breach_check(email: str) -> Dict[str, Any]:
    """Check the local synthetic/CSV dataset."""
    normalized_email = _normalize_email(email)

    if not normalized_email or df.empty or "email" not in df.columns:
        return {
            "breached": False,
            "details": [],
            "source": "local_dataset"
        }

    breaches = df[df["email"] == normalized_email].copy()

    if breaches.empty:
        return {
            "breached": False,
            "details": [],
            "source": "local_dataset"
        }

    # keep only available columns
    wanted_cols = [col for col in ["platform", "leaked_data", "breach_date"] if col in breaches.columns]
    if not wanted_cols:
        return {
            "breached": True,
            "details": [],
            "source": "local_dataset"
        }

    breaches = breaches[wanted_cols].drop_duplicates()

    details = []
    for _, row in breaches.iterrows():
        details.append({
            "platform": row.get("platform"),
            "domain": None,
            "breach_date": row.get("breach_date"),
            "exposed_data": row.get("leaked_data"),
            "description": None,
            "references": [],
            "xposed_records": None,
            "risk_level": None,
            "source": "local_dataset"
        })

    return {
        "breached": len(details) > 0,
        "details": details,
        "source": "local_dataset"
    }


def _xon_check_email(email: str) -> List[str]:
    """
    Calls /check-email and returns a list of breach names if found.
    Docs show:
    - breach found => {"breaches": [[...]]}
    - not found => {"Error":"Not found"}
    """
    try:
        response = requests.get(
            XON_CHECK_URL.format(email=email),
            timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

        raw_breaches = data.get("breaches", [])
        if raw_breaches and isinstance(raw_breaches, list):
            first = raw_breaches[0]
            if isinstance(first, list):
                return [str(x).strip() for x in first if str(x).strip()]
        return []
    except Exception:
        return []


def _xon_breach_analytics(email: str) -> List[Dict[str, Any]]:
    """
    Calls /breach-analytics and extracts exposed breach details.
    Docs mention ExposedBreaches with fields such as:
    breached entity name, domain, exposed data, year, references, records, etc.
    """
    try:
        response = requests.get(
            XON_ANALYTICS_URL,
            params={"email": email},
            timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

        exposed = data.get("ExposedBreaches", [])
        if not isinstance(exposed, list):
            return []

        details = []
        for item in exposed:
            details.append({
                "platform": item.get("breach") or item.get("name"),
                "domain": item.get("domain"),
                "breach_date": item.get("xposed_date") or item.get("breached_date"),
                "exposed_data": item.get("xposed_data"),
                "description": item.get("details"),
                "references": item.get("references") if isinstance(item.get("references"), list) else (
                    [item.get("references")] if item.get("references") else []
                ),
                "xposed_records": item.get("xposed_records"),
                "risk_level": item.get("password_risk"),
                "source": "xposedornot"
            })
        return details

    except Exception:
        return []


def _merge_details(local_details: List[Dict[str, Any]], api_details: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Merge local + API results and deduplicate mostly by platform/domain/date/source.
    """
    merged = []
    seen = set()

    for item in local_details + api_details:
        key = (
            (item.get("platform") or "").strip().lower(),
            (item.get("domain") or "").strip().lower() if item.get("domain") else "",
            str(item.get("breach_date") or "").strip().lower(),
            (item.get("source") or "").strip().lower()
        )
        if key in seen:
            continue
        seen.add(key)
        merged.append(item)

    return merged


def check_email_breach(email: str) -> Dict[str, Any]:
    """
    Hybrid breach check:
    1) local CSV dataset
    2) XposedOrNot free API
    3) normalized merged response
    """
    normalized_email = _normalize_email(email)
    if not normalized_email:
        return {
            "email": "",
            "breached": False,
            "sources_checked": [],
            "details": [],
            "message": "Invalid email input"
        }

    local_result = _local_breach_check(normalized_email)
    local_details = local_result.get("details", [])

    api_details: List[Dict[str, Any]] = []
    xon_breach_names: List[str] = []

    if USE_XON_API:
        xon_breach_names = _xon_check_email(normalized_email)
        api_details = _xon_breach_analytics(normalized_email)

        # fallback: if analytics returns nothing but check-email found breach names,
        # still return minimal entries
        if xon_breach_names and not api_details:
            api_details = [
                {
                    "platform": breach_name,
                    "domain": None,
                    "breach_date": None,
                    "exposed_data": None,
                    "description": None,
                    "references": [],
                    "xposed_records": None,
                    "risk_level": None,
                    "source": "xposedornot"
                }
                for breach_name in xon_breach_names
            ]

    details = _merge_details(local_details, api_details)

    sources_checked = ["local_dataset"]
    if USE_XON_API:
        sources_checked.append("xposedornot")

    return {
        "email": normalized_email,
        "breached": len(details) > 0,
        "sources_checked": sources_checked,
        "details": details
    }