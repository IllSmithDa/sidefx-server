from fastapi import FastAPI
from app.routes import medication, user, suggestions
from app.db import Base, engine
from fastapi.middleware.cors import CORSMiddleware

# Initialize FastAPI app
app = FastAPI(title="SideFX FastAPI Backend")
ALLOWED_ORIGINS = [
    "http://localhost:3000",    # Next dev
    "http://127.0.0.1:3000",
    # add production site here, e.g. "https://app.s
    # idefx.ai"
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,   # or ["*"] in throwaway dev only
    allow_credentials=True,          # needed if you use cookies/auth
    allow_methods=["GET","POST","PUT","PATCH","DELETE","OPTIONS"],
    allow_headers=["*"],             # or be explicit
    expose_headers=["*"],            # optional: which headers JS can read
    max_age=600,                     # cache preflight 10 minutes
)


# Create database tables
Base.metadata.create_all(bind=engine)

# Include routers for medications and users
app.include_router(medication.router, prefix="/medications", tags=["medications"])
app.include_router(user.router, prefix="/users", tags=["users"])
app.include_router(suggestions.router, prefix="/suggestions", tags=["suggestions"])