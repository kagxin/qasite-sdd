# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

<!-- SPECKIT START -->
For additional context about technologies to be used, project structure,
shell commands, and other important information, read the current plan
at `specs/001-qasite-mvp/plan.md`.
<!-- SPECKIT END -->

## 项目概览

QASite 是类 StackOverflow 的问答社区(前后端分离 SPA + RESTful API),用 [Spec-Kit](https://github.com/anthropics/spec-kit) 的 SDD 方法开发。`specs/<feature>/` 下的 `spec.md → plan.md → tasks.md` 是功能的真实源头,实现应对照这些文档。

宪法 `.specify/memory/constitution.md` 是开发决策的最高准则,优先于其他文档。关键约束:**所有 API 必须有集成测试覆盖(正常/异常/权限三类场景)**、Conventional Commits、feature 分支开发。新增/修改 API 时必须同步更新 `specs/.../contracts/api.md` 与 `backend/tests/integration/` 下对应测试。

## 常用命令

所有命令通过根目录 **Makefile** 执行,始终从仓库根目录运行。后端 Python 依赖装在 `backend/venv/`,Makefile 会自动激活该 venv。

### 开发环境
```bash
make install          # 创建 backend/venv + pip install -e ".[dev]" + npm install
make dev              # 仅启动 PostgreSQL (docker compose up -d db)
make dev-backend      # uvicorn app.main:app --reload --port 8000
make dev-frontend     # npm run dev  → http://localhost:5173
make migrate          # alembic upgrade head
make seed             # 导入初始数据 (backend/scripts/seed.py)
make setup            # 一键: install + migrate + seed + dev
```

### 测试
```bash
make test             # 全部后端测试
make test-integration # API 集成测试 (tests/integration/)
make test-auth        # 按模块: test-auth / test-questions / test-answers / test-users / test-votes
make test-cov         # 覆盖率报告
make test-frontend    # 前端 Vitest

# 运行单个测试用例(需手动激活 venv):
. backend/venv/bin/activate && cd backend && pytest tests/integration/test_auth.py::test_register -v
```

测试需要运行中的 PostgreSQL。`backend/tests/conftest.py` 自动把连接指向 `qasite_test` 库(从 `DATABASE_URL` 替换得到),每个用例 DROP + 重建表(走 `Base.metadata.create_all`,**不走 Alembic 迁移**),并通过 `app.dependency_overrides[get_db]` 注入测试 session。本地跑测试前先 `make dev` 启动 db,并手动创建 `qasite_test` 库:`docker compose exec db psql -U postgres -d postgres -c "CREATE DATABASE qasite_test"`。

### 代码质量
```bash
make lint             # ruff check (后端) + eslint (前端)
make format           # ruff format (后端) + prettier (前端)
```

后端 ruff(`backend/pyproject.toml`):line-length 100,启用 `E/F/I/UP/B`,忽略 `E501`;pytest `asyncio_mode = "auto"`。前端构建先跑 `vue-tsc` 类型检查再 `vite build`。

## 架构

### 后端 (backend/)

FastAPI + SQLAlchemy 2.0 **async** + asyncpg + PostgreSQL 17。入口 `app/main.py`,所有路由统一挂在 `/api/v1` 下,且 `redirect_slashes=False`(**URL 末尾不带斜杠**)。全局异常处理器把未捕获异常统一转成 500。

**分层(注意:无 services 层)**:`plan.md` 规划了 `app/services/` 业务逻辑层,但当前实现中该目录为空——业务逻辑直接写在 `app/api/*.py` 的路由处理函数里,直接操作 `app/models/`(SQLAlchemy ORM)与 `app/schemas/`(Pydantic 请求/响应)。改业务逻辑时直接改 api 路由,无需新建 service。

**数据库与依赖注入**:`app/database.py` 的 `get_db()` 是核心依赖,每个请求结束自动 commit、异常自动 rollback。所有模型继承 `Base`;`app/models/__init__.py` 统一聚合导入所有模型——Alembic 的 `env.py` 和测试的 `conftest.py` 都依赖此聚合,**新增模型必须在此注册**。主键统一用 UUID(`uuid4`)。

**认证(JWT + HttpOnly Cookie,非 Bearer header)**:
- `app/utils/security.py`:bcrypt 密码哈希 + JWT 签发/校验。access token 15 分钟,refresh token 7 天。
- `app/middleware/auth.py` 提供两个 FastAPI 依赖:`get_current_user`(无凭证抛 401)与 `get_optional_user`(返回 `None`)。路由用 `Depends(...)` 声明鉴权需求。
- refresh token 在 DB 中存的是 **sha256 哈希**(`RefreshToken` 模型,`is_revoked` 支持吊销)。
- 前端 axios `withCredentials: true` 自动携带 cookie;Vite dev server 把 `/api` 代理到 `localhost:8000`。
- ⚠️ `SECRET_KEY` 默认每次启动随机生成(`config.py` 的 `secrets.token_urlsafe`),重启后所有已签发 token 失效——生产环境必须通过环境变量固定。

**Markdown 与全文搜索**:
- 问题/回答的 `body` 存 Markdown 原文,`body_html` 存渲染后 HTML(`app/utils/markdown.py`,用 bleach 净化防 XSS)。创建/更新时两份同时写入。
- `Question.search_vector` 是 `TSVECTOR` 列,`scripts/init-db.sh` 在 db 容器初始化时安装 zhparser 中文分词扩展。但当前 `list_questions` 的搜索实现用的是 `title.ilike('%...%')`,**并未真正使用 TSVECTOR 全文检索**——这是已知待完善点,改搜索时注意对齐 plan.md 的全文检索设计。

**配置**:`app/config.py` 用 pydantic-settings 从 `.env` 读取(`DATABASE_URL`、`SECRET_KEY`、`CORS_ORIGINS` 等)。

**数据库迁移**:Alembic(`backend/alembic/`),`env.py` 用 async engine 并从 `settings.DATABASE_URL` 取连接串。`make migrate` 应用,`make migrate-create MSG="描述"` 自动生成新版本。

### 前端 (frontend/)

Vue 3 + TypeScript + Vite + Element Plus + Pinia + vue-router + vue-i18n。
- `src/api/client.ts`:axios 实例,`baseURL: '/api/v1'`,401 拦截器跳转 `/login`(对 `/auth/me` 放行,因为未登录时 401 是预期)。
- `src/stores/`:Pinia 状态(auth/question/user);`src/pages/` 路由页;`src/components/` 通用组件。
- `@` 别名指向 `src/`(`vite.config.ts` + `tsconfig.json`)。

### Docker

`docker-compose.yaml` 起 db / backend / frontend 三服务。db 容器把 `scripts/init-db.sh` 挂载到 `docker-entrypoint-initdb.d/` 以自动安装 zhparser 扩展;`make up` 全量启动,`make dev` 仅起 db(开发时前后端本地跑)。
