from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict
from schemas.base import NewsItemBase


class FavoriteCheckResponse(BaseModel):
    is_favorite: bool = Field(..., alias='isFavorite')
    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )


class FavoriteAddRequest(BaseModel):
    news_id: int = Field(..., alias='newsId')


class FavoriteNewsItemResponse(NewsItemBase):
    favorite_id: int = Field(..., alias='favoriteID')
    favorite_time: datetime = Field(..., alias='favoriteTime')
    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )


class FavoriteListResponse(BaseModel):
    list: list[FavoriteNewsItemResponse]
    total: int
    has_more: bool = Field(..., alias='hasMore')

    model_config = ConfigDict(
        # 字段名兼容，允许从orm提取属性值
        populate_by_name=True,
        from_attributes=True
    )
