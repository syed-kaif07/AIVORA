from fastapi import FastAPI
from app.api.auth import router as auth_router
from app.api.users import router as users_router
from app.api.consent import router as consent_router

# Initialize FastAPI App
app = FastAPI(
    title="Aivora API",
    description="Backend API with Auth + RBAC and SQLAlchemy models setup.",
    version="0.1.0"
)

# Include Routers
app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
app.include_router(users_router, prefix="/users", tags=["Users"])
app.include_router(consent_router, prefix="/consent", tags=["Consent"])

@app.get("/")
def read_root():
    return {
        "status": "online",
        "message": "Welcome to Aivora API. Please refer to /docs for API documentation."
    }
