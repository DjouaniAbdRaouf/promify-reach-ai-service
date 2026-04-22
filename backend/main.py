from fastapi import FastAPI
from backend.core.database import Base, engine
from backend.routes import leads, ai, email

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Promify Outreach System")

app.include_router(leads.router, prefix="/leads", tags=["Leads"])
app.include_router(ai.router, prefix="/ai", tags=["AI"])
app.include_router(email.router, prefix="/emails", tags=["Email"])

@app.get("/")
def root():
    return {"message": "Backend running"}