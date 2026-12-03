import os
import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return psycopg.connect(
        host="localhost",
        port=5432,
        dbname="pineridge_golfclub",
        user="postgres",
        password=os.environ["PINERIDGE_DB_PASSWORD"]
    )
