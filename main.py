from fastapi import FastAPI, Depends, HTTPException
from schemas import Todo as TodoSchema, TodoCreate # Import the Pydantic model for request validation and response serialization 
from sqlalchemy.orm import Session 
from database import SessionLocal, Base, engine
from models import Todo # Import the SQLAlchemy model for database operations 
Base.metadata.create_all(bind = engine)

app = FastAPI() 
# Dependency to get DB session
 
def get_db(): 
    db = SessionLocal() 
    try: 
        yield db 
    finally: db.close() 

#POST - Create TODO 
@app.post("/todos",response_model=TodoSchema) 

def create(todo: TodoCreate, db: Session = Depends(get_db)):
    
    db_todo = Todo(**todo.dict()) 
    db.add(db_todo) # Add the new TODO item to the database session 
    db.commit() 
    db.refresh(db_todo) # Refresh the instance to get the generated ID and other fields 
    return db_todo # Return the created TODO item as a response

#GET - All TODOs
@app.get("/todos", response_model=list[TodoSchema])
def read_todos(db: Session = Depends(get_db)):
    return db.query(Todo).all() # Query the database for all TODO items and return them as a list

#GET - Get Single TODO
@app.get("/todos/{todo_id}", response_model=TodoSchema)
def read_todo(todo_id: int, db: Session = Depends(get_db)):
    todo =  db.query(Todo).filter(Todo.id == todo_id).first() # Query the database for a single TODO item by ID and return it
    if not todo:
        raise HTTPException(status_code=404, detail="Todo Not Found") 
    return todo

# PUT - Update todo
@app.put("/todos/{todo_id}", response_model=TodoSchema)
def update_todo(todo_id: int, updated: TodoCreate, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first() 
    if not todo:
        raise HTTPException(status_code=404, detail="Todo Not Found")
    for key, value in updated.dict().items():
        setattr(todo, key, value) 
    db.commit()
    db.refresh(todo)
    return todo

# DELETE - Delete TODO
@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo Not Found")  
    db.delete(todo)
    db.commit() 
    return {"detail": "Todo Deleted Success"}  