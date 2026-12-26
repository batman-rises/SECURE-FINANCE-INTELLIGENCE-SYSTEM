

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import APP_NAME, APP_VERSION
from app.database import client, db
from app.auth.routes import router as auth_router
from app.institutions.routes import router as institutions_router
from app.institutions.data_routes import router as institution_data_router
from app.transactions.routes import router as transactions_router
from app.transactions.prediction_routes import router as prediction_router
from app.transactions.risk_routes import router as risk_router
from app.simulation.routes import router as simulation_router

app = FastAPI(
    title=APP_NAME,
    description="Secure Finance Intelligence System",
    version=APP_VERSION
)


# Configure CORS to allow requests from the local and deployed frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://secure-finance-intelligence-system.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register the application's API routers.
# Register authentication, institution management and institution data APIs.
app.include_router(auth_router)
app.include_router(institutions_router)
app.include_router(institution_data_router)

# Register transaction data APIs.
app.include_router(transactions_router)
app.include_router(prediction_router)

# Register institutional risk analysis APIs.
app.include_router(risk_router)

# Register financial risk simulation APIs.
app.include_router(simulation_router)

@app.get("/")
def root():
    return {"message": "SFIS API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/db-test")
def database_test():
    try:
        client.admin.command("ping")

        return {
            "status": "connected",
            "database": db.name
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
