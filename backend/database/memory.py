
import sqlite3
from pathlib import Path
from langgraph.checkpoint.sqlite import SqliteSaver


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Data directory
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# SQLite database path
DB_PATH = DATA_DIR / "checkpoints.db"

# Create database connection
connection = sqlite3.connect(
    str(DB_PATH),
    check_same_thread=False
)

# Create LangGraph memory
memory = SqliteSaver(connection)
