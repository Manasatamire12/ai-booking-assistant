import os
from dotenv import load_dotenv

# Load variables from .env if present
load_dotenv()

# ====== OPENAI / LLM CONFIG ======
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = "gpt-3.5-turbo"

# ====== VECTOR DB / RAG CONFIG ======
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
CHUNK_SIZE = 600
CHUNK_OVERLAP = 100
TOP_K = 4  # how many chunks to retrieve

# ====== BOOKING CONFIG ======
# You can change these to doctor / salon / hotel etc.
BOOKING_TYPES = [
    "General Consultation",
    "Dental Checkup",
    "Eye Examination",
    "Physiotherapy Session",
    "Health Check Package"
]

# ====== DATABASE CONFIG ======
DB_PATH = "bookings.db"

# ====== EMAIL CONFIG ======
# For local testing you can leave these blank and skip email,
# but for full assignment use a Gmail + App Password.
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")  # your gmail
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")  # app password
FROM_EMAIL = SMTP_USERNAME

# ====== MISC ======
MAX_MEMORY_MESSAGES = 20