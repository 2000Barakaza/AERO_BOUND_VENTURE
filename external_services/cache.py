# backend/external_services/cache.py
import redis
import json
import os

# Connect to Redis (inside Docker)
redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis-1"),
    port=6379,
    db=0,
    decode_responses=True
)

class RedisCache:
    def get(self, key: str):
        try:
            data = redis_client.get(key)
            return json.loads(data) if data else None
        except Exception as e:
            print(f"[Redis] GET error: {e}")
            return None

    def set(self, key: str, value: dict, ttl: int = 3600) -> bool:
        try:
            redis_client.setex(key, ttl, json.dumps(value))
            return True
        except Exception as e:
            print(f"[Redis] SET error: {e}")
            return False

# This is the object your code uses
redis_cache = RedisCache()



