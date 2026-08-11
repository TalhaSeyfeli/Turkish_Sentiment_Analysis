from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import json
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
import os
import uuid
import chromadb
from chromadb.utils import embedding_functions
import re
from pathlib import Path
app = FastAPI(title="Türkçe Duygu Analizi API")

# Setup directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.abspath(os.path.join(BASE_DIR, "..", "Model"))
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
CHROMA_DB_DIR = os.path.join(BASE_DIR, "chroma_db")

# Mount static and templates
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

# Initialize ChromaDB
print("Initializing ChromaDB and embedding model...")
chroma_client = chromadb.PersistentClient(path=CHROMA_DB_DIR)
emb_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="paraphrase-multilingual-MiniLM-L12-v2")
collection = chroma_client.get_or_create_collection(
    name="sentiment_cache",
    embedding_function=emb_fn,
    metadata={"hnsw:space": "cosine"}
)
print("ChromaDB ready!")

def clean_text(text):
    text = text.lower()

    text = re.sub(r'(.)\1{2,}', r'\1', text)

    text = re.sub(r'\s+', ' ', text).strip()

    return text
# Load Model
try:
    print(f"Loading model from {MODEL_PATH}...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)
    prediction_pipeline = pipeline("text-classification", model=model, tokenizer=tokenizer)
    print("Model loaded successfully!")
except Exception as e:
    print(f"Error loading model: {e}")
    prediction_pipeline = None

class AnalyzeRequest(BaseModel):
    text: str

def analysis(text, nlp_pipeline):
    raw_result = nlp_pipeline(text)[0]
    
    label = raw_result['label'].lower()           
    confidence = round(raw_result['score'], 2)    
    
    output_data = {
        "text": text,
        "label": label,
        "confidence": confidence
    }
    
    json_data = json.dumps(output_data, ensure_ascii=False, indent=2)
    return json_data

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.post("/analyze")
async def analyze_text(request: AnalyzeRequest):
    if not prediction_pipeline:
        return JSONResponse(status_code=500, content={"error": "Model yüklenemedi."})
    
    try:
        text = request.text.strip()
        if not text:
            return JSONResponse(status_code=400, content={"error": "Boş metin gönderilemez."})

        # 1. Check ChromaDB
        results = collection.query(
            query_texts=[text],
            n_results=1
        )

        # Chroma returns distances. Cosine distance <= 0.2 means similarity >= 0.8
        if results['distances'] and len(results['distances'][0]) > 0:
            distance = results['distances'][0][0]
            if distance <= 0.10:
                # Cache hit
                meta = results['metadatas'][0][0]
                return JSONResponse(content={
                    "text": text,
                    "label": meta["label"],
                    "confidence": meta["confidence"],
                    "is_cached": True
                })
        
        # 2. Predict with model
        text = clean_text(text)
        json_str = analysis(text, prediction_pipeline)
        result_dict = json.loads(json_str)
        result_dict["is_cached"] = False

        # 3. Save to ChromaDB
        collection.add(
            documents=[text],
            metadatas=[{"label": result_dict["label"], "confidence": result_dict["confidence"]}],
            ids=[str(uuid.uuid4())]
        )

        return JSONResponse(content=result_dict)
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
