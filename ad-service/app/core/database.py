import psycopg2
import redis

# --------------------
# Database & Redis
# --------------------

redis_client = redis.Redis(
    host="redis",
    port=6379,
    decode_responses=True,
    socket_timeout=0.05
)

def get_db():
    return psycopg2.connect(
        host="postgres",
        dbname="ad_platform",
        user="ads_user",
        password="ads_pass",
        connect_timeout=1
    )
