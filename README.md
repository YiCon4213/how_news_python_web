# Hot News

一个前后端分离的新闻资讯学习项目。后端提供新闻浏览、用户认证、收藏与浏览历史 API；前端以移动端新闻应用的形式展示分类新闻、详情、个人中心和 AI 问答入口。


## 功能

- 新闻分类、分页列表、详情、阅读量与同类推荐
- 用户注册、登录、个人资料与密码修改
- 登录用户的新闻收藏和浏览历史
- Redis 缓存新闻分类与列表数据
- 移动端适配、主题切换、中英文切换
- 可选的 DashScope 兼容接口 AI 问答（需要自行配置 API Key）

## 架构

```text
Vue 3 + Vite + Vant + Pinia
            │ HTTP
            ▼
FastAPI 路由层 → CRUD / 缓存层 → PostgreSQL
                         └────→ Redis
```

| 目录 | 说明 |
| --- | --- |
| `routers/` | FastAPI 路由：新闻、用户、收藏、历史记录 |
| `curd/` | 数据访问和业务查询逻辑（目录名沿用原项目） |
| `models/` | SQLAlchemy 数据模型 |
| `schemas/` | Pydantic 请求/响应模型 |
| `config/` | 数据库与 Redis 配置 |
| `utils/` | 密码哈希、鉴权、统一响应与异常处理 |
| `xwzx-news/` | Vue 3 前端应用 |

## 技术栈

**后端：** Python、FastAPI、SQLAlchemy Async、Pydantic、asyncpg、Redis、Passlib/bcrypt、Uvicorn  
**前端：** Vue 3、Vite、Vue Router、Pinia、Vant、Axios、Vue I18n、Marked、DOMPurify  
**基础设施：** PostgreSQL、Redis、环境变量配置

## 本地运行

### 前置条件

- Python 3.10+（建议）
- Node.js 20+（建议）
- PostgreSQL 14+ 和 Redis 6+

### 1. 启动 PostgreSQL 与 Redis

创建一个 PostgreSQL 数据库，例如 `hot_news`，并按项目模型创建 `news_category`、`news`、`users`、`user_token`、`favorite`、`history` 等表及测试数据。

> 当前项目尚未提供数据库迁移和初始化脚本；这是优先级最高的后续改进项，详见“改进路线”。

### 2. 启动后端

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# 编辑 .env，填入本机 PostgreSQL 和 Redis 配置
uvicorn main:app --reload
```

后端默认监听 `http://127.0.0.1:8000`。启动后可访问 `http://127.0.0.1:8000/docs` 查看 OpenAPI 文档。

### 3. 启动前端

```powershell
cd xwzx-news
npm install
Copy-Item .env.example .env.local
# 若启用 AI 问答，在 .env.local 中填入 VITE_DASHSCOPE_API_KEY
npm run dev
```

Vite 会输出本地访问地址。默认后端地址为 `http://127.0.0.1:8000`，可通过 `VITE_API_BASE_URL` 覆盖。

## 构建与部署

前端生产构建：

```powershell
cd xwzx-news
npm run build
```

将生成的 `xwzx-news/dist/` 部署到静态站点服务；为单页应用配置历史路由回退至 `index.html`。后端可使用 Uvicorn/Gunicorn 部署，并通过环境变量传入 PostgreSQL、Redis 配置。生产环境应限制 CORS 来源、使用 HTTPS、把 AI 调用转移到后端，并由密钥管理服务提供敏感配置。

## 安全说明

- `.env`、`.env.local`、虚拟环境、IDE 配置和 `node_modules` 已被忽略。
- 前端的 `VITE_*` 变量在构建后对浏览器可见，**不能**承载长期 AI 密钥；当前仅作为本地演示方式。
- 使用过的 AI Key 应在服务商控制台撤销并重新生成。

## 后续改进方向

1. 引入 Alembic 迁移、Docker Compose、初始化数据和自动化测试，让项目可一键复现。
2. 将 UUID Token 改为可轮换的 JWT/Refresh Token 方案，增加密码策略、限流、审计和严格 CORS。
3. 建立新闻采集、去重、审核、搜索和推荐链路，并补充后台管理端。
4. 用 CI/CD、日志、监控、健康检查和性能压测提升工程化与可运维性。

## License

本项目暂未声明许可证。若准备公开协作或部署，请补充合适的开源许可证。
