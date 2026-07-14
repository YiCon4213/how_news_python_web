import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import DateTime, func, Column, Integer, String, select
from sqlalchemy.sql.functions import user
from starlette import status

from curd import news, users
from sqlalchemy.ext.asyncio import AsyncSession
from config.db_config import get_db
from models.users import User
from schemas.users import UserRequest, UserAuthResponse, UserInfoResponse, UserUpdateRequest, UserChangePasswordRequest
from utils.response import success_response
from utils.auth import get_current_auth

router = APIRouter(prefix="/api/user", tags=["users"])


@router.post("/register")
async def register(user_data: UserRequest, db: AsyncSession = Depends(get_db)):
    e_user = await users.get_user_by_username(db, user_data.username)
    if e_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户已存在")
    user = await users.create_user(db, user_data)
    token = await users.create_token(db, user.id)
    # 验证用户是否存在——注册用户
    # return {
    #     "code": 200,
    #     "message": "success",
    #     "data": {
    #         "token": token,
    #         "userInfo": {
    #             "id": user.id,
    #             "username": user.username,
    #             "bio": user.bio,
    #             "avatar": user.avatar
    #         }
    #
    #     }
    #
    # }
    response_data = UserAuthResponse(token=token, user_info=UserInfoResponse.model_validate(user))
    return success_response(message="注册成功", data=response_data)


@router.post("/login")
async def login_user(user_data: UserRequest, db: AsyncSession = Depends(get_db)):
    # 用户登录需要做什么，验证用户是否存在——密码是否正确——获取token-响应结果
    e_user = await users.login(db, user_data)
    if not e_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
    token = await users.create_token(db, e_user.id)
    response_data = UserAuthResponse(token=token, user_info=UserInfoResponse.model_validate(user))
    return success_response(message="登录成功", data=response_data)


@router.get("/info")  # 请求头的审核，获取请求头，然后拿到token，用token来收用户——id——用户，得到用户信息。
async def get_user_info(user1: User = Depends(get_current_auth)):
    return success_response(message="查询成功", data=UserInfoResponse.model_validate(user1))


# 更新用户信息的功能
@router.put("/update")
async def update_user_info(user_data: UserUpdateRequest, user2: User = Depends(get_current_auth),
                           db: AsyncSession = Depends(get_db)):
    user3 = await users.update_user(db, user2.username, user_data)
    return success_response(message="更新用户成功", data=UserInfoResponse.model_validate(user3))


# 修改密码
@router.put("/password")
async def update_password(
        password_data: UserChangePasswordRequest,
        user2: User = Depends(get_current_auth),
        db: AsyncSession = Depends(get_db)
):
    res_change_pwd = await users.chang_password(db, user2, password_data.password,password_data.new_password)
    if not res_change_pwd:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail="修改密码失败，请重新尝试")
    return success_response(message="修改密码成功")
