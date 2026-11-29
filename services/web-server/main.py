import os
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import httpx
from confluent_kafka import KafkaException
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from producer import create_producer, publish_purchase
from pydantic import BaseModel, Field

ITEMS = {
    "laptop": {
        "item_name": "Laptop",
        "unit_price_agorot": 350000,
    },
    "keyboard": {
        "item_name": "Keyboard",
        "unit_price_agorot": 25000,
    },
    "mouse": {
        "item_name": "Mouse",
        "unit_price_agorot": 12000,
    },
}


class BuyRequest(BaseModel):
    item_id: str
    quantity: int = Field(gt=0, le=100)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.producer = create_producer()
    app.state.http_client = httpx.Client(
        base_url=os.environ["BACKEND_API_URL"],
        timeout=10.0,
    )

    try:
        yield
    finally:
        app.state.http_client.close()
        app.state.producer.flush(6)


app = FastAPI(
    title="Purchase Web Server",
    lifespan=lifespan,
)


@app.get("/api/items")
def get_items():
    return [{"item_id": item_id, **item} for item_id, item in ITEMS.items()]


@app.post("/api/buy", status_code=202)
def buy(request: BuyRequest):
    item = ITEMS.get(request.item_id)

    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")

    purchase = {
        "purchase_id": str(uuid4()),
        "item_id": request.item_id,
        "item_name": item["item_name"],
        "quantity": request.quantity,
        "unit_price_agorot": item["unit_price_agorot"],
        "created_at": datetime.now(UTC).isoformat(),
    }

    try:
        publish_purchase(app.state.producer, purchase)
    except (KafkaException, BufferError, TimeoutError) as exc:
        raise HTTPException(
            status_code=503,
            detail="Purchase delivery could not be confirmed",
        ) from exc

    return {
        "status": "accepted",
        "purchase_id": purchase["purchase_id"],
    }


@app.get("/api/purchases")
def get_all_bought_items():
    try:
        response = app.state.http_client.get("/purchases")
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=503,
            detail="Backend unavailable",
        ) from exc


@app.get("/healthz")
def health():
    return {"status": "healthy"}


app.mount(
    "/",
    StaticFiles(
        directory=Path(__file__).resolve().parent / "static",
        html=True,
    ),
    name="frontend",
)
