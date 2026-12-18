
import streamlit as st
import requests

# Page configuration
st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📚",
    layout="wide"
)

# Backend API URLs
UPLOAD_URL = "http://127.0.0.1:8000/upload"
ASK_URL = "http://127.0.0.1:8000/ask"

# Initialize conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Application heading
st.title("📚 DocuMind AI")
st.subheader("Your intelligent document assistant")

# ---------------------------------
# PDF Upload Section
# ---------------------------------

st.header("Upload your document")

uploaded_file = st.file_uploader(
    "Choose a PDF file",
    type=["pdf"]
)

if st.button("Upload PDF"):

    if uploaded_file is None:
        st.warning("Please upload a PDF first.")

    else:
        with st.spinner("Uploading and processing PDF..."):

            try:
                response = requests.post(
                    UPLOAD_URL,
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            "application/pdf"
                        )
                    },
                    timeout=180
                )

                if response.status_code == 200:

                    result = response.json()

                    st.success(result["message"])

                    st.write("Filename:", result["filename"])
                    st.write("Total Pages:", result["total_pages"])
                    st.write("Total Chunks:", result["total_chunks"])

                    # Clear old conversation after a new upload
                    st.session_state.messages = []

                else:
                    st.error(response.json().get("detail", "Upload failed."))

            except requests.exceptions.RequestException as error:
                st.error(f"Backend connection error: {error}")

# ---------------------------------
# Chat Section
# ---------------------------------

st.divider()

st.header("Chat with your document")

# Display previous conversation
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message["role"] == "assistant" and "sources" in message:
            st.caption(
                "Sources: Pages " +
                ", ".join(map(str, message["sources"]))
            )

# Accept new question
question = st.chat_input("Ask something about your PDF...")

if question:

    # Store user question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Generate assistant response
    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:
                response = requests.post(
                    ASK_URL,
                    json={"question": question},
                    timeout=180
                )

                response.raise_for_status()

                result = response.json()

                answer = result["answer"]
                sources = result["sources"]

                st.markdown(answer)

                st.caption(
                    "Sources: Pages " +
                    ", ".join(map(str, sources))
                )

                # Store assistant response and sources
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

            except requests.exceptions.RequestException as error:
                st.error(f"Backend connection error: {error}")

            except (KeyError, ValueError) as error:
                st.error(f"Unexpected backend response: {error}")
