import json
import math

from fastapi import APIRouter, Body, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse, StreamingResponse

from app.api.schema.chatbot_schema import (
    ChatStreamRequest,
    ConversationListResponse,
    ConversationCreateResponse,
    ConversationTitleUpdateRequest,
    ConversationDeleteRequest,
    ConversationSummaryRequest,
    MessageListResponse,
)
from app.api.schema.user_schema import Response
from services.chatbot_service.service.chat_session_service import get_chat_session_service
from ui.chatbot_dashboard import get_chatbot_dashboard_html
from utils.auth import get_current_user
from config.logging import get_logger


router = APIRouter(prefix="/chatbot", tags=["chatbot"])
logger = get_logger(__name__)

STREAM_HEADERS = {
    "Cache-Control": "no-cache",
    "X-Accel-Buffering": "no",
    "Connection": "keep-alive",
}


def _sse_event(message: str, event: str | None = None) -> str:
    safe_message = message.replace("\r\n", "\n").replace("\r", "\n")
    data_block = "\n".join(f"data: {line}" for line in safe_message.split("\n"))
    if event:
        return f"event: {event}\n{data_block}\n\n"
    return f"{data_block}\n\n"


@router.get("/dashboard", response_class=HTMLResponse)
async def chatbot_dashboard() -> HTMLResponse:
    return HTMLResponse(content=get_chatbot_dashboard_html())


@router.get("/history", response_model=Response[ConversationListResponse])
async def list_conversations(
    page: int = 1,
    limit: int = 10,
    current_user: dict = Depends(get_current_user),
):
    if page < 1:
        page = 1
    if limit < 1:
        limit = 1
    session = get_chat_session_service()
    conversations = session.list_conversations(current_user["id"])
    total_items = len(conversations)
    total_pages = math.ceil(total_items / limit) if limit > 0 else 1
    skip = (page - 1) * limit
    items = conversations[skip:skip + limit]
    return Response(
        success=True,
        data=ConversationListResponse(
            total_items=total_items,
            total_pages=total_pages,
            page=page,
            limit=limit,
            items=items,
        ),
    )


@router.post("/new", response_model=Response[ConversationCreateResponse])
async def create_new_conversation(current_user: dict = Depends(get_current_user)):
    session = get_chat_session_service()
    convo = session.create_conversation(current_user["id"])
    return Response(
        success=True,
        data=ConversationCreateResponse(
            conv_id=convo["conv_id"],
            title=convo["title"],
            status=convo["status"],
            created_at=convo["created_at"],
        ),
    )


@router.get("/messages", response_model=Response[MessageListResponse])
async def list_messages(
    conv_id: str = Query(..., min_length=1, max_length=120),
    page: int = 1,
    limit: int = 10,
    current_user: dict = Depends(get_current_user),
):
    if page < 1:
        page = 1
    if limit < 1:
        limit = 1
    session = get_chat_session_service()
    try:
        messages = session.list_messages(current_user["id"], conv_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    total_items = len(messages)
    total_pages = math.ceil(total_items / limit) if limit > 0 else 1
    skip = (page - 1) * limit
    items = messages[skip:skip + limit]
    return Response(
        success=True,
        data=MessageListResponse(
            total_items=total_items,
            total_pages=total_pages,
            page=page,
            limit=limit,
            items=items,
        ),
    )


@router.post("/end")
async def end_conversation(
    payload: ConversationSummaryRequest = Body(...),
    current_user: dict = Depends(get_current_user),
):
    try:
        session = get_chat_session_service()
        result = await session.end_conversation(current_user["id"], payload.conv_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    return Response(success=True, data=result)


@router.patch("/title", description="Update conversation title")
async def update_conversation_title(
    payload: ConversationTitleUpdateRequest = Body(...),
    current_user: dict = Depends(get_current_user),
):
    try:
        session = get_chat_session_service()
        updated = session.update_title(current_user["id"], payload.conv_id, payload.title)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    return Response(success=True, data=updated or {})


@router.delete("", response_model=Response[dict], description="Delete a conversation and its messages")
async def delete_conversation(
    payload: ConversationDeleteRequest = Body(...),
    current_user: dict = Depends(get_current_user),
):
    try:
        session = get_chat_session_service()
        ok = session.delete_conversation(current_user["id"], payload.conv_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    if not ok:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return Response(success=True, data={"conv_id": payload.conv_id, "deleted": True})


@router.post("/stream")
async def stream_chat(
    payload: ChatStreamRequest = Body(...),
    current_user: dict = Depends(get_current_user),
) -> StreamingResponse:
    session = get_chat_session_service()
    try:
        start_payload = await session.start_stream(
            user_id=current_user["id"],
            message=payload.message,
            conv_id=payload.conv_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc

    conversation = start_payload["conversation"]
    user_msg_record = start_payload["user_message"]
    injected_long_memory = bool(start_payload.get("injected_long_memory"))
    long_memory = start_payload.get("long_memory") or "None"
    token_stream = start_payload["token_stream"]

    async def text_stream():
        if injected_long_memory:
            logger.info(
                "Chatbot long memory injected conv_id=%s chars=%s",
                conversation["conv_id"],
                len(long_memory),
            )
        else:
            logger.info(
                "Chatbot long memory skipped conv_id=%s reason=%s",
                conversation["conv_id"],
                "seeded" if conversation.get("long_memory_seeded") else "empty",
            )
        try:
            meta = {
                "conv_id": conversation["conv_id"],
                "message_id": user_msg_record["message_id"],
            }
            yield _sse_event(json.dumps(meta), event="meta")
            async for token in token_stream:
                yield _sse_event(token, event="token")
        except Exception as exc:
            yield _sse_event(f"[STREAM_ERROR] {str(exc)[:400]}", event="error")
        else:
            yield _sse_event("[DONE]", event="done")

    return StreamingResponse(
        text_stream(),
        media_type="text/event-stream",
        headers=STREAM_HEADERS,
    )
