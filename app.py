import streamlit as st
import os
import uuid
from crew.crew_executor import run_crew
import base64
from PIL import Image
from io import BytesIO

# --- Streamlit Configuration ---
st.set_page_config(
    page_title="SQL Automation Dashboard",
    page_icon=":chart_with_upwards_trend:",
    layout="wide",
)

# --- Custom CSS ---
st.markdown(
    """
    <style>
        .stChatMessage {
            border-radius: 10px;
            padding: 10px 15px;
            margin-bottom: 10px;
            font-size: 16px;
            line-height: 1.4;
            overflow-wrap: break-word;
        }
        .stChatMessage[data-from="user"] {
            background-color: #e6f7ff;
            color: #000;
            text-align: right;
            margin-left: 20%;
        }
        .stChatMessage[data-from="ai"] {
            background-color: #f0f0f0;
            color: #000;
            margin-right: 20%;
        }
        .stTextInput > div > div > input {
            border-radius: 5px;
            padding: 10px;
            font-size: 16px;
        }
        @keyframes typing {
            from { width: 0 }
            to { width: 100% }
        }
        .typing-indicator {
            display: inline-block;
            animation: typing 1s steps(5, end) infinite;
            overflow: hidden;
            border-right: .05em solid orange;
            white-space: nowrap;
            margin-left: 5px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Initialize Session State for Conversations ---
if "conversations" not in st.session_state:
    st.session_state.conversations = {}

if "current_conversation_id" not in st.session_state:
    st.session_state.current_conversation_id = None

if "rerun_flag" not in st.session_state:
    st.session_state.rerun_flag = False

def start_new_conversation():
    conversation_id = str(uuid.uuid4())
    st.session_state.conversations[conversation_id] = []
    st.session_state.current_conversation_id = conversation_id
    st.session_state.rerun_flag = not st.session_state.rerun_flag # Toggle the flag

# --- Sidebar for Conversation Management ---
with st.sidebar:
    st.title("Conversations")

    if st.button("Start New Conversation"):
        start_new_conversation()

    st.subheader("Existing Conversations")
    for convo_id in st.session_state.conversations.keys():
        convo_index = list(st.session_state.conversations.keys()).index(convo_id) + 1
        if st.button(f"Conversation {convo_index}", key=f"convo_button_{convo_id}"):
            st.session_state.current_conversation_id = convo_id
            st.session_state.rerun_flag = not st.session_state.rerun_flag # Toggle the flag

# --- Main Chat Interface ---
st.title("SQL Automation Dashboard")

if st.session_state.current_conversation_id:
    convo_index = list(st.session_state.conversations.keys()).index(st.session_state.current_conversation_id) + 1
    st.subheader(f"Conversation {convo_index}")

    # Display previous messages
    if st.session_state.current_conversation_id in st.session_state.conversations:
        for item in st.session_state.conversations[st.session_state.current_conversation_id]:
             is_user = item.get("is_user", False)
             with st.chat_message("user" if is_user else "ai"):
                 if isinstance(item, str):  # Check if item is just a text message
                    st.markdown(item)
                 elif isinstance(item, dict):
                   if "text" in item:
                       st.markdown(item["text"])
                   if "image" in item:
                       st.image(item["image"], caption="Generated Plot", use_column_width=True)

    # Handle new user input
    if prompt := st.chat_input("Send a message"):
        current_convo_id = st.session_state.current_conversation_id
        st.session_state.conversations[current_convo_id].append({"content": prompt, "is_user": True})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.spinner("Thinking..."):
            try:
                # Call the modularized CrewAI logic
                output = run_crew(prompt)

                # Add output to the conversation history
                ai_response = {}
                if output["text"]:
                    ai_response["text"] = output["text"]
                if output["image"]:
                    ai_response["image"] = f"data:image/png;base64,{output['image']}"

                st.session_state.conversations[current_convo_id].append(ai_response)

                with st.chat_message("ai"):
                    if output["text"]:
                        st.markdown(output["text"])
                    if output["image"]:
                        st.image(f"data:image/png;base64,{output['image']}", caption="Generated Plot", use_column_width=True)

            except Exception as e:
                st.error(f"An error occurred: {e}")
                st.session_state.conversations[current_convo_id].append(f"Error: {e}")
                with st.chat_message("ai"):
                    st.markdown(f"An error occurred: {e}")

        st.session_state.rerun_flag = not st.session_state.rerun_flag  # Trigger re-run
else:
    st.info("Start a new conversation from the sidebar to begin.")