from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import DateTime, func, Column, Integer, String, select
from curd import news
from curd import news_cache
from sqlalchemy.ext.asyncio import AsyncSession
from config.db_config import get_db

router = APIRouter(prefix="/api/news", tags=["news"])


# 1模块化路由——API 接口规范文档
# 2定义模型类——数据库表，数据库设计文档
# 3在cuda文件夹中传建我呢见封装和操作数据的库的方法
# 4在路由处理函数里面调用crud封装好的方法，响应结果

# 我认为接口的数量对应着功能，即用户能够实现的东西，
# 每一个接口意味一个请求，请求的入口来着用户的操作产生
# 接受到请求，那么我就要去给回应了，服务里面可以调用的功能可以多，根据的信息，提供所有需要的功能！
# 在开发时，要思考边界限定和错误情况，思考代码可以如何优化，模拟使用时可能出现的各种情况。
# 哪些参数是我可以直接用的，哪些是我要先处理的
# 传递到方法的参数要是自定义类还是拆解后的结果？
# 数据库查询除了能够找到限定的东西外，还能统计，还能更新啥的，限定数量，结果排序，多去了解数据库的使用是有必要的！
# 考虑如果得不到怎么办这个问题

@router.get("/categories")
async def get_category(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    categories = await news_cache.get_categories(db, skip, limit)
    return {
        "code": 200,
        "message": "success",
        "data": categories
    }


@router.get("/list")
async def get_list(
        db: AsyncSession = Depends(get_db),
        category_id: int = Query(..., alias="categoryId"),
        page: int = 1,
        pagesize: int = Query(10, alias="pageSize", le=100),
):
    offset = (page - 1) * pagesize
    news_list = await news_cache.get_news(db, category_id, offset, pagesize)
    total = await news.get_total(db, category_id)
    have_more = (offset + pagesize) < total
    return {
        "code": 200,
        "message": "success",
        "data":
            {
                "list": news_list,
                "total": total,
                "hasMore": have_more
            }
    }


@router.get("/detail")
async def get_detail(
        db: AsyncSession = Depends(get_db),
        news_id: int = Query(..., alias="id")
):
    # 需要考虑边界，需要考虑错误情况
    new = await news.get_detail(db, news_id)
    if not new:
        raise HTTPException(status_code=404, detail="找不到该新闻")
    is_increase = await news.increase_news_views(db, news_id)
    if not is_increase:
        raise HTTPException(status_code=404, detail="找不到新闻")
    new2 = await news.get_related_news(db, news_id, new.category_id, 5)
    return {
        "code": 200,
        "message": "success",
        "data": {
            "id": news_id,
            "title": new.title,
            "image": new.image,
            "author": new.author,
            "publishTime": new.publish_time,
            "content": new.content,
            "categoryID": new.category_id,
            "view": new.views,
            "relatedNews": new2
        }
    }
