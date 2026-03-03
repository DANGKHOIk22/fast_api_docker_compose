"""
PostgreSQL connection helper using psycopg2.

All connection parameters are read from environment variables.
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor

from utils.logger import logger


def get_connection():
    """Return a new database connection."""
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "house_prediction"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
        cursor_factory=RealDictCursor,
    )


def init_db():
    """Create the predictions table if it doesn't exist."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS predictions (
                    id          SERIAL PRIMARY KEY,
                    input_text  TEXT NOT NULL,
                    predicted_price DOUBLE PRECISION NOT NULL,
                    created_at  TIMESTAMP DEFAULT NOW()
                );
                """
            )
        conn.commit()
        logger.info("Database initialised – predictions table ready.")
    except Exception as e:
        logger.error(f"Failed to initialise database: {e}")
        raise
    finally:
        conn.close()
