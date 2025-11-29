# streamlit_ui.py
import shutil
import streamlit as st
import uuid
from modules.crew_module import run_crew
import os

## Here before starting the Streamlit app, we need to delete the files from data folder if it is not empty and if data folder is not present then create it.
data_folder = 'data'

# Create data folder if it does not exist
if not os.path.exists(data_folder):
    os.makedirs(data_folder)

# Delete all files in the data folder if it is not empty
for filename in os.listdir(data_folder):
    file_path = os.path.join(data_folder, filename)
    try:
        if os.path.isfile(file_path) or os.path.islink(file_path):
            os.unlink(file_path)
        elif os.path.isdir(file_path):
            shutil.rmtree(file_path)
    except Exception as e:
        print(f'Failed to delete {file_path}. Reason: {e}')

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
if 'conversations' not in st.session_state:
    st.session_state.conversations = {}
if 'current_conversation_id' not in st.session_state:
    st.session_state.current_conversation_id = str(uuid.uuid4())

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
    # Replace the problematic line with:
    try:
        convo_index = list(st.session_state.conversations.keys()).index(st.session_state.current_conversation_id) + 1
    except ValueError:
        # For new conversations, use the next number
        convo_index = len(st.session_state.conversations) + 1
    st.subheader(f"Conversation {convo_index}")

    # Initialize conversation if not exists
    if st.session_state.current_conversation_id not in st.session_state.conversations:
        st.session_state.conversations[st.session_state.current_conversation_id] = []

    # Display previous messages
    for message in st.session_state.conversations[st.session_state.current_conversation_id]:
        is_user = message.get("is_user", False)
        with st.chat_message("user" if is_user else "ai"):
            if isinstance(message, str):
                st.markdown(message)
            elif isinstance(message, dict):
                if "text" in message:
                    st.markdown(message["text"])
                elif "content" in message:
                    st.markdown(message["content"])
                elif "type" in message and message["type"] == "visual":
                    # Handle single visual message
                    image_path = message["image"]
                    if os.path.exists(image_path):
                        st.image(image_path, caption=message["description"], use_container_width=True)
                    else:
                        st.error(f"Image file not found: {image_path}")

    # Handle new user input
    if prompt := st.chat_input("Send a message"):
        # Add user message to conversation
        user_message = {"content": prompt, "is_user": True}
        st.session_state.conversations[st.session_state.current_conversation_id].append(user_message)
        
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.spinner("Thinking..."):
            try:
                # Call the modularized CrewAI logic
                output = run_crew(prompt)
                print(f"Output from run_crew: {output}, type: {type(output)}")

                # Add output to the conversation history and display
                with st.chat_message("ai"):
                    if isinstance(output, dict) and "text" in output:
                        st.session_state.conversations[st.session_state.current_conversation_id].append(output) # Store the whole output
                        st.markdown(output["text"])
                    elif isinstance(output, list):
                         for visual in output:
                            if isinstance(visual, dict) and "image" in visual:
                                image_path = visual["image"]
                                description = visual.get("description", "No description provided.")
                                if os.path.exists(image_path):
                                    st.image(image_path, caption=description, use_container_width=True)
                                    visual_message = {
                                        "type": "visual",
                                        "image": visual["image"],
                                        "description": visual.get("description", "No description provided"),
                                        "is_user": False
                                    }
                                    st.session_state.conversations[st.session_state.current_conversation_id].append(visual_message) # Store the visual directly
                                else:
                                    st.error(f"Image file not found: {image_path}")
                            else:
                                st.error(f"Invalid visual data format: {visual}")
                    elif isinstance(output, str):
                        st.session_state.conversations[st.session_state.current_conversation_id].append(output)
                        st.markdown(output)
                    else:
                        st.error(f"Unexpected output format from AI: {output}")

            except Exception as e:
                st.error(f"An error occurred: {e}")
                st.session_state.conversations[st.session_state.current_conversation_id].append(f"Error: {e}")
                with st.chat_message("ai"):
                    st.markdown(f"An error occurred: {e}")

        st.session_state.rerun_flag = not st.session_state.rerun_flag  # Trigger re-run
else:
    st.info("Start a new conversation from the sidebar to begin.")