import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai
from supabase import create_client

load_dotenv()

app = FastAPI()

# Allow your frontend to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

ai_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
db = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

class PromptRequest(BaseModel):
    question: str

@app.post("/ask")
def ask_ai(req: PromptRequest):
    # 1. Ask Gemini
    response = ai_client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"Explain this clearly in 4 bullet points:\n{req.question}"
    )
    answer_text = response.text

    # 2. Save to Supabase Database
    db.table("history").insert({
        "question": req.question,
        "answer": answer_text
    }).execute()

    # 3. Return to Frontend
    return {"answer": answer_text}

@app.get("/history")
def get_history():
    data = db.table("history").select("*").order("id", desc=True).limit(5).execute()
    return {"items": data.data}
