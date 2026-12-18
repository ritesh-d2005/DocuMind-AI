
import streamlit as st
import requests

# ---------------------------------
# Page Configuration
# ---------------------------------

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📚",
    layout="wide"
)

# Backend API URLs
UPLOAD_URL = "http://127.0.0.1:8000/upload"
ASK_URL = "http://127.0.0.1:8000/ask"


# ---------------------------------
# Initialize Session State
# ---------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# ---------------------------------
# Application Heading
# ---------------------------------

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

                    # Clear previous conversation after new upload
                    st.session_state.messages = []

                else:
                    st.error(
                        response.json().get(
                            "detail",
                            "Upload failed."
                        )
                    )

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

        # Display source pages for assistant responses
        if message["role"] == "assistant" and "sources" in message:

            st.caption(
                "Sources: Pages "
                + ", ".join(map(str, message["sources"]))
            )

            if "rewritten_question" in message:
                st.caption(
                    f"Understood question: {message['rewritten_question']}"
                )


# ---------------------------------
# Accept New Question
# ---------------------------------

question = st.chat_input("Ask something about your PDF...")


if question:

    # Step 1: Capture previous conversation
    # BEFORE adding the current question

    chat_history = [
        {
            "role": message["role"],
            "content": message["content"]
        }
        for message in st.session_state.messages[-6:]
    ]


    # Step 2: Store current user question

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })


    with st.chat_message("user"):
        st.markdown(question)


    # ---------------------------------
    # Generate Assistant Response
    # ---------------------------------

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:

                # Step 3: Send question and conversation history
                # to FastAPI backend

                response = requests.post(
                    ASK_URL,
                    json={
                        "question": question,
                        "chat_history": chat_history
                    },
                    timeout=180
                )

                response.raise_for_status()

                result = response.json()


                # Step 4: Extract backend response

                answer = result["answer"]
                sources = result["sources"]
                rewritten_question = result["rewritten_question"]


                # Step 5: Display answer

                st.markdown(answer)

                st.caption(
                    "Sources: Pages "
                    + ", ".join(map(str, sources))
                )

                st.caption(
                    f"Understood question: {rewritten_question}"
                )


                # Step 6: Store assistant response

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources,
                    "rewritten_question": rewritten_question
                })


            except requests.exceptions.RequestException as error:

                st.error(
                    f"Backend connection error: {error}"
                )

            except (KeyError, ValueError) as error:

                st.error(
                    f"Unexpected backend response: {error}"
                )
