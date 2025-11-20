# Agriculture Chatbot (Local) — Full Project

This project is a self-contained agriculture chatbot you can run locally. It includes:
- FastAPI backend serving a single-page web UI
- Expanded knowledge base (`kb.json`) with 10 crops (planting / fertilizer / pests)
- spaCy-based simple extractor for crop detection and intent extraction
- PDF export of answers
- Electron wrapper (basic) to package as a desktop app
- Dockerfile and `requirements.txt`

## Quick start (recommended)
1. Create a Python virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate    # macOS/Linux
   venv\Scripts\activate     # Windows (PowerShell)
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   ```
3. Run the web app:
   ```bash
   uvicorn app:app --reload --port 8000
   ```
4. Open your browser at `http://localhost:8000`.

## Electron (desktop) wrapper (optional)
- You'll need Node.js and Electron installed. The Electron wrapper loads `http://localhost:8000` and packages it as a desktop app.
- After starting the FastAPI server, from the `electron` folder run:
  ```bash
  npm install
  npm start
  ```

## Files included
- `app.py` — main FastAPI app and chat logic
- `kb.json` — knowledge base (10 crops)
- `requirements.txt` — Python dependencies
- `Dockerfile` — simple containerization (optional)
- `electron/` — Electron wrapper files (package.json, main.js)
- `README.md` — this file

## Notes
- The project uses a local KB and a spaCy extractor. For richer answers you can set `OPENAI_API_KEY` in your environment and the app will use OpenAI as a fallback for questions not answered by the KB.
- The PDF export uses reportlab to create a simple PDF containing the Q&A pair.

If you want I can also prepare a packaged Electron app or container image — tell me which OS you use and whether you want a Windows `.exe` or macOS `.dmg` build.
