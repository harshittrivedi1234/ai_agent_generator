import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL   = os.getenv("GROQ_MODEL", "llama3-70b-8192")


def validate():
    if not GROQ_API_KEY or GROQ_API_KEY == "your_groq_api_key_here":
        raise EnvironmentError(
            "\n\n[ERROR] GROQ_API_KEY missing!\n"
            "Steps:\n"
            "  1. Copy .env.example -> .env\n"
            "  2. Paste your key from https://console.groq.com\n"
            "  3. Re-run the script.\n"
        )
