from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routes import assets, software

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Vendor Risk Web App",
    description="Vendor risk management with software inventory and CVE scanning",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(software.router)
app.include_router(assets.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
