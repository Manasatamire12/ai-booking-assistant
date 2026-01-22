import streamlit as st

from config.config import (
    MAX_MEMORY_MESSAGES,
    BOOKING_TYPES,
)
from utils.db import init_db, get_or_create_customer, create_booking, save_conversation
from utils.booking_flow import (
    detect_booking_intent,
    extract_known_fields,
    validate_field,
    get_missing_fields,
    next_question,
)
from utils.rag import SimpleVectorStore, pdfs_to_chunks
from utils.email_utils import send_booking_email
from utils.admin_dashboard import admin_page
from models.llm import chat_completion


# ---------- INITIAL SETUP ----------


def init_session():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "booking_data" not in st.session_state:
        st.session_state.booking_data = {}
    if "vector_store" not in st.session_state:
        st.session_state.vector_store = SimpleVectorStore()
    if "docs_loaded" not in st.session_state:
        st.session_state.docs_loaded = False


# ---------- RAG ANSWER ----------


def answer_with_rag(user_text: str) -> str:
    vs: SimpleVectorStore = st.session_state.vector_store
    context = ""
    results = vs.search(user_text)
    if results:
        joined = "\n\n".join([c for c, d in results])
        context = joined[:3000]  # avoid very long prompts

    system_prompt = (
        "You are a helpful booking assistant for a clinic. "
        "Use the provided context if it is relevant. "
        "If context is empty, answer from general knowledge, but stay on topic."
    )

    user_prompt = f"Context:\n{context}\n\nUser question: {user_text}\n\nAnswer:"

    return chat_completion(system_prompt, user_prompt)


# ---------- BOOKING FLOW ----------


def handle_booking(user_text: str) -> str:
    data = st.session_state.booking_data

    # Try to extract fields automatically from the latest message
    extracted = extract_known_fields(user_text)
    for k, v in extracted.items():
        data.setdefault(k, v)

    # If user wrote something like "my name is X" and we don't yet have a name
    if "name" not in data and "my name is" in user_text.lower():
        name = user_text.split("my name is", 1)[1].strip().split()[0]
        data["name"] = name

    missing = get_missing_fields(data)

    # If no missing fields, we are at confirmation step
    if not missing:
        # If user says yes/confirm -> store in DB
        low = user_text.lower()
        if any(word in low for word in ["yes", "confirm", "looks good", "ok"]):
            customer_id = get_or_create_customer(
                name=data["name"], email=data["email"], phone=data["phone"]
            )
            booking_id = create_booking(
                customer_id=customer_id,
                booking_type=data["booking_type"],
                date=data["date"],
                time=data["time"],
            )
            email_msg = send_booking_email(data["email"], booking_id, data)
            st.session_state.booking_data = {}  # reset

            return (
                f"Your booking is confirmed! 🎉\n\n"
                f"Booking ID: **{booking_id}**\n"
                f"Service: {data['booking_type']}\n"
                f"Date: {data['date']}\n"
                f"Time: {data['time']}\n\n"
                f"{email_msg}"
            )
        else:
            # show summary again
            summary = (
                f"Here is your booking summary:\n\n"
                f"- Name: {data['name']}\n"
                f"- Email: {data['email']}\n"
                f"- Phone: {data['phone']}\n"
                f"- Service: {data['booking_type']}\n"
                f"- Date: {data['date']}\n"
                f"- Time: {data['time']}\n\n"
                "If everything looks good, please type **confirm** or **yes**."
            )
            return summary

    # If some fields are missing, try to treat this latest message as an answer
    # to the last missing field.
    last_missing = missing[0]
    # Only attempt to use the message as value if we didn't already use it.
    if last_missing not in extracted:
        validation_error = validate_field(last_missing, user_text.strip())
        if validation_error == "":
            data[last_missing] = user_text.strip()
            missing = get_missing_fields(data)
        else:
            return validation_error

    # After updating, check again for missing
    missing = get_missing_fields(data)
    if not missing:
        # Show summary + ask confirmation
        summary = (
            f"Thanks! Here is your booking summary:\n\n"
            f"- Name: {data['name']}\n"
            f"- Email: {data['email']}\n"
            f"- Phone: {data['phone']}\n"
            f"- Service: {data['booking_type']}\n"
            f"- Date: {data['date']}\n"
            f"- Time: {data['time']}\n\n"
            "If this is correct, type **confirm** or **yes**. "
            "If you want to change anything, just tell me."
        )
        return summary

    # Ask next missing field
    question = next_question(missing)
    return question


# ---------- STREAMLIT UI ----------


def main():
    st.set_page_config(page_title="AI Booking Assistant", page_icon="📅", layout="wide")
    init_db()
    init_session()

    with st.sidebar:
        st.title("📄 PDF Knowledge Base")
        uploaded = st.file_uploader(
            "Upload one or more PDFs", type=["pdf"], accept_multiple_files=True
        )
        if st.button("Process PDFs") and uploaded:
            with st.spinner("Reading and indexing PDFs..."):
                chunks = pdfs_to_chunks(uploaded)
                st.session_state.vector_store.build_from_texts(chunks)
                st.session_state.docs_loaded = True
            st.success(f"Loaded {len(chunks)} chunks into the knowledge base.")

        st.markdown("---")
        st.subheader("Admin")
        if st.button("Open Admin Dashboard"):
            st.session_state["page"] = "admin"
        if st.button("Open Chat Assistant"):
            st.session_state["page"] = "chat"

        st.markdown("---")
        if st.button("Clear Conversation"):
            st.session_state.messages = []
            st.session_state.booking_data = {}
            st.success("Cleared.")

    page = st.session_state.get("page", "chat")

    if page == "admin":
        admin_page()
        return

    # Chat page
    st.title("AI Booking Assistant")

    st.write(
        "You can ask questions about services (using uploaded PDFs) "
        "or say things like 'I want to book an appointment'."
    )

    # Display previous messages
    for msg in st.session_state.messages[-MAX_MEMORY_MESSAGES:]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_text = st.chat_input("Type your message")
    if not user_text:
        return

    # Show user message
    st.session_state.messages.append({"role": "user", "content": user_text})
    with st.chat_message("user"):
        st.markdown(user_text)

    # Decide: booking vs general query
    if detect_booking_intent(user_text) or st.session_state.booking_data:
        bot_reply = handle_booking(user_text)
    else:
        bot_reply = answer_with_rag(user_text)

    save_conversation(user_text, bot_reply)

    with st.chat_message("assistant"):
        st.markdown(bot_reply)

    st.session_state.messages.append({"role": "assistant", "content": bot_reply})


if __name__ == "__main__":
    main()
