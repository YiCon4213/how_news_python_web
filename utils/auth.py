from urllib.request import Request
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Header, HTTPException, Depends
from starlette import status

from curd import users
from config.db_config import get_db


async def get_current_auth(
        authorization: str = Header(..., alias='Authorization'),
        db: AsyncSession = Depends(get_db)
):
    # token = authorization.split(' ')[1]
    token = authorization.replace('Bearer ', '')
    user = await users.get_user_by_token(db, token)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="无效令牌或已过期令牌")
    return user

