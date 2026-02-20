import os
import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from groq import AsyncGroq
from dotenv import load_dotenv

# Load local .env variables
load_dotenv() 

app = FastAPI(title="Groq NER Extraction API")

# Grab the API_KEY from your .env file
API_KEY = os.getenv("API_KEY")

# Initialize the Groq Async Client
# Fallback dummy key prevents the app from crashing on startup if .env is missing
client = AsyncGroq(api_key=API_KEY or "DUMMY_KEY")

class TextRequest(BaseModel):
    text: str

@app.post("/v1/extract-persons")
async def extract_persons(request: TextRequest):
    if not API_KEY:
        raise HTTPException(status_code=500, detail="API_KEY is not set in the environment.")
    
    system_prompt = (
        "You are an expert Named Entity Recognition (NER) system. "
        "Extract only the names of actual, individual persons from the text.\n\n"
        "CRITICAL RULES:\n"
        "1. DO NOT extract names that are part of a location, building, or street (e.g., 'Newton Road', 'Chomsky Hall').\n"
        "2. DO NOT extract names used as mathematical concepts, algorithms, or products (e.g., 'Einstein sum', 'Darwin OS').\n"
        "3. DO NOT extract names when the text explicitly states the entity is NOT that person, or uses the name purely as a label comparison (e.g., \"not 'Isaac Newton'\", \"ikke om Albert Einstein\").\n"
        "4. DO extract actual people who are involved, quoted, or actively referenced as individuals.\n\n"
        "Always respond with a valid JSON object containing exactly one key 'persons', "
        "which is a list of strings representing the extracted names."
    )
    
    try:
        # Request completion from Groq's Llama 3 model
        response = await client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": request.text}
            ],
            response_format={"type": "json_object"}, # Forces valid JSON output
            temperature=0.0 # Low temperature for analytical consistency
        )
        
        # Parse the output
        llm_output = response.choices[0].message.content
        result = json.loads(llm_output)
        
        # Fallback validation to ensure the 'persons' key exists
        if "persons" not in result or not isinstance(result["persons"], list):
            return {"persons": []}
            
        return result

    except Exception as e:
        print(f"Groq API Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to process text via Groq.")

@app.get("/health")
async def health():
    return {"status": "ok"}