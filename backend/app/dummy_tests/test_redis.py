import os
import redis
from dotenv import load_dotenv

load_dotenv()

client = redis.Redis(
    host=os.getenv("REDIS_HOST"),
    port=int(os.getenv("REDIS_PORT")),
    username=os.getenv("REDIS_USERNAME", "default"),
    password=os.getenv("REDIS_PASSWORD"),
    db=int(os.getenv("REDIS_DB", "0")),
    ssl=True,
    ssl_cert_reqs="required",
    decode_responses=True
)

try:
    print("Redis connection:", client.ping())
    print("Redis connected successfully!")

except redis.RedisError as error:
    print("Redis connection failed:", error)