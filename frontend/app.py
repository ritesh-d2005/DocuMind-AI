
import streamlit as st
import requests

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📚",
    layout="wide"
)

UPLOAD_URL = "http://127.0.0.1:8000/upload"
ASK_URL = "http://127.0.0.1:8000/ask"


# Initialize session state
if "documents" not in st.session_state:
    st.session_state.documents = {}

if "chat_histories" not in st.session_state:
    st.session_state.chat_histories = {}


st.title("📚 DocuMind AI")
st.subheader("Your intelligent document assistant")


# -------------------------------
# PDF Upload Section
# -------------------------------

st.header("Upload Documents")

uploaded_files = st.file_uploader(
    "Choose PDF files",
    type=["pdf"],
    accept_multiple_files=True
)

if st.button("Upload PDFs"):

    if not uploaded_files:
        st.warning("Please select at least one PDF.")

    else:

        for uploaded_file in uploaded_files:

            with st.spinner(f"Processing {uploaded_file.name}..."):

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
                        timeout=300
                    )

                    response.raise_for_status()

                    result = response.json()

                    document_id = result["document_id"]

                    st.session_state.documents[document_id] = {
                        "document_id": document_id,
                        "filename": result["filename"],
                        "total_pages": result["total_pages"],
                        "total_chunks": result["total_chunks"]
                    }

                    st.session_state.chat_histories[document_id] = []

                    st.success(
                        f"{uploaded_file.name} uploaded successfully!"
                    )

                except requests.exceptions.RequestException as error:
                    st.error(
                        f"Error uploading {uploaded_file.name}: {error}"
                    )

                except (KeyError, ValueError) as error:
                    st.error(
                        f"Unexpected response for {uploaded_file.name}: {error}"
                    )


st.divider()


# -------------------------------
# Uploaded Documents Section
# -------------------------------

st.header("Your Documents")

if st.session_state.documents:

    for document in st.session_state.documents.values():

        st.write(f"📄 **{document['filename']}**")
        st.caption(
            f"Pages: {document['total_pages']} | "
            f"Chunks: {document['total_chunks']}"
        )

else:
    st.info("No documents uploaded yet.")


st.divider()


# -------------------------------
# Document Selection
# -------------------------------

st.header("Chat with Your Document")

if st.session_state.documents:

    selected_document_id = st.selectbox(
        "Select a document",
        options=list(st.session_state.documents.keys()),
        format_func=lambda document_id: (
            st.session_state.documents[document_id]["filename"]
        )
    )

    selected_document = st.session_state.documents[
        selected_document_id
    ]

    st.caption(
        f"Selected: {selected_document['filename']}"
    )


    # -------------------------------
    # Display Selected Document Chat
    # -------------------------------

    messages = st.session_state.chat_histories[
        selected_document_id
    ]

    for message in messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message["role"] == "assistant":

                if message.get("sources"):
                    st.caption(
                        "Sources: Pages "
                        + ", ".join(map(str, message["sources"]))
                    )

                if message.get("rewritten_question"):
                    st.caption(
                        f"Understood question: "
                        f"{message['rewritten_question']}"
                    )


    # -------------------------------
    # Ask Question
    # -------------------------------

    question = st.chat_input(
        f"Ask something about {selected_document['filename']}..."
    )

    if question:

        chat_history = [
            {
                "role": message["role"],
                "content": message["content"]
            }
            for message in messages[-6:]
        ]

        messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:

                    response = requests.post(
                        ASK_URL,
                        json={
                            "question": question,
                            "document_id": selected_document_id,
                            "chat_history": chat_history
                        },
                        timeout=180
                    )

                    response.raise_for_status()

                    result = response.json()

                    answer = result["answer"]
                    sources = result["sources"]
                    rewritten_question = result["rewritten_question"]

                    st.markdown(answer)

                    st.caption(
                        "Sources: Pages "
                        + ", ".join(map(str, sources))
                    )

                    st.caption(
                        f"Understood question: {rewritten_question}"
                    )

                    messages.append({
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

else:

    st.info("Upload a PDF to start chatting with your documents.")
