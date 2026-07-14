from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from models.news import Category, News


async def get_categories(db: AsyncSession, skip: int = 0, limit: int = 100):    # 获取新闻分类
    stmt = select(Category).offset(skip).limit(limit)
    result = await db.execute(stmt)
    categories = result.scalars().all()
    return categories


async def get_news(db: AsyncSession, category_id, skip: int = 0, page_size: int = 10):  # 获取分类id下的所有新闻
    stmt = select(News).where(News.category_id == category_id).offset(skip).limit(page_size)
    result = await db.execute(stmt)
    news = result.scalars().all()
    return news


async def get_total(db: AsyncSession, category_id):    # 获取分类id下的所有新闻的总数
    stmt = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(stmt)
    return result.scalar_one()


async def get_detail(db: AsyncSession, id: int):    # 根据新闻id获取该新闻细节
    stmt = select(News).where(News.id == id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def increase_news_views(db: AsyncSession, new_id: int):   # 更新新闻点击量
    stmt = update(News).where(News.id == new_id).values(views=News.views + 1)
    result = await db.execute(stmt)
    await db.commit()
    # 更新数据库时，需要获取到命中的数量，确保真的更新到了数据
    return result.rowcount > 0


async def get_related_news(db: AsyncSession, news_id: int, category_id: int, limit: int = 5):   # 获取相关新闻。排除自身，限定数量，优先排序条件
    stmt = select(News).where((News.id != news_id) & (News.category_id == category_id)
                              ).order_by(
        News.views.desc(),
        News.publish_time.desc()
    ).limit(limit)
    result = await db.execute(stmt)
    related_news = result.scalars().all()
    return [{
        "id": new.id,
        "title": new.title,
        "image": new.image,
        "author": new.author,
        "publishTime": new.publish_time,
        "content": new.content,
        "categoryID": new.category_id,
        "view": new.views
    } for new in related_news]

