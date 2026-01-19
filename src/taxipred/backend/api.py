from fastapi import FastAPI, APIRouter
from pydantic import BaseModel, Field
import pandas as pd
import joblib

from taxipred.utils.constants import MODEL_PATH
from taxipred.backend.google_maps import get_route, GoogleMapsError


app = FastAPI(title="Taxi Prediction API")
router = APIRouter(prefix="/api/taxi/v1")

model = joblib.load(MODEL_PATH)


class TaxiInput(BaseModel):
    Trip_Distance_km: float = Field(gt=0)
    Trip_Duration_Minutes: float = Field(gt=0)
    Passenger_Count: int = Field(ge=1, le=6)
    Time_Of_Day: str


class PredictionOutput(BaseModel):
    predicted_price: float


class RouteRequest(BaseModel):
    origin: str
    destination: str


@router.post("/predict", response_model=PredictionOutput)
def predict_price(payload: TaxiInput):
    x = pd.DataFrame(payload.model_dump(), index=[0])
    pred = model.predict(x)
    return {"predicted_price": float(pred[0])}


@router.post("/route")
async def route(payload: RouteRequest):
    try:
        data = await get_route(origin=payload.origin, destination=payload.destination)
        return {
            "distance_km": round(data["distance_meters"] / 1000, 2),
            "duration_minutes": round((data["duration_seconds"] or 0) / 60, 1),
            "polyline": data["polyline"],
        }
    except GoogleMapsError as e:
        return {"error": str(e)}


@router.get("/health")
def health():
    return {
        "status": "ok",
        "model_path": str(MODEL_PATH),
    }


app.include_router(router)
