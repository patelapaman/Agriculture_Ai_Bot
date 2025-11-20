from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
import json, os, io
from pathlib import Path
import spacy
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

# Load KB
ROOT = Path(__file__).parent
with open(ROOT / "kb.json", "r", encoding="utf-8") as f:
    KB = json.load(f)

# Load spaCy model (ensure user runs: python -m spacy download en_core_web_sm)
try:
    nlp = spacy.load("en_core_web_sm")
except Exception:
    nlp = None

app = FastAPI()

def extract_intent_and_crop(text: str):
    t = text.lower()
    crop = None
    # use spaCy noun chunks / entities to help find crop
    if nlp:
        doc = nlp(text)
        # find noun chunks or PROPN/NN tokens matching crop names
        for token in doc:
            if token.lemma_.lower() in [c.lower() for c in KB.keys()]:
                crop = token.lemma_.lower()
                break
        if not crop:
            # check noun chunks
            for nc in doc.noun_chunks:
                for c in KB.keys():
                    if c.lower() in nc.text.lower():
                        crop = c
                        break
                if crop:
                    break
    # fallback simple substring search
    if not crop:
        for c in KB.keys():
            if c.lower() in t:
                crop = c
                break
    # intent by keywords
    if any(w in t for w in ["plant", "sow", "transplant", "planting"]):
        intent = "planting"
    elif any(w in t for w in ["fertilizer", "npk", "urea", "manure"]):
        intent = "fertilizer"
    elif any(w in t for w in ["pest", "insect", "bug", "disease", "blight", "rust"]):
        intent = "pests"
    elif any(w in t for w in ["price", "mandi", "rate"]):
        intent = "market_price"
    else:
        intent = "general"
    return intent, crop

@app.get('/', response_class=HTMLResponse)
async def index():
    return HTMLResponse((ROOT / "static" / "index.html").read_text(encoding="utf-8"))

@app.post('/chat')
async def chat(req: Request):
    data = await req.json()
    text = data.get("text","").strip()
    if not text:
        return JSONResponse({'reply': 'Please type a question.'})
    intent, crop = extract_intent_and_crop(text)
    # Answer from KB if possible
    if crop and crop in KB and intent in KB[crop]:
        answer = KB[crop][intent]
        return JSONResponse({'reply': answer, 'from_kb': True})
    if crop and crop in KB:
        # return all crop info
        parts = []
        for k,v in KB[crop].items():
            parts.append(f"<b>{k.title()}:</b> {v}")
        return JSONResponse({'reply': '<br/>'.join(parts), 'from_kb': True})
    # Fallback: simple heuristic reply if no KB match
    fallback = "I don't have a direct KB answer for that. Ask about a specific crop (example: 'wheat fertilizer') or set OPENAI_API_KEY to enable LLM fallback."
    return JSONResponse({'reply': fallback, 'from_kb': False})

@app.post('/export_pdf')
async def export_pdf(req: Request):
    data = await req.json()
    question = data.get('question','')
    answer = data.get('answer','')
    # create PDF in-memory
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    margin = 40
    y = height - margin
    c.setFont('Helvetica-Bold', 14)
    c.drawString(margin, y, 'Agriculture Chatbot - Q&A')
    y -= 30
    c.setFont('Helvetica-Bold', 12)
    c.drawString(margin, y, 'Question:')
    y -= 18
    c.setFont('Helvetica', 11)
    for line in question.split('\n'):
        c.drawString(margin, y, line)
        y -= 14
    y -= 10
    c.setFont('Helvetica-Bold', 12)
    c.drawString(margin, y, 'Answer:')
    y -= 18
    c.setFont('Helvetica', 11)
    for line in answer.split('\n'):
        c.drawString(margin, y, line)
        y -= 14
        if y < margin:
            c.showPage()
            y = height - margin
    c.save()
    buffer.seek(0)
    return FileResponse(buffer, media_type='application/pdf', filename='agri_answer.pdf')

