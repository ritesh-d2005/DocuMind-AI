
import streamlit as st
import requests


# Page configuration
st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📚",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000/upload"


# Application heading
st.title("📚 DocuMind AI")
st.subheader("Your AI-powered document intelligence platform")

st.write(
    "Upload a PDF document and let DocuMind AI extract "
    "and display its content."
)

st.divider()


# PDF upload section
uploaded_file = st.file_uploader(
    "Choose a PDF document",
    type=["pdf"]
)


# Process button
if uploaded_file is not None:

    st.success(f"Selected file: {uploaded_file.name}")

    if st.button("Upload and Extract Text", type="primary"):

        try:
            with st.spinner("Uploading and processing your PDF..."):

                response = requests.post(
                    API_URL,
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            "application/pdf"
                        )
                    },
                    timeout=180
                )

            # Handle backend errors
            if response.status_code != 200:
                try:
                    error_data = response.json()
                    error_message = error_data.get(
                        "detail", "Something went wrong."
                    )
                except ValueError:
                    error_message = response.text

                st.error(f"Backend error: {error_message}")

            else:
                result = response.json()

                st.success(result["message"])

                # Display document information
                st.subheader("Document Information")

                col1, col2 = st.columns(2)

                col1.metric("Total Pages", result["total_pages"])
                col2.write(f"**Filename:** {result['filename']}")

                st.divider()

                # Display extracted content page by page
                st.subheader("Extracted Document Content")

                for page in result["pages"]:

                    with st.expander(
                        f"Page {page['page_number']}"
                    ):
                        st.write(page["text"] or "No text found on this page.")

        except requests.exceptions.ConnectionError:
            st.error(
                "Cannot connect to FastAPI. "
                "Make sure the backend server is running."
            )

        except requests.exceptions.Timeout:
            st.error(
                "The request took too long. "
                "Try a smaller PDF or increase the timeout."
            )

        except requests.exceptions.RequestException as error:
            st.error(f"Request failed: {error}")
