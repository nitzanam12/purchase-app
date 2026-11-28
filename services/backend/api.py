from contextlib import asynccontextmanager

from database import create_client, get_collection
from fastapi import FastAPI, HTTPException
from models import Purchase
from pymongo.errors import PyMongoError


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.mongo_client = create_client()
    app.state.collection = get_collection(app.state.mongo_client)

    try:
        yield
    finally:
        app.state.mongo_client.close()


app = FastAPI(
    title="Purchase Backend API",
    lifespan=lifespan,
)


@app.get("/purchases", response_model=list[Purchase])
def get_purchases():
    try:
        return list(app.state.collection.find({}, {"_id": 0}))
    except PyMongoError:
        raise HTTPException(status_code=503, detail="Database unavailable")


@app.get("/healthz")
def health():
    return {"status": "healthy"}


@app.get("/readyz")
def readiness():
    try:
        app.state.mongo_client.admin.command("ping")
        return {"status": "ready"}
    except PyMongoError:
        raise HTTPException(status_code=503, detail="Database unavailable")
