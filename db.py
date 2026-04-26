# db.py

import os
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL is not set. Add a .env file with a line like:\n"
        "DATABASE_URL=postgresql://username:password@127.0.0.1:5432/database_name"
    )

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)