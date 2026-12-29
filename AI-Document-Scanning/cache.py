import redis
from redis.retry import Retry
from redis.backoff import NoBackoff

redis_client = redis.Redis(
    host= 'localhost',
    port= 6379,
    db= 0,
    decode_responses = True,
    socket_connect_timeout = 1,
    socket_timeout = 1,
    retry = Retry(NoBackoff(), 0)
)

def get_cache(question:str):
    try:
        key = "document:" + question.lower().strip()
        return redis_client.get(key)
    except redis.exceptions.RedisError:
        return None

def set_cache(question:str,response:str):
    try:
        key = "document:" + question.lower().strip()
        redis_client.setex(key,3600,response)
    except redis.exceptions.RedisError:
        pass

def clear_cache():
    try:
        keys = list(redis_client.scan_iter("document:*"))

        if keys:
            return redis_client.delete(*keys)

        return 0

    except redis.exceptions.RedisError:
        return None