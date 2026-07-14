import uuid
from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from models.users import User, UserToken
from schemas.users import UserRequest, UserUpdateRequest
from utils import security


async def get_user_by_username(db: AsyncSession, username: str):
    query = select(User).where(User.username == username)
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def create_user(db: AsyncSession, user_data: UserRequest):
    hashed_password = security.get_password_hash(user_data.password)
    new_user = User(username=user_data.username, password=hashed_password)
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user


async def create_token(db: AsyncSession, user_id: int):
    token = str(uuid.uuid4())
    expire_at = datetime.now() + timedelta(days=7)
    query = select(UserToken).where(UserToken.user_id == user_id)
    result = await db.execute(query)
    user_token = result.scalar_one_or_none()
    if user_token:
        user_token.token = token
        user_token.expire_at = expire_at
    else:
        user_token = UserToken(user_id=user_id, token=token, expires_at=expire_at)
        db.add(user_token)
        await db.commit()
    return token


async def login(db: AsyncSession, user_data: UserRequest):
    user = await get_user_by_username(db, user_data.username)
    if not user:
        return None
    if not security.verify_password(user_data.password, user.password):
        return None
    return user


async def get_user_by_token(db: AsyncSession, token: str):
    query = select(UserToken).where(UserToken.token == token)
    result = await db.execute(query)
    db_token = result.scalar_one_or_none()
    if not db_token or db_token.expires_at < datetime.now():
        return None
    query = select(User).where(User.id == db_token.user_id)
    result = await db.execute(query)
    return result.scalar_one_or_none()


# 用户更新方法
async def update_user(db: AsyncSession, username: str, user_data: UserUpdateRequest):
    # update(User).where(User.username == username).values(字段 = 值， 字段=值)
    # user_data 是一个Pydantic类型，得到字典——》**解包
    # 没有设置值的不更新
    query = update(User).where(User.username == username).values(**user_data.model_dump(
        exclude_unset=True,
        exclude_none=True,
    ))
    result = await db.execute(query)
    await db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail='User not found')

    updated_user = await get_user_by_username(db, user_data.username)
    return updated_user


async def chang_password(db: AsyncSession, user1: User, old_password: str, new_password: str):
    if not security.verify_password(old_password, user1.password):
        return False
    hashed_password = security.get_password_hash(new_password)
    user1.password = hashed_password
    # 更新：由SQLAlchemy真正接管这个 User 对象，确保可以 commit
    # 规避可能存在的session 过期或者关闭导致的不能提交的问题
    db.add(user1)
    await db.commit()
    await db.refresh(user1)
    return True
