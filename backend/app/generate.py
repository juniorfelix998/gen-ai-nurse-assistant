"""
generate.py — /api/generate endpoints.
Non-streaming: UserProfile → RAG → Ollama → JSON validation → NutritionPlan
Streaming SSE: same pipeline but streams raw tokens then sends final parsed plan
"""

import json
import logging
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import ValidationError

from app.schemas   import GenerateRequest, GenerateResponse, NutritionPlan
from app.ollama    import ollama
from app.rag       import rag_store
from app.prompts   import build_user_prompt, build_rag_query, SYSTEM_PROMPT
from app.config    import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["Generate"])

MAX_RETRIES = 3


def _parse_plan(raw: str) -> NutritionPlan:
    """
    Extract and validate JSON from model output.
    Strips markdown code fences if present.
    Raises ValueError on failure.
    """
    # Strip markdown code fences
    text = raw.strip()
    for fence in ["```json", "```"]:
        if fence in text:
            text = text.split(fence)[-1].split("```")[0].strip()
            break

    # Find first { to last } in case of extra text
    start = text.find("{")
    end   = text.rfind("}") + 1
    if start == -1 or end == 0:
        raise ValueError("No JSON object found in response")

    text = text[start:end]
    data = json.loads(text)
    return NutritionPlan.model_validate(data)


@router.post("/generate", response_model=GenerateResponse)
async def generate(request: GenerateRequest):
    """
    Full AI pipeline:
    1. Check Ollama is reachable
    2. Retrieve relevant RAG context
    3. Call Ollama with system prompt + RAG + user profile
    4. Parse and validate JSON response
    5. Retry up to MAX_RETRIES times on validation failure
    """

    # ── 1. Ollama health gate ──────────────────────────────────────────────────
    if not await ollama.is_reachable():
        raise HTTPException(
            status_code=503,
            detail={
                "error":   "Ollama not reachable",
                "message": f"Start Ollama: OLLAMA_ORIGINS='*' ollama serve",
                "model":   settings.ollama_model,
            },
        )

    profile = request.profile

    # ── 2. RAG retrieval ───────────────────────────────────────────────────────
    rag_query   = build_rag_query(profile)
    rag_context = rag_store.retrieve(rag_query, n_results=4)
    logger.info(f"RAG: retrieved {len(rag_context.split())} words for query: {rag_query!r}")

    # ── 3. Build prompt ────────────────────────────────────────────────────────
    user_prompt = build_user_prompt(profile, rag_context)

    # ── 4. Generate + validate with retry loop ─────────────────────────────────
    last_error  = None
    raw_response = ""
    tokens_used  = 0

    for attempt in range(1, MAX_RETRIES + 2):   # attempts: 1, 2, 3
        logger.info(f"Generate attempt {attempt}/{MAX_RETRIES + 1}")

        try:
            raw_response, tokens_used = await ollama.generate(
                prompt=user_prompt,
                system=SYSTEM_PROMPT,
            )
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Ollama error: {str(e)}")

        # Try to parse
        try:
            plan = _parse_plan(raw_response)
            logger.info(f"✅ Plan validated on attempt {attempt}")
            return GenerateResponse(
                plan=plan,
                model=settings.ollama_model,
                tokens_used=tokens_used,
            )

        except (json.JSONDecodeError, ValidationError, ValueError) as e:
            last_error  = str(e)
            logger.warning(f"Attempt {attempt} validation failed: {last_error}")

            if attempt <= MAX_RETRIES:
                # Add correction hint to prompt for retry
                user_prompt += (
                    f"\n\nPREVIOUS ATTEMPT FAILED VALIDATION: {last_error}"
                    "\nFix the JSON and return ONLY the valid JSON object."
                )

    # All retries exhausted
    logger.error(f"All {MAX_RETRIES + 1} attempts failed. Last raw: {raw_response[:300]}")
    raise HTTPException(
        status_code=422,
        detail={
            "error":        "Failed to generate valid plan",
            "last_error":   last_error,
            "raw_preview":  raw_response[:200] if raw_response else "(empty)",
        },
    )

MAX_RETRIES = 3


def _is_truncated(text: str) -> bool:
    """Return True if the JSON looks truncated (more { than })."""
    t = text[text.find("{"):] if "{" in text else text
    return t.count("{") > t.count("}")


def _parse_plan(raw: str) -> NutritionPlan:
    """
    Extract and validate JSON from model output.
    Strips markdown fences. Raises ValueError with a useful message on failure.
    """
    text = raw.strip()

    # Strip markdown code fences
    for fence in ["```json", "```"]:
        if fence in text:
            text = text.split(fence)[-1].split("```")[0].strip()
            break

    # Find JSON object boundaries
    start = text.find("{")
    end   = text.rfind("}") + 1

    if start == -1:
        raise ValueError("No JSON object found in response")

    if end == 0 or _is_truncated(text[start:]):
        # JSON was cut off mid-object — give a clear message for the retry prompt
        raise ValueError(
            "JSON was truncated before closing brace. "
            "You must output SHORTER descriptions and fewer exercises. "
            "Reduce each meal description to 6 words. "
            "Use only 2 exercises per workout day. "
            "Complete the entire JSON within your token limit."
        )

    text = text[start:end]
    data = json.loads(text)
    return NutritionPlan.model_validate(data)


# ── Non-streaming generate ─────────────────────────────────────────────────────

@router.post("/generate", response_model=GenerateResponse)
async def generate(request: GenerateRequest):
    if not await ollama.is_reachable():
        raise HTTPException(
            status_code=503,
            detail={
                "error":   "Ollama not reachable",
                "message": "Start Ollama: OLLAMA_ORIGINS='*' ollama serve",
                "model":   settings.ollama_model,
            },
        )

    profile     = request.profile
    rag_context = rag_store.retrieve(build_rag_query(profile), n_results=4)
    user_prompt = build_user_prompt(profile, rag_context)

    last_error   = None
    raw_response = ""
    tokens_used  = 0

    for attempt in range(1, MAX_RETRIES + 2):
        logger.info(f"Generate attempt {attempt}/{MAX_RETRIES + 1}")
        try:
            raw_response, tokens_used = await ollama.generate(
                prompt=user_prompt, system=SYSTEM_PROMPT
            )
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Ollama error: {str(e)}")

        try:
            plan = _parse_plan(raw_response)
            return GenerateResponse(plan=plan, model=settings.ollama_model, tokens_used=tokens_used)
        except (json.JSONDecodeError, ValidationError, ValueError) as e:
            last_error = str(e)
            logger.warning(f"Attempt {attempt} failed: {last_error}")
            if attempt <= MAX_RETRIES:
                user_prompt += f"\n\nPREVIOUS ATTEMPT FAILED: {last_error}\nReturn ONLY valid JSON."

    raise HTTPException(
        status_code=422,
        detail={"error": "Failed to generate valid plan", "last_error": last_error},
    )


# ── Streaming SSE generate ─────────────────────────────────────────────────────

@router.post("/generate/stream")
async def generate_stream(request: GenerateRequest):
    """
    Server-Sent Events endpoint.
    Emits:
      data: {"type":"token","content":"..."}   — one per token
      data: {"type":"plan","content":{...}}    — final validated plan
      data: {"type":"error","content":"..."}   — on failure
      data: {"type":"done"}                    — stream complete
    """
    if not await ollama.is_reachable():
        _err_msg = 'Ollama not reachable. Run: OLLAMA_ORIGINS="*" ollama serve'
        async def err():
            yield "data: " + json.dumps({"type": "error", "content": _err_msg}) + "\n\n"
            yield "data: " + json.dumps({"type": "done"}) + "\n\n"
        return StreamingResponse(err(), media_type="text/event-stream")

    profile     = request.profile
    rag_context = rag_store.retrieve(build_rag_query(profile), n_results=4)
    user_prompt = build_user_prompt(profile, rag_context)

    async def event_stream():
        full_text = ""
        plan_sent = False
        try:
            # ── Phase 1: stream tokens from Gemma ─────────────────────────
            async for token in ollama.stream_generate(
                prompt=user_prompt, system=SYSTEM_PROMPT
            ):
                full_text += token
                yield "data: " + json.dumps({"type": "token", "content": token}) + "\n\n"

            # ── Phase 2: parse + retry loop ────────────────────────────────
            retry_prompt = user_prompt
            for attempt in range(1, MAX_RETRIES + 2):   # 1..4
                try:
                    plan = _parse_plan(full_text)
                    yield "data: " + json.dumps({
                        "type": "plan",
                        "content": plan.model_dump(by_alias=True)
                    }) + "\n\n"
                    plan_sent = True
                    break

                except (json.JSONDecodeError, ValidationError, ValueError) as e:
                    last_err = str(e)[:200]
                    logger.warning(f"Stream parse attempt {attempt} failed: {last_err}")

                    if attempt <= MAX_RETRIES:
                        # Yield a status token so the UI knows we are retrying
                        yield "data: " + json.dumps({
                            "type": "retrying",
                            "attempt": attempt,
                            "content": f"Fixing response (attempt {attempt + 1})..."
                        }) + "\n\n"

                        retry_prompt = (
                            user_prompt
                            + f"\n\nYOUR PREVIOUS RESPONSE HAD AN ERROR: {last_err}"
                            "\nReturn ONLY the valid JSON object. "
                            "Do NOT include any text before or after the JSON. "
                            "Do NOT truncate the JSON."
                        )
                        full_text, _ = await ollama.generate(
                            prompt=retry_prompt, system=SYSTEM_PROMPT
                        )
                    else:
                        yield "data: " + json.dumps({
                            "type": "error",
                            "content": (
                                "The model could not produce a valid plan after "
                                f"{MAX_RETRIES + 1} attempts. "
                                "Please try again — this sometimes happens with complex "
                                "dietary constraints. "
                                f"(Last error: {last_err})"
                            )
                        }) + "\n\n"

        except Exception as e:
            err_str = str(e)
            logger.error(f"Stream error: {err_str}")
            if not plan_sent:
                yield "data: " + json.dumps({
                    "type": "error",
                    "content": f"Generation error: {err_str}"
                }) + "\n\n"
        finally:
            yield "data: " + json.dumps({"type": "done"}) + "\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )