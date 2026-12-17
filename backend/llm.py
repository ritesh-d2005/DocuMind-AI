
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

# Load environment variables from the project's .env file
load_dotenv()

def get_llm():

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing. Add it to your .env file.")

    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0,
        max_retries=2
    )

    return llm
