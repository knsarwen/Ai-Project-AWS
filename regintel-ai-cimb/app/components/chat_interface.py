"""Reusable chat UI component for compliance interactions."""

import streamlit as st
from typing import Callable, Optional, List, Dict

CIMB_RED = "#EC1C24"
CIMB_DARK = "#1a1a2e"
CIMB_GOLD = "#C5A572"


def init_chat_state(session_key: str = "chat_messages") -> None:
    """Initialize chat message state."""
    if session_key not in st.session_state:
        st.session_state[session_key] = []


def render_chat_message(role: str, content: str, avatar: Optional[str] = None, sources: Optional[List[str]] = None, confidence: Optional[float] = None) -> None:
    """Render a single chat message with custom styling.

    Args:
        role: 'user' or 'assistant'
        content: Message content (markdown supported)
        avatar: Optional emoji avatar
        sources: Optional list of source citations
        confidence: Optional confidence score (0-100)
    """
    if role == "user":
        avatar_icon = avatar or "👤"
        bg_color = "#f1f5f9"
        border_color = "#cbd5e1"
        text_color = "#1e293b"
    else:
        avatar_icon = avatar or "🤖"
        bg_color = "#fef2f2"
        border_color = CIMB_RED
        text_color = "#1e293b"

    sources_html = ""
    if sources:
        sources_list = " • ".join([f"<code style='background: #f1f5f9; padding: 2px 6px; border-radius: 4px; font-size: 10px; color: #475569;'>{s}</code>" for s in sources])
        sources_html = f'<div style="margin-top: 10px; font-size: 11px; color: #64748b;">Sources: {sources_list}</div>'

    confidence_html = ""
    if confidence is not None:
        color = "#4ecca3" if confidence >= 80 else "#f39c12" if confidence >= 60 else "#e74c3c"
        confidence_html = f'<div style="margin-top: 8px;"><span style="font-size: 11px; color: {color}; font-weight: 600;">Confidence: {confidence}%</span></div>'

    st.markdown(
        f"""
        <div style="
            display: flex;
            gap: 12px;
            margin-bottom: 16px;
            animation: fadeIn 0.3s ease;
        ">
            <div style="
                width: 36px;
                height: 36px;
                border-radius: 50%;
                background: {bg_color};
                border: 2px solid {border_color};
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 16px;
                flex-shrink: 0;
            ">{avatar_icon}</div>
            <div style="
                flex: 1;
                background: {bg_color};
                border: 1px solid {border_color};
                border-radius: 12px;
                padding: 14px 18px;
                color: {text_color};
                font-size: 14px;
                line-height: 1.6;
            ">
                {content}
                {confidence_html}
                {sources_html}
            </div>
        </div>
        <style>@keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}</style>
        """,
        unsafe_allow_html=True,
    )


def render_chat_interface(
    agent_name: str = "RegIntel AI",
    session_key: str = "chat_messages",
    on_submit: Optional[Callable[[str], Dict]] = None,
    placeholder: str = "Type your message...",
    avatar: Optional[str] = None,
    show_examples: bool = True,
    example_questions: Optional[List[str]] = None,
) -> None:
    """Render a complete chat interface with history, input, and example questions.

    Args:
        agent_name: Name displayed in the chat header
        session_key: Session state key for messages
        on_submit: Callback function(text) -> dict with keys: content, sources, confidence
        placeholder: Input placeholder text
        avatar: Agent avatar emoji
        show_examples: Whether to show example question buttons
        example_questions: List of example question strings
    """
    init_chat_state(session_key)

    # Header
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, {CIMB_DARK} 0%, #16213e 100%);
            padding: 16px 20px;
            border-radius: 12px;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 12px;
        ">
            <span style="font-size: 28px;">{avatar or "🤖"}</span>
            <div>
                <div style="font-size: 16px; font-weight: 700; color: white;">{agent_name}</div>
                <div style="font-size: 11px; color: {CIMB_GOLD};">Powered by Amazon Bedrock Multi-Agent Orchestration</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Chat container
    chat_container = st.container()
    with chat_container:
        messages = st.session_state[session_key]
        if not messages:
            st.markdown(
                """
                <div style="text-align: center; padding: 40px; color: #94a3b8; background: #f8fafc; border-radius: 12px; margin-bottom: 20px;">
                    <div style="font-size: 36px; margin-bottom: 10px;">💬</div>
                    <div style="font-size: 14px;">Start a conversation by typing below or selecting an example question.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            for msg in messages:
                render_chat_message(
                    role=msg.get("role", "assistant"),
                    content=msg.get("content", ""),
                    avatar=msg.get("avatar"),
                    sources=msg.get("sources"),
                    confidence=msg.get("confidence"),
                )

    # Example questions
    if show_examples and example_questions:
        st.markdown("<div style='font-size: 11px; color: #8892b0; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 8px;'>Quick Questions</div>", unsafe_allow_html=True)
        cols = st.columns(min(len(example_questions), 4))
        for i, q in enumerate(example_questions):
            with cols[i]:
                if st.button(q, key=f"example_q_{session_key}_{i}", use_container_width=True, type="secondary"):
                    _handle_message(q, session_key, on_submit)
                    st.rerun()

    # Input
    st.markdown("<div style='margin-bottom: 8px;'></div>", unsafe_allow_html=True)
    if prompt := st.chat_input(placeholder, key=f"chat_input_{session_key}"):
        _handle_message(prompt, session_key, on_submit)
        st.rerun()


def _handle_message(text: str, session_key: str, on_submit: Optional[Callable]) -> None:
    """Handle a new message submission."""
    # Add user message
    st.session_state[session_key].append({
        "role": "user",
        "content": text,
        "avatar": "👤",
    })

    # Get assistant response
    if on_submit:
        try:
            response = on_submit(text)
        except Exception as e:
            response = {
                "content": f"I encountered an error processing your request: `{str(e)}`. Please try again or contact support.",
                "sources": [],
                "confidence": 0,
            }
    else:
        response = {
            "content": f"Processing your request: *{text}*...",
            "sources": [],
            "confidence": None,
        }

    st.session_state[session_key].append({
        "role": "assistant",
        "content": response.get("content", ""),
        "avatar": "🤖",
        "sources": response.get("sources"),
        "confidence": response.get("confidence"),
    })


def render_conversation_turn(user_text: str, assistant_response: str, sources: Optional[List[str]] = None, confidence: Optional[float] = None) -> None:
    """Render a single conversation turn (user + assistant) without interactive input."""
    render_chat_message("user", user_text, "👤")
    render_chat_message("assistant", assistant_response, "🤖", sources=sources, confidence=confidence)
