import psycopg2
import redis
import os
import time

# --------------------
# Database & Redis
# --------------------

redis_client = redis.Redis(
    host="redis",
    port=6379,
    decode_responses=True,
    socket_timeout=0.05
)

def get_db(retries=10, delay=2):
    for attempt in range(retries):
        try:
            return psycopg2.connect(
                host="postgres",
                database=os.getenv("POSTGRES_DB", "ad_platform"),
                user=os.getenv("POSTGRES_USER", "ads_user"),
                password=os.getenv("POSTGRES_PASSWORD", "ads_pass"),
            )
        except psycopg2.OperationalError as e:
            print(f"Postgres not ready (attempt {attempt+1}/{retries})")
            time.sleep(delay)

    raise Exception("Database connection failed after retries")
