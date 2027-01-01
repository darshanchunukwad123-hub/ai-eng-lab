from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()

class TaskIn(BaseModel):
    title: str = Field(min_length=1)
    priority: int = Field(ge=1, le=5)
    
@app.get("/health")
def health():
    return {"status":"OK"}

@app.post("/task")
def create_task(task:TaskIn):
    return {"received":task.model_dump()}
        