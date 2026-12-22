# CareerBoost AI 🚀

**[Try CareerBoost AI](https://cyberakhil.github.io/CareerBoost-AI/)**

The live demo checks your resume in your browser. Compare skills across 10 companies, practise 60 interview questions and follow a six-week study plan. The demo uses keyword matching and runs without the Gemini backend.

> **Intelligent Placement Assistant for B.Tech Students**  
> Powered by Google Gemini AI + RAG Pipeline + FastAPI + React

---

## Project Architecture

```
CareerBoost/
├── frontend/     # React + Vite SPA
└── backend/      # FastAPI + RAG + Gemini AI
```

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 19 + Vite + React Router v6 |
| Backend | FastAPI + Uvicorn (Python) |
| AI | Google Gemini 1.5 Flash + RAG pipeline |
| Job discovery | WebCMD + LinkedIn adapter (source-grounded) |
| Vector Store | In-memory TF-IDF (pure Python, no C++ needed) |
| Resume Parsing | PyMuPDF |
| Database | MongoDB Atlas (optional, for session persistence) |

---

## Setup & Running

### Prerequisites
- Python 3.10+
- Node.js 18+

---

### Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
# Edit .env and add your API keys:
#   GEMINI_API_KEY=your_key_here
#   MONGODB_URI=your_mongodb_atlas_uri (optional)

# Start the server
uvicorn main:app --reload --port 8000
```

Backend will be available at: `http://localhost:8000`  
API docs: `http://localhost:8000/docs`

---

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

Frontend will be available at: `http://localhost:5173`

---

## Getting a Gemini API Key (Free)

1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Click "Create API Key"
3. Copy the key
4. Paste into `backend/.env` as `GEMINI_API_KEY=your_key`

> **Without an API key:** The app works in mock mode with realistic pre-generated responses.

---

## Getting a MongoDB Atlas URI (Free)

1. Visit [MongoDB Atlas](https://www.mongodb.com/cloud/atlas/register)
2. Create a free cluster (M0)
3. Get connection string
4. Paste into `backend/.env` as `MONGODB_URI=mongodb+srv://...`

> **Without MongoDB:** Sessions are not persisted but the app works fully in-memory.

---

## Features

| Feature | Description |
|---|---|
| 📄 Resume Upload | Drag & drop PDF, instant ATS check |
| 📊 Resume Score | AI match score against company requirements |
| 🎯 ATS Compatibility | Formatting quality score + suggestions |
| 🔍 Skill Gap Analysis | Matched vs missing skills |
| 💬 Interview Q&A | Company-specific questions with model answers |
| ⭐ Reviews Summary | Past candidate experiences + tips |
| 🗺️ Learning Roadmap | 6-week week-wise preparation plan |

## Supported Companies

Google · Microsoft · Amazon · TCS · Infosys · Wipro · Accenture · Deloitte · Cognizant · Goldman Sachs

---

## System Architecture

```
+-------------+      +--------------+      +-----------------+
|  Frontend   | ---> |   Backend    | ---> |   AI/ML Layer   |
|  (React)    | <--- |  (FastAPI)   | <--- |  (RAG + Gemini) |
+-------------+      +------+-------+      +--------+--------+
                            |                        |
                     +------v-------+        +-------v--------+
                     |   MongoDB    |        |  TF-IDF Vector |
                     | (sessions)   |        |  Store (RAM)   |
                     +--------------+        +----------------+
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/api/companies` | List all companies |
| POST | `/api/resume/upload` | Upload & parse PDF resume |
| POST | `/api/analyze` | Run full AI analysis |
| POST | `/api/jobs/search` | Search LinkedIn through WebCMD, normalize and deduplicate results |

## WebCMD job search

CareerBoost uses WebCMD as its external job-interaction boundary. The API invokes
the installed LinkedIn adapter rather than scraping pages directly, preserves
the original URL on every opportunity, and returns source failures as partial
results instead of inventing listings.

```json
POST /api/jobs/search
{
  "query": "software engineering intern",
  "location": "Bengaluru",
  "experience_level": "internship",
  "remote": "hybrid",
  "limit": 10
}
```

The first live search may require you to complete WebCMD's LinkedIn sign-in
handoff in the managed browser. The API intentionally reports that requirement
to the client; it never collects credentials or bypasses access controls.

---

## Project Structure

```
backend/
├── main.py                    # FastAPI app entry
├── routers/
│   ├── resume.py             # PDF upload & ATS check
│   ├── analysis.py           # RAG + AI analysis pipeline
│   └── companies.py          # Company listing
├── services/
│   ├── pdf_parser.py         # PyMuPDF text extraction
│   ├── ats_checker.py        # Rule-based ATS scoring
│   └── llm_service.py        # Gemini AI integration
├── db/
│   └── vector_store.py       # TF-IDF RAG vector store
├── data/
│   └── company_seed.json     # Company data (10 companies)
└── models/
    └── schemas.py            # Pydantic models

frontend/src/
├── pages/
│   ├── LandingPage.jsx       # Hero, features, CTA
│   ├── UploadPage.jsx        # PDF upload + ATS display
│   ├── CompanySelectPage.jsx # Company grid + search
│   ├── AnalysisPage.jsx      # Loading screen
│   └── ResultsPage.jsx       # 4-tab dashboard
├── context/AppContext.jsx    # Shared state
└── services/api.js           # Axios API client
```
