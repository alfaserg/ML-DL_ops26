import os
import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel

# загрузка модели
MODEL_PATH = '/models/model.pkl'
pipeline = joblib.load(MODEL_PATH)
print('Модель загружена')

app = FastAPI()

class PredictRequest(BaseModel):
    latitude: float
    longitude: float
    accommodates: int
    bathrooms: float | None = None
    bedrooms: float | None = None
    beds: float | None = None
    minimum_nights: float
    neighbourhood_cleansed: object
    property_type: object
    room_type: object

@app.post('/predict')
def predict(request: PredictRequest):
    input_data = pd.DataFrame([request.model_dump()])
    pred_log = pipeline.predict(input_data)[0]
    pred_price = np.expm1(pred_log)
    return {'pred_price': float(pred_price)}