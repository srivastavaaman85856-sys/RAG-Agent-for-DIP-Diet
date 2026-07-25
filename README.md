# RAG Agent for DIP Diet 🥗
### Powered by IBM Watsonx AI · LangChain · ChromaDB

An intelligent, end-to-end **Retrieval-Augmented Generation (RAG)** agent that serves as a
personalized diet assistant for the **DIP Diet** (Disciplined & Intelligent Plan) methodology
by Dr. Biswaroop Roy Chowdhury. Built with **IBM Watsonx Granite models**, **LangChain**, and a
clean interactive dashboard.

---

## 📋 Table of Contents
- [Architecture Overview](#architecture-overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [IBM Watsonx Setup](#ibm-watsonx-setup)
- [IBM Langflow Integration](#ibm-langflow-integration)
- [API Reference](#api-reference)
- [Dashboard](#dashboard)
- [Running Tests](#running-tests)
- [Deployment](#deployment)

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    DIP Diet RAG Agent                           │
│                                                                 │
│  Frontend Dashboard (HTML/CSS/JS)                               │
│         │                                                       │
│         ▼                                                       │
│  FastAPI REST Backend (app/main.py)                             │
│         │                                                       │
│    ┌────┴────────────────────────────┐                         │
│    │                                 │                         │
│    ▼                                 ▼                         │
│  RAG Engine                    Personalization Agent           │
│  (app/rag_engine.py)           (app/agent.py)                  │
│    │                                 │                         │
│    ▼                                 ▼                         │
│  IBM Watsonx                   User Profiles                   │
│  Granite 13B Chat              Meal Planning                   │
│    │                           Food Substitutions              │
│    ▼                                                           │
│  Vector Store (ChromaDB)                                       │
│  + Sentence Transformers                                       │
│    │                                                           │
│    ▼                                                           │
│  DIP Knowledge Base (12 documents)                             │
│  + Custom PDF/Text ingestion                                   │
│                                                                 │
│  Optional: IBM Langflow Flow (langflow/dip_diet_flow.json)     │
└─────────────────────────────────────────────────────────────────┘
```

---

## ✨ Features

### 1. 🧠 Intelligent RAG Pipeline
- **Vector Store** (ChromaDB) with semantic search across 12 comprehensive DIP Diet documents
- **IBM Watsonx Granite** models for contextually grounded answer generation
- **Fallback mode** — works without API keys using intelligent knowledge-base search

### 2. 💬 Conversational AI Assistant
- Natural language Q&A about DIP Diet principles
- Multi-turn conversation with session memory
- Source citation — shows which documents informed the answer

### 3. 👤 Personalized Agentic Layer
- User health profiles (age, weight, BMI, medical conditions, goals)
- Profile-aware meal recommendations (diabetes, weight loss, heart health, detox)
- BMI calculator and goal-based planning

### 4. 🍽️ Meal Planning Engine
- Daily and weekly DIP-compliant meal plans
- Automatically adjusted for medical conditions and dietary goals
- Daily tips, lifestyle advice, and water intake targets
- Shopping list generation

### 5. 🔄 Food Substitution Finder
- Smart DIP-approved substitutes for any food
- Handles common cravings and swaps (sugar → dates, white rice → brown rice, etc.)

### 6. 📚 Dynamic Knowledge Base
- Upload PDF/text documents to expand the knowledge base
- Ingest URLs and custom text
- Built-in 12-document DIP knowledge base covering:
  - Diet fundamentals and philosophy
  - Meal guides (breakfast, lunch, dinner)
  - Medical condition protocols (diabetes, hypertension, weight loss)
  - Nutrition science and research
  - 7-day sample meal plan

### 7. 📊 Interactive Dashboard
- DIP Plate Formula visual (SVG)
- Daily schedule timeline
- Nutrition breakdown charts
- Real-time health status

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **LLM** | IBM Watsonx AI — Granite 13B Chat |
| **RAG Framework** | LangChain + langchain-ibm |
| **Vector Store** | ChromaDB (persistent local) |
| **Embeddings** | Sentence Transformers (all-MiniLM-L6-v2) |
| **Backend API** | FastAPI + Uvicorn |
| **Data Models** | Pydantic v2 |
| **Frontend** | Vanilla HTML/CSS/JS (self-contained) |
| **Flow Builder** | IBM Langflow (optional) |
| **Document Parsing** | PyPDF + BeautifulSoup4 |
| **Testing** | Pytest + httpx |

---

## 📁 Project Structure

```
rag-agent-dip-diet/
├── app/
│   ├── __init__.py
│   ├── config.py           # Settings (Pydantic Settings, .env)
│   ├── models.py           # Pydantic data models
│   ├── main.py             # FastAPI application + routes
│   ├── rag_engine.py       # IBM Watsonx RAG engine
│   ├── vector_store.py     # ChromaDB vector store manager
│   ├── agent.py            # Personalization agent + meal planner
│   ├── ingestion.py        # Document ingestion service
│   └── langflow_client.py  # IBM Langflow flow client
│
├── data/
│   └── knowledge_base/
│       └── dip_knowledge.py  # 12 DIP Diet documents
│
├── frontend/
│   ├── index.html          # SPA dashboard
│   └── static/
│       ├── style.css       # Dashboard styles
│       └── app.js          # Dashboard JavaScript
│
├── langflow/
│   └── dip_diet_flow.json  # Importable Langflow flow definition
│
├── scripts/
│   └── init_db.py          # Database initialization script
│
├── tests/
│   ├── conftest.py
│   ├── test_api.py         # API integration tests
│   └── test_agent.py       # Agent unit tests
│
├── .env.example            # Environment variable template
├── requirements.txt        # Python dependencies
├── Dockerfile              # Container definition
├── docker-compose.yml      # Multi-service orchestration
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- pip

### 1. Clone and set up environment

```bash
git clone <repo-url>
cd rag-agent-dip-diet

# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` with your IBM Watsonx credentials (see [IBM Watsonx Setup](#ibm-watsonx-setup)).
The app works in **fallback mode** even without credentials.

### 3. Initialize the vector store

```bash
python scripts/init_db.py
```

### 4. Start the application

```bash
python run.py
# OR
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open: **http://localhost:8000**
API Docs: **http://localhost:8000/docs**

---

## 🔑 IBM Watsonx Setup

1. Create an [IBM Cloud account](https://cloud.ibm.com)
2. Provision **IBM Watsonx.ai** service
3. Create a **Project** in Watsonx.ai
4. Generate an **API Key** from IBM Cloud IAM
5. Note your **Project ID** from the Watsonx.ai console

Update `.env`:
```env
IBM_WATSONX_API_KEY=your_actual_api_key
IBM_WATSONX_URL=https://us-south.ml.cloud.ibm.com
IBM_WATSONX_PROJECT_ID=your_project_id
WATSONX_MODEL_ID=ibm/granite-13b-chat-v2
```

Available models:
- `ibm/granite-13b-chat-v2` (recommended — conversational)
- `ibm/granite-13b-instruct-v2` (instruction-tuned)
- `meta-llama/llama-3-70b-instruct` (via Watsonx)

---

## 🌊 IBM Langflow Integration

The project includes a pre-built Langflow flow at [`langflow/dip_diet_flow.json`](langflow/dip_diet_flow.json).

### Option A: IBM Langflow (Cloud)
1. Open your IBM Langflow instance
2. Import `langflow/dip_diet_flow.json`
3. Configure the WatsonxLLM node with your credentials
4. Deploy and copy the flow endpoint URL

Update `.env`:
```env
IBM_LANGFLOW_ENDPOINT=https://your-langflow.ibm.com
IBM_LANGFLOW_API_KEY=your_langflow_key
IBM_LANGFLOW_FLOW_ID=your_flow_id
```

### Option B: Self-hosted Langflow
```bash
pip install langflow
langflow run
# Import the flow at http://localhost:7860
```

---

## 📡 API Reference

### Health
```
GET  /health                          System status
```

### Chat (RAG)
```
POST /api/chat                        Send message to DIP Diet AI
GET  /api/chat/history/{session_id}   Get conversation history
DEL  /api/chat/history/{session_id}   Clear session
```

### User Profiles
```
POST   /api/users                     Create user profile
GET    /api/users/{user_id}           Get user profile
PATCH  /api/users/{user_id}           Update profile
GET    /api/users                     List all profiles
```

### Meal Plans
```
POST /api/meal-plan/daily             Generate daily meal plan
POST /api/meal-plan/weekly            Generate weekly meal plan
GET  /api/meal-plan/substitutions     Find food substitutions
```

### Knowledge Base
```
POST /api/ingest                      Ingest text/URL/file
POST /api/ingest/file                 Upload PDF/text file
GET  /api/knowledge-base/stats        Vector store statistics
POST /api/knowledge-base/reload       Re-ingest built-in KB
```

Full interactive docs at `/docs` (Swagger UI) or `/redoc`.

---

## 🖥️ Dashboard

The frontend dashboard at `/` provides:

| Page | Description |
|------|-------------|
| **Dashboard** | DIP Plate visual, daily schedule, pillars, nutrition chart |
| **AI Assistant** | Chat interface with source citations |
| **Meal Plans** | Generate daily/weekly plans + food substitution finder |
| **My Profile** | Create health profile with live BMI calculator |
| **Knowledge Base** | Upload documents, view vector store stats |

---

## 🧪 Running Tests

```bash
# All tests (mock mode — no API keys needed)
pytest tests/ -v

# Specific test file
pytest tests/test_api.py -v
pytest tests/test_agent.py -v

# With coverage
pytest tests/ --cov=app --cov-report=term-missing
```

---

## 🐳 Deployment

### Docker (Single Container)
```bash
docker build -t dip-diet-rag .
docker run -p 8000:8000 --env-file .env dip-diet-rag
```

### Docker Compose
```bash
docker-compose up -d
```

### Cloud Deployment
The app is a standard FastAPI application deployable to:
- **IBM Code Engine** (recommended — IBM native)
- **IBM Cloud Kubernetes Service**
- **AWS/GCP/Azure** App Services

---

## 📖 DIP Diet Principles (Quick Reference)

| Meal | Rule |
|------|------|
| 🍎 **Breakfast** | 4–6 fresh seasonal fruits ONLY |
| 🥗 **Lunch** | 50% raw vegetables + 50% cooked home food |
| 🍵 **Dinner** | Light 50/50 plate, before 8 PM |
| 💧 **Water** | 3L/day, not during meals |
| 🚶 **Activity** | Walk after every meal |
| 😴 **Sleep** | By 10 PM for circadian alignment |

---

## 🤝 Contributing
PRs welcome. Please follow the existing code style and add tests for new features.

## 📄 License
MIT
