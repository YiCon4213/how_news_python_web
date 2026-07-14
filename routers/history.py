from fastapi import APIRouter, Depends, Query, HTTPException
from starlette import status

from utils.auth import get_current_auth
from models.users import User
from schemas.history import HistoryAddRequest, HistoryNewsItemResponse, HistoryListResponse
from sqlalchemy.ext.asyncio import AsyncSession
from config.db_config import get_db
from curd import history
from utils.response import success_response

router = APIRouter(prefix="/api/history", tags=["history"])


@router.post("/add")
async def add_history(
        data: HistoryAddRequest,
        user: User = Depends(get_current_auth),
        db: AsyncSession = Depends(get_db)):
    result = await history.add_news_history(db, user.id, data.news_id)
    return success_response(message="添加成功", data=result)


@router.get("/list")
async def get_history_list(
        page: int = Query(default=1, ge=1),
        page_size: int = Query(default=10, ge=1, le=100, alias="pageSize"),
        user: User = Depends(get_current_auth),
        db: AsyncSession = Depends(get_db)
):
    rows, total = await history.get_history_list(db, user.id, page, page_size)
    has_more = total > page_size * page
    history_list = [HistoryNewsItemResponse.model_validate({
        **news.__dict__,
        "view_time": view_time,
        "history_id": history_id,
    }) for news, view_time, history_id in rows]
    date = HistoryListResponse(list=history_list, total=total, has_more=has_more)
    return success_response(message="获取成功", data=date)


@router.delete("/delete/{history_id}")
async def delete_history(
        history_id: int,
        user: User = Depends(get_current_auth),
        db: AsyncSession = Depends(get_db)):
    result = await history.delete_history(db, user.id, history_id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="未找到")
    return success_response(message="成功删除")


@router.delete("/clear")
async def clear_history(
        user: User = Depends(get_current_auth),
        db: AsyncSession = Depends(get_db)):
    result = await history.clear_history(db, user.id)
    return success_response(message="清空成功")

