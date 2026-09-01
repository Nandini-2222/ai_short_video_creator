import os

from dotenv import load_dotenv


# ==========================================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================================

load_dotenv()


# ==========================================================
# TAVILY
# ==========================================================

TAVILY_API_KEY = os.getenv(
    "TAVILY_API_KEY"
)


# ==========================================================
# LOCAL OPEN-SOURCE MODEL
# ==========================================================

LOCAL_MODEL = os.getenv(
    "LOCAL_MODEL",
    "qwen2.5:7b"
)


OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434/api/generate"
)