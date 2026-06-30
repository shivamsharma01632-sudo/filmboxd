from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,Field
from typing import Annotated
import json
from pathlib import Path

app=FastAPI()
FILE_PATH=Path(__file__).with_name("custnifo.json")
#we will be saving the data only having two class parameters

class data1(BaseModel):
    id:Annotated[str,Field(...,description="patient_id")]
    name:Annotated[str,Field(...,description="Entering the name of the user")]
    number:Annotated[int, Field(...,description="Entering the mobile number of the user")]

def writer(data:dict):
    _=data
    with open(FILE_PATH,"w") as r:
        json.dump(data,r,indent=4)

def reader():
    try:
        with open(FILE_PATH,"r") as r:
            content=r.read()
            data=json.loads(content)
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
    

