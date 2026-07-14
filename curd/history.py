from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from models.history import History
from sqlalchemy import select, func, delete

from models.news import News


async def add_news_history(
        db: AsyncSession,
        user_id: int,
        news_id: int,
):
    query = select(History).where(History.user_id == user_id, History.news_id == news_id)
    result = await db.execute(query)
    history = result.scalar_one_or_none()
    if history is not None:
        history.view_time = datetime.now()
        await db.commit()
        await db.refresh(history)
        return history
    history = History(user_id=user_id, news_id=news_id)
    db.add(history)
    await db.commit()
    await db.refresh(history)
    return history


async def get_history_list(db: AsyncSession,
                           user_id: int,
                           page: int = 1,
                           limit: int = 10,
                           ):
    count_result = await db.execute(select(func.count(History.id)).where(History.user_id == user_id))
    total = count_result.scalar_one()
    offset = (page - 1) * limit
    query = (select(News, History.view_time.label("view_time"), History.id.label("history_id"))
             .join(History, History.news_id == News.id)
             .where(History.user_id == user_id)
             .order_by(History.view_time.desc())
             .offset(offset).limit(limit))
    result = await db.execute(query)
    rows = result.all()
    return rows, total


async def delete_history(db: AsyncSession,
                         user_id: int,
                         history_id: int):
    query = delete(History).where(History.user_id == user_id, History.news_id == history_id)
    result = await db.execute(query)
    await db.commit()
    if result.rowcount == 0:
        return False
    return True


async def clear_history(db: AsyncSession,
                        user_id: int):
    query = delete(History).where(History.user_id == user_id)
    result = await db.execute(query)
    await db.commit()
    return result.rowcount or 0
