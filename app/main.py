"""
FastAPI Application — DIP Diet RAG Agent Backend
REST API endpoints for chat, user profiles, meal planning, and document ingestion.
"""
from __future__ import annotations

import os
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException, UploadFile, File, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from loguru import logger

from app.config import get_settings
from app.models import (
    ChatRequest, ChatResponse,
    UserProfileCreate, UserProfileUpdate, UserProfile,
    MealPlanRequest, DailyMealPlan, WeeklyMealPlan,
    DocumentIngestRequest, IngestResponse,
    HealthCheckResponse,
)
from app.rag_engine import get_rag_engine
from app.agent import get_personalization_agent
from app.ingestion import get_ingestion_service

settings = get_settings()


# ─────────────────────────────────────────────
# Application Lifecycle
# ─────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: initialize vector store and ingest knowledge base."""
    logger.info("🌱 DIP Diet RAG Agent starting up...")

    try:
        # Initialize vector store
        vs = get_rag_engine()._vector_store
        vs.initialize()

        # Ingest knowledge base if empty
        ingestion = get_ingestion_service()
        count = ingestion.get_indexed_count()
        if count == 0:
            logger.info("Vector store is empty — ingesting DIP knowledge base...")
            indexed = ingestion.ingest_knowledge_base()
            logger.info(f"✅ Ingested {indexed} documents into vector store.")
        else:
            logger.info(f"✅ Vector store already has {count} documents.")

        # Initialize RAG engine
        rag = get_rag_engine()
        rag.initialize()

        logger.info("🚀 DIP Diet RAG Agent ready!")
    except Exception as e:
        logger.error(f"Startup error: {e}")

    yield

    logger.info("DIP Diet RAG Agent shutting down.")


# ─────────────────────────────────────────────
# FastAPI App
# ─────────────────────────────────────────────

app = FastAPI(
    title="DIP Diet RAG Agent",
    description=(
        "Intelligent RAG-powered diet assistant for the DIP (Disciplined & Intelligent Plan) "
        "diet methodology. Powered by IBM Watsonx AI."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend static files
frontend_dir = Path("frontend")
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory="frontend/static"), name="static")


# ─────────────────────────────────────────────
# Health Check
# ─────────────────────────────────────────────

@app.get("/health", response_model=HealthCheckResponse, tags=["System"])
async def health_check():
    """System health check endpoint."""
    rag = get_rag_engine()
    vs = rag._vector_store
    doc_count = vs.get_document_count()
    llm_status = "connected" if rag._model is not None else "fallback_mode"

    return HealthCheckResponse(
        status="healthy",
        version="1.0.0",
        vector_store=f"ok ({doc_count} documents)",
        llm_service=llm_status,
    )


# ─────────────────────────────────────────────
# Frontend
# ─────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse, tags=["Frontend"])
async def serve_frontend():
    """Serve the DIP Diet dashboard frontend."""
    index_path = Path("frontend/index.html")
    if index_path.exists():
        return HTMLResponse(content=index_path.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>DIP Diet RAG Agent API</h1><p>See /docs for API documentation.</p>")


# ─────────────────────────────────────────────
# Chat / RAG Endpoints
# ─────────────────────────────────────────────

@app.post("/api/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(request: ChatRequest):
    """
    Send a message to the DIP Diet AI assistant.
    Returns RAG-enhanced response with source documents.
    """
    rag = get_rag_engine()
    agent = get_personalization_agent()

    # Get user profile if available
    profile = agent.get_user_profile(request.user_id) if request.user_id else None

    try:
        response = rag.chat(request, user_profile=profile)
        return response
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=f"Chat processing error: {str(e)}")


@app.get("/api/chat/history/{session_id}", tags=["Chat"])
async def get_chat_history(session_id: str):
    """Retrieve conversation history for a session."""
    rag = get_rag_engine()
    history = rag.get_session_history(session_id)
    return {
        "session_id": session_id,
        "messages": [m.model_dump() for m in history],
        "message_count": len(history),
    }


@app.delete("/api/chat/history/{session_id}", tags=["Chat"])
async def clear_chat_history(session_id: str):
    """Clear conversation history for a session."""
    rag = get_rag_engine()
    rag.clear_session(session_id)
    return {"message": f"Session {session_id} cleared."}


# ─────────────────────────────────────────────
# User Profile Endpoints
# ─────────────────────────────────────────────

@app.post("/api/users", response_model=UserProfile, tags=["Users"], status_code=201)
async def create_user(data: UserProfileCreate):
    """Create a new user profile for personalized recommendations."""
    agent = get_personalization_agent()
    return agent.create_user_profile(data)


@app.get("/api/users/{user_id}", response_model=UserProfile, tags=["Users"])
async def get_user(user_id: str):
    """Get a user profile by ID."""
    agent = get_personalization_agent()
    profile = agent.get_user_profile(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found.")
    return profile


@app.patch("/api/users/{user_id}", response_model=UserProfile, tags=["Users"])
async def update_user(user_id: str, update: UserProfileUpdate):
    """Update a user profile."""
    agent = get_personalization_agent()
    profile = agent.update_user_profile(user_id, update)
    if not profile:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found.")
    return profile


@app.get("/api/users", response_model=List[UserProfile], tags=["Users"])
async def list_users():
    """List all user profiles."""
    agent = get_personalization_agent()
    return agent.list_users()


# ─────────────────────────────────────────────
# Meal Planning Endpoints
# ─────────────────────────────────────────────

@app.post("/api/meal-plan/daily", response_model=DailyMealPlan, tags=["Meal Plans"])
async def get_daily_meal_plan(request: MealPlanRequest):
    """Generate a personalized daily DIP Diet meal plan."""
    agent = get_personalization_agent()
    profile = agent.get_user_profile(request.user_id)
    if not profile:
        raise HTTPException(status_code=404, detail=f"User {request.user_id} not found.")

    try:
        plan = agent.generate_daily_meal_plan(
            user_id=request.user_id,
            special_requirements=request.special_requirements,
        )
        return plan
    except Exception as e:
        logger.error(f"Meal plan error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/meal-plan/weekly", response_model=WeeklyMealPlan, tags=["Meal Plans"])
async def get_weekly_meal_plan(request: MealPlanRequest):
    """Generate a personalized weekly DIP Diet meal plan."""
    agent = get_personalization_agent()
    profile = agent.get_user_profile(request.user_id)
    if not profile:
        raise HTTPException(status_code=404, detail=f"User {request.user_id} not found.")

    try:
        plan = agent.generate_weekly_meal_plan(request)
        return plan
    except Exception as e:
        logger.error(f"Weekly plan error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/meal-plan/substitutions", tags=["Meal Plans"])
async def get_food_substitutions(
    food: str = Query(..., description="Food item to find substitution for"),
    user_id: Optional[str] = Query(None),
):
    """Get DIP Diet approved substitutions for any food item."""
    agent = get_personalization_agent()
    profile = agent.get_user_profile(user_id) if user_id else None
    return agent.get_food_substitutions(food=food, profile=profile)


# ─────────────────────────────────────────────
# Document Ingestion Endpoints
# ─────────────────────────────────────────────

@app.post("/api/ingest", response_model=IngestResponse, tags=["Knowledge Base"])
async def ingest_document(request: DocumentIngestRequest):
    """
    Ingest a document into the vector store knowledge base.
    Supports text, URL, or file path.
    """
    ingestion = get_ingestion_service()

    try:
        if request.source_type == "text" and request.text_content:
            count = ingestion.ingest_text(
                text=request.text_content,
                title=request.metadata.get("title", "Custom Document"),
                category=request.metadata.get("category", "custom"),
            )
        elif request.source_type == "url" and request.source_path:
            count = ingestion.ingest_url(request.source_path)
        elif request.source_type == "file" and request.source_path:
            if request.source_path.endswith(".pdf"):
                count = ingestion.ingest_pdf(request.source_path)
            else:
                text = Path(request.source_path).read_text(encoding="utf-8")
                count = ingestion.ingest_text(text=text, title=request.source_path)
        else:
            raise HTTPException(
                status_code=400,
                detail="Invalid source_type or missing source_path/text_content.",
            )

        return IngestResponse(
            status="success",
            documents_indexed=count,
            message=f"Successfully indexed {count} document chunks.",
        )
    except Exception as e:
        logger.error(f"Ingestion error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/ingest/file", response_model=IngestResponse, tags=["Knowledge Base"])
async def ingest_uploaded_file(file: UploadFile = File(...)):
    """Upload and ingest a PDF or text file into the knowledge base."""
    uploads_dir = Path(settings.uploads_dir)
    uploads_dir.mkdir(parents=True, exist_ok=True)

    file_path = uploads_dir / file.filename
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    ingestion = get_ingestion_service()
    try:
        if file.filename.endswith(".pdf"):
            count = ingestion.ingest_pdf(str(file_path))
        else:
            text = file_path.read_text(encoding="utf-8")
            count = ingestion.ingest_text(text=text, title=file.filename)

        return IngestResponse(
            status="success",
            documents_indexed=count,
            message=f"File '{file.filename}' indexed with {count} chunks.",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/knowledge-base/stats", tags=["Knowledge Base"])
async def knowledge_base_stats():
    """Get statistics about the knowledge base."""
    vs = get_rag_engine()._vector_store
    return {
        "total_documents": vs.get_document_count(),
        "vector_store": settings.chroma_collection_name,
        "embedding_model": settings.embedding_model,
    }


@app.post("/api/knowledge-base/reload", tags=["Knowledge Base"])
async def reload_knowledge_base():
    """Re-ingest the built-in DIP Diet knowledge base."""
    ingestion = get_ingestion_service()
    count = ingestion.ingest_knowledge_base()
    return {"message": f"Knowledge base reloaded. {count} documents indexed."}
