from fastapi import FastAPI, APIRouter
from pydantic import BaseModel, Field
import pandas as pd
import joblib

from taxipred.utils.constants import MODEL_PATH


app = FastAPI(title="Taxi Prediction API")
router = APIRouter(prefix="/api/taxi/v1")

model = joblib.load(MODEL_PATH)


class TaxiInput(BaseModel):
    Trip_Distance_km: float = Field(gt=0)
    Trip_Duration_Minutes: float = Field(gt=0)
    Passenger_Count: int = Field(ge=1, le=6)
    Time_of_Day: str


class PredictionOutput(BaseModel):
    predicted_price: float


@router.post("/predict", response_model=PredictionOutput)
def predict_price(payload: TaxiInput):
    x = pd.DataFrame(payload.model_dump(), index=[0])
    pred = model.predict(x)
    return {"predicted_price": float(pred[0])}


@router.get("/health")
def health():
    return {
        "status": "ok",
        "model_path": str(MODEL_PATH),
    }


app.include_router(router)
