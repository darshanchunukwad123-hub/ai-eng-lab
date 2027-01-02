from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from db import get_conn, init_db

@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield
    
app= FastAPI(lifespan=lifespan)
    
class TaskIn(BaseModel):
    title: str
    

class TaskOut(BaseModel):
    id: int
    title: str
    done: bool
    

          
@app.get("/health")
def health():
    return {"status":"OK"}



@app.post("/task", response_model=TaskOut, status_code=201)
def create_task(payload: TaskIn)-> TaskOut:
    with get_conn() as conn:
        cursor = conn.execute(
            "INSERT INTO tasks (title, done) VALUES (?,0)",
            (payload.title,),
        )
        conn.commit
        task_id= cursor.lastrowid
    return TaskOut(id=task_id, title=payload.title, done=False)
   

@app.get("/tasks", response_model=list[TaskOut])
def list_tasks()-> list[TaskOut]:
    with get_conn() as conn:
        rows= conn.execute(
            "SELECT id, title, done from tasks ORDER BY id ASC"
        ).fetchall()
    return [
        TaskOut(id=row["id"], title=row["title"], done=bool(row["done"]))
        for row in rows
    ]


@app.get("/tasks/{task_id}", response_model=TaskOut)
def get_task(task_id: int)->TaskOut:
    with get_conn() as conn:
        row= conn.execute(
            "SELECT id,title, done FROM tasks WHERE id= ?",
            (task_id,),
        ).fetchone()
        
    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskOut(id=row["id"],title=row["title"],done=bool(row["done"]))
    

@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int)-> None:
    with get_conn() as conn:
        cursor= conn.execute("DELETE FROM tasks WHERE id=?",(task_id,))
        conn.commit()
    if cursor.rowcount==0:
        raise HTTPException(status_code=404,detail="Task not found")
    