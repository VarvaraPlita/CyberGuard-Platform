from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.phishing_detector.routes import router as phishing_router
from app.email_breach_checker.routes import router as breach_router
from app.threat_analyzer.routes import router as threat_router
from app.url_sandbox.routes import router as sandbox_router
from app.auth.routes import router as auth_router
from app.stats.routes import router as stats_router

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(phishing_router, prefix="/phishing")
app.include_router(breach_router, prefix="/breach")
app.include_router(threat_router)
app.include_router(sandbox_router)
app.include_router(auth_router)
app.include_router(stats_router)