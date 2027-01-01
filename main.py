from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI()

class TaskIn(BaseModel):
    title: str = Field(min_length=1)
    priority: int = Field(ge=1, le=5)
    
class TaskOut(TaskIn):
    id: int
    
tasks: list[TaskOut] = []
next_id = 1
          
@app.get("/health")
def health():
    return {"status":"OK"}

# @app.post("/task")
# def create_task(task:TaskIn):
#     return {"received":task.model_dump()}

@app.post("/task", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(task: TaskIn):
    global next_id
    created = TaskOut(id=next_id, **task.model_dump())
    next_id += 1
    tasks.append(created)
    return created

@app.get("/tasks", response_model=list[TaskOut])
def list_tasks():
    return tasks


@app.get("/tasks/{task_id}", response_model=TaskOut)
def get_task(task_id: int):
    for task in tasks:
        if task.id == task_id:
            return task
    raise HTTPException(status_code=404, detail="Task not found")


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int):
    for i, task in enumerate(tasks):
        if task.id == task_id:
            tasks.pop(i)
            return
    raise HTTPException(status_code=404, detail="Task not found")
        