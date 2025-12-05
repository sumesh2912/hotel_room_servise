from fastapi import FastAPI
from pydantic import BaseModel
from agent import run_agent

app = FastAPI(title="Hotel Room Service Agent")

class Query(BaseModel):
    query: str
    guest_id: str

@app.get("/")
def home():
    return {
        "status": "Hotel Room Service Agent Running",
        "features": [
            "Natural language order processing",
            "Menu availability checking",
            "Dietary preference handling"
        ]
    }

@app.post("/ask")
def ask_agent(data: Query):
    """
    Process guest queries
    
    Example:
    {
        "query": "Do you have margherita pizza?",
        "guest_id": "room101"
    }
    """
    result = run_agent(data.query, data.guest_id)
    return {"response": result}