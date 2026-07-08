from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Annotated
import json
from pathlib import Path
import concurrent.futures
import bcrypt
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="./"), name="static")

FILE_PATH = Path(__file__).with_name("custnifo.json")

class data1(BaseModel):
    id: Annotated[str, Field(..., description="patient_id")]
    name: Annotated[str, Field(..., description="Entering the name of the user")]
    number: Annotated[int, Field(..., description="Entering the mobile number of the user")]

class User(BaseModel):
    username: str
    password: str

# In-memory user database (replace with a real database in production)
users_db = {}

def writer(data: dict):
    _ = data
    with open(FILE_PATH, "w") as r:
        json.dump(data, r, indent=4)

def reader():
    try:
        with open(FILE_PATH, "r") as r:
            content = r.read()
            data = json.loads(content)
            return data
    except FileNotFoundError:
        return {}

@app.post("/create")
def creation(user: data1):
    all_data = reader()
    user_id = user.id
    user_dict = user.model_dump(exclude={'id'})
    all_data[user_id] = user_dict
    writer(all_data)
    return {"message": "Data entered successfully"}


@app.get("/view")
def view():
    return reader()

@app.put("/add/{id}") 
def user(id: str, model: data1):

    header = reader()

    if id not in header:
        raise HTTPException(status_code=404, detail="ID not found")
        
    updated_data = model.model_dump(exclude={'id'})
    
    # 4. Overwrited the specific record in your memory dictionary
    header[id] = updated_data
    
    # 5. Write the entire updated dataset back to the file ONCE
    writer(header)
        
    return {"status": "success", "updated_item": header[id]}

@app.delete("/delete/{id}")
def delete(id:str):
    data=reader()
    if id not in str(data):
        raise HTTPException(status_code=404,detail="Patient not found")
    else:
        del data[id]
        writer(data)
        return "Patient deleted successfully"
    
@app.post("/signup")
def signup(user: User):
    if user.username in users_db:
        raise HTTPException(status_code=400, detail="Username already registered")
    hashed_password = hash_passwords(user.password)
    users_db[user.username] = hashed_password
    return {"message": "User registered successfully"}

@app.post("/login")
def login(user: User):
    stored_hashed_password = users_db.get(user.username)
    if not stored_hashed_password or not verify_passwords(user.password, stored_hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"message": "Login successful", "token": "fake-jwt-token"}  # In a real app, generate a JWT

#Password hashing and verification functions
def hash_passwords(password:str)-> str:
    password_bytes=password.encode("utf-8")
    salt=bcrypt.gensalt()
    hashed=bcrypt.hashpw(password_bytes,salt)
    return hashed.decode("utf-8")
def verify_passwords(password:str, hashed:str)->bool:
    return bcrypt.checkpw(password.encode('utf-8'),hashed.encode('utf-8'))

@app.get("/", response_class=HTMLResponse)
async def read_root():
    with open("index.html", "r") as f:
        return f.read()

# A protected endpoint (example)
@app.get("/protected")
def protected_route():
    # In a real application, you'd use FastAPI's dependency injection
    # to check for a valid token here.
    return {"message": "This is a protected resource! You are authenticated."}

