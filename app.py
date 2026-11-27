import joblib
from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator
from pydantic import BaseModel, Field

artifact = joblib.load("model.joblib")
model = artifact["model"]
target_names = artifact["target_names"]

app = FastAPI(title="Iris API")
Instrumentator().instrument(app).expose(app)

class IrisInput(BaseModel):
    sepal_length: float = Field(gt=0, lt=20)
    sepal_width: float = Field(gt=0, lt=20)
    petal_length: float = Field(gt=0, lt=20)
    petal_width: float = Field(gt=0, lt=20)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(data: IrisInput):
    features = [[
        data.sepal_length,
        data.sepal_width,
        data.petal_length,
        data.petal_width,
    ]]
    cls = int(model.predict(features)[0])
    return {"class": cls, "species": target_names[cls]}
