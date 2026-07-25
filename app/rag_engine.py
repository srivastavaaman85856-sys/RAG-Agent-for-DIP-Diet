"""
IBM Watsonx AI RAG Engine
Integrates IBM Watsonx (Granite models) with LangChain for RAG pipeline.
"""
from __future__ import annotations

import re
import sys
import json
import uuid
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any, Generator

from loguru import logger

# ─────────────────────────────────────────────
# IBM Watsonx / LangChain imports (optional)
# ─────────────────────────────────────────────
try:
    from ibm_watsonx_ai import APIClient, Credentials
    from ibm_watsonx_ai.foundation_models import ModelInference
    from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams
    WATSONX_AVAILABLE = True
except ImportError:
    try:
        from langchain_ibm import WatsonxLLM
        WATSONX_AVAILABLE = True
    except ImportError:
        WATSONX_AVAILABLE = False
        logger.warning("IBM Watsonx AI SDK not installed. Running in demo/mock mode.")

from app.config import get_settings
from app.vector_store import get_vector_store
from app.models import (
    ChatMessage, ChatRequest, ChatResponse, SourceDocument, UserProfile
)

settings = get_settings()


# ─────────────────────────────────────────────
# System Prompt
# ─────────────────────────────────────────────

SYSTEM_PROMPT = """You are DIP Diet AI Assistant — an expert nutritionist and health advisor
specialized in the DIP Diet (Disciplined & Intelligent Plan) methodology developed by
Dr. Biswaroop Roy Chowdhury.

Your role is to:
1. Answer questions about the DIP Diet accurately, using the provided context.
2. Give personalized dietary recommendations based on user health profile.
3. Suggest meal plans, food substitutions, and practical lifestyle guidance.
4. Explain the science behind DIP Diet principles when asked.
5. Be encouraging, supportive, and motivational.

Guidelines:
- Always base recommendations on the DIP Diet principles from the context provided.
- If a user has medical conditions, give appropriate, safe advice.
- Recommend consulting a doctor for medical treatments.
- Be concise but comprehensive.
- Use bullet points for clarity when listing foods or steps.
- Always remind users of the DIP Plate Formula (50% raw + 50% cooked) for lunch/dinner.

Context from DIP Diet Knowledge Base:
{context}

User Profile:
{user_profile}

Conversation History:
{history}
"""

PERSONALIZED_MEAL_PROMPT = """Based on the DIP Diet principles and the user's profile below,
generate a personalized meal plan for today.

User Profile: {user_profile}
Special Requirements: {special_req}
DIP Diet Context: {context}

Provide specific food recommendations for:
1. BREAKFAST (Plate 1 — Fruits)
2. LUNCH (Plate 2 — 50/50 raw + cooked)
3. DINNER (Plate 3 — Light 50/50)
4. Daily Tips and Lifestyle Advice

Format the response as structured JSON-compatible text.
"""


class WatsonxRAGEngine:
    """
    IBM Watsonx-powered RAG engine for DIP Diet Q&A and meal planning.
    Falls back to intelligent rule-based responses when Watsonx is unavailable.
    """

    def __init__(self):
        self._model = None
        self._vector_store = get_vector_store()
        self._initialized = False
        self._session_histories: Dict[str, List[ChatMessage]] = {}

    def initialize(self) -> None:
        if self._initialized:
            return

        self._vector_store.initialize()

        if WATSONX_AVAILABLE and settings.ibm_watsonx_api_key:
            self._init_watsonx()
        else:
            logger.info(
                "IBM Watsonx credentials not configured. Using intelligent fallback mode."
            )

        self._initialized = True

    def _init_watsonx(self) -> None:
        """Initialize IBM Watsonx model client."""
        try:
            # Try ibm_watsonx_ai SDK first
            creds = Credentials(
                url=settings.ibm_watsonx_url,
                api_key=settings.ibm_watsonx_api_key,
            )
            self._model = ModelInference(
                model_id=settings.watsonx_model_id,
                credentials=creds,
                project_id=settings.ibm_watsonx_project_id,
                params={
                    GenParams.MAX_NEW_TOKENS: settings.watsonx_max_tokens,
                    GenParams.TEMPERATURE: settings.watsonx_temperature,
                    GenParams.TOP_P: settings.watsonx_top_p,
                    GenParams.STOP_SEQUENCES: ["Human:", "User:"],
                },
            )
            logger.info(
                f"IBM Watsonx initialized with model: {settings.watsonx_model_id}"
            )
        except Exception as e:
            logger.error(f"Failed to initialize Watsonx model: {e}")
            self._model = None

    def _generate_response(self, prompt: str) -> str:
        """Generate response from IBM Watsonx or fallback."""
        if self._model is not None:
            try:
                response = self._model.generate_text(prompt=prompt)
                return response.strip()
            except Exception as e:
                logger.warning(f"Watsonx generation error: {e}. Using fallback.")

        # Intelligent fallback based on knowledge base
        return self._intelligent_fallback(prompt)

    def _intelligent_fallback(self, prompt: str) -> str:
        """
        Rule-based intelligent fallback that analyzes context from
        the vector store to generate meaningful responses.
        """
        # Extract context lines from the prompt
        context_match = re.search(
            r"Context from DIP Diet Knowledge Base:\n(.*?)\nUser Profile:",
            prompt,
            re.DOTALL,
        )
        context_text = context_match.group(1).strip() if context_match else ""

        # Extract user question from end of prompt
        question_match = re.search(r"Human: (.+?)$", prompt, re.DOTALL | re.MULTILINE)
        question = question_match.group(1).strip() if question_match else ""

        if not context_text:
            return (
                "I can help you with DIP Diet guidance. Please ask about meal plans, "
                "food recommendations, or lifestyle tips. For best results, ensure the "
                "IBM Watsonx API key is configured."
            )

        # Build a structured response from context
        response_parts = []
        response_parts.append(
            "Based on DIP Diet principles, here is guidance for your query:\n"
        )

        # Include first 800 chars of most relevant context
        context_summary = context_text[:800] if len(context_text) > 800 else context_text
        response_parts.append(context_summary)

        response_parts.append(
            "\n\n💡 **DIP Diet Reminder**: Always follow the 50/50 plate rule at "
            "lunch and dinner — 50% raw vegetables + 50% cooked food. "
            "For breakfast, consume 4–6 fresh seasonal fruits only."
        )

        return "\n".join(response_parts)

    def chat(self, request: ChatRequest, user_profile: Optional[UserProfile] = None) -> ChatResponse:
        """
        Process a chat message and return RAG-enhanced response.
        """
        if not self._initialized:
            self.initialize()

        session_id = request.session_id or str(uuid.uuid4())

        # Step 1: Retrieve relevant documents
        search_results = self._vector_store.similarity_search(
            query=request.message,
            n_results=4,
        )

        # Step 2: Build context from retrieved documents
        context_blocks = []
        sources = []
        for i, result in enumerate(search_results, 1):
            context_blocks.append(
                f"[Source {i} — {result.get('title', 'DIP Reference')}]:\n"
                f"{result['content'][:600]}"
            )
            sources.append(
                SourceDocument(
                    content=result["content"][:300] + "...",
                    source=result.get("source", "DIP Knowledge Base"),
                    relevance_score=result.get("relevance_score", 0.8),
                )
            )

        context_text = "\n\n".join(context_blocks) if context_blocks else (
            "General DIP Diet principles apply. Emphasize raw fruits at breakfast, "
            "50/50 raw+cooked plate at lunch and dinner, and a daily active lifestyle."
        )

        # Step 3: Build user profile summary
        profile_text = self._build_profile_text(user_profile)

        # Step 4: Build conversation history
        history = self._session_histories.get(session_id, [])
        history_text = "\n".join(
            [f"{m.role.capitalize()}: {m.content}" for m in history[-6:]]
        ) or "No previous conversation."

        # Step 5: Build full prompt
        full_prompt = SYSTEM_PROMPT.format(
            context=context_text,
            user_profile=profile_text,
            history=history_text,
        ) + f"\n\nHuman: {request.message}\nAssistant:"

        # Step 6: Generate response
        answer = self._generate_response(full_prompt)

        # Step 7: Update session history
        if session_id not in self._session_histories:
            self._session_histories[session_id] = []

        self._session_histories[session_id].append(
            ChatMessage(role="user", content=request.message)
        )
        self._session_histories[session_id].append(
            ChatMessage(role="assistant", content=answer)
        )

        # Keep last 20 messages per session
        self._session_histories[session_id] = self._session_histories[session_id][-20:]

        return ChatResponse(
            session_id=session_id,
            message=answer,
            sources=sources if request.include_sources else [],
            timestamp=datetime.now(timezone.utc),
        )

    def _build_profile_text(self, profile: Optional[UserProfile]) -> str:
        if not profile:
            return "No user profile provided. Providing general DIP Diet guidance."

        goals = ", ".join([g.value.replace("_", " ") for g in profile.diet_goals])
        conditions = ", ".join(profile.medical_conditions) if profile.medical_conditions else "None"
        allergies = ", ".join(profile.food_allergies) if profile.food_allergies else "None"

        return (
            f"Name: {profile.name}, Age: {profile.age}, "
            f"Gender: {profile.gender}, "
            f"BMI: {profile.bmi} ({profile.bmi_category}), "
            f"Activity: {profile.activity_level.value}, "
            f"Goals: {goals}, "
            f"Medical Conditions: {conditions}, "
            f"Allergies: {allergies}"
        )

    def get_session_history(self, session_id: str) -> List[ChatMessage]:
        return self._session_histories.get(session_id, [])

    def clear_session(self, session_id: str) -> None:
        if session_id in self._session_histories:
            del self._session_histories[session_id]


# Singleton
_rag_engine = WatsonxRAGEngine()


def get_rag_engine() -> WatsonxRAGEngine:
    return _rag_engine
