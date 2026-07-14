import json
import os
from typing import Any

import redis.asyncio as redis


REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_DB = int(os.getenv("REDIS_DB", "0"))

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB,
    decode_responses=True,
)


async def get_cache(key: str):
    try:
        return await redis_client.get(key)
    except Exception as error:
        print(f"获取缓存失败: {error}")
        return None


async def get_json_cache(key: str):
    try:
        data = await redis_client.get(key)
        return json.loads(data) if data else None
    except Exception as error:
        print(f"获取 JSON 缓存失败: {error}")
        return None


async def set_cache(key: str, value: Any, expire: int = 3600):
    try:
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False)
        await redis_client.setex(key, expire, value)
        return True
    except Exception as error:
        print(f"设置缓存失败: {error}")
        return False
