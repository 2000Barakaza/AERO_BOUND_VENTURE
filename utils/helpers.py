import hashlib
import json

def build_redis_key(payload: dict) -> str:
    # Sort dict for consistent hashing
    sorted_payload = json.dumps(payload, sort_keys=True)
    return hashlib.md5(sorted_payload.encode()).hexdigest()

def normalize_search_payload(payload: dict) -> dict:
    # Example normalization: remove empty fields, etc.
    return {k: v for k, v in payload.items() if v is not None}




