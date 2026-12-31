import logging
import os

from sqlalchemy import create_engine
from sqlalchemy.engine import URL

logger = logging.getLogger(__name__)

def get_engine():

    try:
        DATABASE_URL = URL.create(
            drivername="postgresql+psycopg2",
            username=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            host=os.getenv("DB_HOST"),
            port=int(os.getenv("DB_PORT")),
            database=os.getenv("DB_NAME")
        )

        engine = create_engine(DATABASE_URL)
        
        logger.info("Engine created!")
        
        return engine

    except Exception as e:    
        logger.error(f"Engine failed: {e}")
        raise