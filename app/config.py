import os
from dotenv import load_dotenv

load_dotenv()

class Settings:

    SQLSERVER_CONNECTION_STRING = os.getenv(
        "SQLSERVER_CONNECTION_STRING", ""
    )

    GROQ_API_KEY = os.getenv(
        "GROQ_API_KEY", ""
    )

    GROQ_MODEL = os.getenv(
        "GROQ_MODEL", "llama-3.1-8b-instant"
    )

settings = Settings()