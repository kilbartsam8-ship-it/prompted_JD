import json
import os
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException
from typing import Literal

from pydantic import BaseModel, Field, model_validator
from redis import Redis

PROJECT_ROOT = Path(__file__).resolve().parents[4]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from Job_description.core.llm_client.groq_client import GroqLLMClient
from Job_description.Jd_chatbot.sanitizer import InputSanitizer
from Job_description.Jd_chatbot.service import JdChatbotService
from Job_description.Jd_chatbot.jd_generate_schema import (
    JD_GENERATE_FIELDS,
    default_jd_schema,
)
from Job_description.Jd_chatbot.state_store.redis_store import RedisStateStore
from Job_description.delivery.api.response_utils import (
    error_response,
    register_exception_handlers,
    success_response,
)


app = FastAPI(title="Generate JD Chatbot API")
register_exception_handlers(app)
redis_client = None


def _build_redis_client() -> Redis:
    redis_url = os.getenv("REDIS_URL")
    if redis_url:
        return Redis.from_url(redis_url, decode_responses=True)

    host = os.getenv("REDIS_HOST", "localhost")
    port = int(os.getenv("REDIS_PORT", "6379"))
    db = int(os.getenv("REDIS_DB", "0"))
    password = os.getenv("REDIS_PASSWORD")
    return Redis(host=host, port=port, db=db, password=password, decode_responses=True)


redis_client = _build_redis_client()
store = RedisStateStore(redis_client)
service = JdChatbotService(
    store=store,
    llm=GroqLLMClient(),
    sanitizer=InputSanitizer(),
)


class GenerateJdRequestBody(BaseModel):
    user_id: str = Field(..., description="User identifier")
    generate_jd: bool = Field(..., description="Start the JD generation flow")
    missing_fields: list[str] | None = Field(
        default=None,
        description="Ordered list of missing fields to ask",
    )
    answer: str | None = Field(default=None, description="Answer for current missing field")
    question: str | None = Field(default=None, description="Question to ask (optional override)")
    assistant: Literal["user", "ai"] | None = Field(
        default=None,
        description="Message origin for question/answer: 'user' or 'ai'",
    )

    @model_validator(mode="after")
    def _ensure_payload(self):
        if not self.generate_jd and self.answer is None:
            raise ValueError("Either generate_jd must be true or answer must be provided.")
        return self


def _state_payload(
        state,
        question: str | None = None,
        assistant: Literal["user", "ai"] | None = None,
) -> dict:
    payload = {
        "user_id": state.user_id,
        "current_field": state.current_field,
        "missing_fields": list(state.pending_fields),
        "completed": state.completed,
    }
    if question is not None:
        payload["question"] = question
        payload["assistant"] = assistant or "ai"
    return payload


def _completed_payload(state) -> dict:
    payload = _state_payload(state)
    payload["Jd"] = state.Jd_data.data
    return payload


def _history_key(user_id: str) -> str:
    return f"chatbot:{user_id}:history"


def _store_history(user_id: str, entry_type: str, payload: dict) -> None:
    redis_client.rpush(
        _history_key(user_id),
        json.dumps({"type": entry_type, **payload}),
    )


@app.get("/health")
async def health() -> dict:
    return success_response("Health check successful.", 200, {"status": "ok"})


@app.post("/chatbot/generate-jd")
async def generate_jd_chatbot(body: GenerateJdRequestBody):
    user_id = body.user_id
    try:
        question_override = body.question.strip() if body.question else None
        if question_override == "":
            question_override = None

        if body.generate_jd:
            missing_fields = body.missing_fields or JD_GENERATE_FIELDS
            state = service.start_or_resume_chat(user_id, default_jd_schema(), missing_fields)
        else:
            state = store.get(user_id)
            if not state:
                raise HTTPException(status_code=404, detail="No active JD generation session for this user.")

        if question_override is not None:
            _store_history(
                user_id,
                "question",
                {"field": state.current_field, "question": question_override, "assistant": body.assistant or "ai"},
            )

        if body.answer is not None:
            try:
                result = await service.handle_user_input(state, body.answer)
            except Exception as exc:
                raise HTTPException(
                    status_code=500, detail=f"Failed to process chatbot answer: {exc}"
                ) from exc

            if result.get("status") == "invalid":
                _store_history(
                    user_id,
                    "question",
                    {"field": result.get("field") or state.current_field, "question": result["question"], "assistant": "ai"},
                )
                payload = _state_payload(state, question=result["question"], assistant="ai")
                return success_response(
                    "JD generation response generated successfully.",
                    200,
                    {"result": payload},
                )

            if result.get("status") == "error":
                raise HTTPException(status_code=400, detail=result.get("message") or "Invalid request.")

            if result.get("status") in {"next", "completed"}:
                _store_history(
                    user_id,
                    "answer",
                    {"field": result.get("field") or state.current_field, "answer": body.answer, "assistant": "user"},
                )

            if result.get("status") == "completed":
                payload = _completed_payload(state)
                return success_response(
                    "JD generation session completed successfully.",
                    200,
                    {"result": payload},
                )

        if state.completed or not state.pending_fields:
            payload = _completed_payload(state)
            return success_response(
                "JD generation session completed successfully.",
                200,
                {"result": payload},
            )

        try:
            question = question_override or await service.next_question(state)
        except Exception as exc:
            raise HTTPException(
                status_code=500, detail=f"Failed to generate chatbot question: {exc}"
            ) from exc

        if question is None:
            payload = _completed_payload(state)
            return success_response(
                "JD generation session completed successfully.",
                200,
                {"result": payload},
            )

        _store_history(
            user_id,
            "question",
            {"field": state.current_field, "question": question, "assistant": "ai"},
        )
        payload = _state_payload(state, question=question, assistant="ai")
        return success_response(
            "JD generation response generated successfully.",
            200,
            {"result": payload},
        )
    except HTTPException as exc:
        return error_response(str(exc.detail), exc.status_code, {"result": {"user_id": user_id}})
    except Exception as exc:
        return error_response(
            str(exc) or "Unexpected error occurred.",
            500,
            {"result": {"user_id": user_id}},
        )
