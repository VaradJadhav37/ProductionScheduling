from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os

def _api_key():
    load_dotenv()
    key = os.getenv("GROQ_API_KEY") or os.getenv("GROK_API_KEY")
    if not key:
        raise ValueError(
            "Missing Groq API key. Add GROQ_API_KEY to the app's Streamlit "
            "Secrets settings, or to your local .env file."
        )
    return key

def interpret_llm():
    interpretation_llm = ChatGroq(
    api_key=_api_key(),
    model="openai/gpt-oss-120b",
    temperature=0 
    )
    return interpretation_llm

def negate_llm():
    negotiation_llm = ChatGroq(
    api_key=_api_key(),
    model="openai/gpt-oss-120b",
    temperature=0.2  
    )
    return negotiation_llm

