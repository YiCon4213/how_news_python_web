from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config.db_config import get_db
from models.users import User
from utils.auth import get_current_auth
from utils.response import success_response
from curd import favorite
from schemas.favorite import FavoriteCheckResponse, FavoriteAddRequest, FavoriteListResponse

router = APIRouter(prefix="/api/favorite", tags=["favorite"])


@router.get("/check")
async def check_favorite(
        news_id: int = Query(..., alias="newsId"),
        uesr: User = Depends(get_current_auth),
        db: AsyncSession = Depends(get_db)
):
    is_favorite = await favorite.is_news_favorite(db, uesr.id, news_id)
    return success_response(message="检查收藏状态成功", data=FavoriteCheckResponse(is_favorite=is_favorite))


@router.post("/add")
async def add_favorite(
        data: FavoriteAddRequest,
        uesr: User = Depends(get_current_auth),
        db: AsyncSession = Depends(get_db)
):
    result = await favorite.add_news_favorite(db, uesr.id, data.news_id)
    return success_response(message="收藏成功", data=result)


@router.delete("/remove")
async def remove_favorite(
        news_id: int = Query(..., alias="newsId"),
        uesr: User = Depends(get_current_auth),
        db: AsyncSession = Depends(get_db)
):
    result = await favorite.remove_favorite(db, uesr.id, news_id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="未找到")
    return success_response(message="取消收藏成功", data=None)


@router.get("/list")
async def get_favorites_list(
        page: int = Query(1, ge=1),
        page_size: int = Query(10, ge=1, le=100, alias="pageSize"),
        uesr: User = Depends(get_current_auth),
        db: AsyncSession = Depends(get_db)
):
    rows, total = await favorite.get_favorites_list(db, uesr.id, page, page_size)
    favorite_list = [{
        **news.__dict__,
        "favorite_time": favorite_time,
        "favorite_id": favorite_id
    } for news, favorite_time, favorite_id in rows]
    has_more = total > page_size * page
    data = FavoriteListResponse(list=favorite_list, total=total, has_more=has_more)
    return success_response(message="获取收藏列表成功", data=data)


@router.delete("/{clear}")
async def clear_favorite(
        uesr: User = Depends(get_current_auth),
        db: AsyncSession = Depends(get_db)
):
    count = await favorite.remove_all_favorites(db, uesr.id)
    return success_response(message=f"清空了{count}条记录")
