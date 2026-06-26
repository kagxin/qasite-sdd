# 实施计划：QASite MVP

**功能分支**: `001-qasite-mvp` | **日期**: 2026-06-25 | **规格**: [spec.md](./spec.md)

**输入**: 功能规格说明 `specs/001-qasite-mvp/spec.md`

## 摘要

QASite MVP 是一个类 StackOverflow 的问答网站最小可行产品。核心功能包括：用户注册登录、提问回答、全文搜索、投票采纳、声誉系统。采用前后端分离架构，后端 Python + FastAPI，前端 Vue 3 + TypeScript，数据库 PostgreSQL 17 配合全文检索。

## 技术上下文

**Language/Version**: Python 3.12+（后端）, TypeScript 5.x（前端）

**Primary Dependencies**: FastAPI 0.115+, SQLAlchemy 2.0, Vue 3.5+, Vite 6.x, Element Plus, Pinia

**Storage**: PostgreSQL 17（结构化数据 + 全文检索）

**Testing**: pytest + pytest-asyncio（后端）, Vitest + @vue/test-utils（前端）

**Target Platform**: Web（Linux 服务器 + 现代浏览器）

**Project Type**: web-service（前后端分离 SPA + RESTful API）

**Performance Goals**: 首屏加载 < 2 秒，搜索响应 < 1 秒

**Constraints**: 100 并发用户，中文优先，响应式设计

**Scale/Scope**: MVP，预计初期用户 100-1000 人

## 宪法合规检查

*GATE: Phase 0 研究前必须通过，Phase 1 设计后重新检查。*

| 原则 | 合规状态 | 说明 |
|------|---------|------|
| I. 用户体验优先 | ✅ 通过 | 提问 3 步完成，Markdown 预览，首屏 < 2s，即时反馈 |
| II. 内容质量驱动 | ✅ 通过 | 投票系统，编辑历史（通过 body_html 版本），采纳机制 |
| III. 声誉与激励体系 | ✅ 通过 | 声誉值动态变化，ReputationLog 记录，规则公开 |
| IV. 搜索与可发现性 | ✅ 通过 | PostgreSQL 全文检索，标签筛选，按相关性/时间/投票排序 |
| V. 社区自治与审核 | ⚠️ 部分 | MVP 阶段暂不实现审核队列和举报机制，后续版本补充 |
| VI. 安全与数据保护 | ✅ 通过 | bcrypt 密码哈希，JWT HttpOnly Cookie，API 鉴权，XSS/CSRF 防护 |
| 技术约束-前后端分离 | ✅ 通过 | SPA + RESTful API |
| 技术约束-数据库 | ✅ 通过 | PostgreSQL + 全文检索 |
| 技术约束-可扩展性 | ✅ 通过 | 无状态 API，支持水平扩展 |
| 技术约束-国际化 | ✅ 通过 | vue-i18n 预留，v1 中文 |
| 技术约束-响应式 | ✅ 通过 | Element Plus + Vant 适配 |
| 开发工作流-代码审查 | ✅ 通过 | 代码审查要求已记录 |
| 开发工作流-测试覆盖 | ✅ 通过 | 核心业务逻辑 > 80% 覆盖率 |
| 开发工作流-提交规范 | ✅ 通过 | Conventional Commits |
| 开发工作流-分支策略 | ✅ 通过 | feature 分支开发 |

**合规结论**：社区自治与审核（原则 V）在 MVP 阶段部分实现，已记录在规格说明的假设中，后续版本补充。

## 项目结构

### 文档（本功能）

```text
specs/001-qasite-mvp/
├── plan.md              # 本文件
├── research.md          # 技术选型研究报告
├── data-model.md        # 数据模型设计
├── quickstart.md        # 快速验证指南
├── contracts/           # API 接口契约
│   └── api.md
└── tasks.md             # 任务清单（由 /speckit-tasks 生成）
```

### 源代码（仓库根目录）

```text
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 应用入口
│   ├── config.py            # 配置管理
│   ├── database.py          # 数据库连接
│   ├── models/              # SQLAlchemy 模型
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── question.py
│   │   ├── answer.py
│   │   ├── tag.py
│   │   ├── vote.py
│   │   ├── reputation.py
│   │   └── refresh_token.py
│   ├── schemas/             # Pydantic 请求/响应模型
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── question.py
│   │   ├── answer.py
│   │   ├── vote.py
│   │   ├── user.py
│   │   └── tag.py
│   ├── api/                 # API 路由
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── questions.py
│   │   ├── answers.py
│   │   ├── votes.py
│   │   ├── users.py
│   │   └── tags.py
│   ├── services/            # 业务逻辑
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── question.py
│   │   ├── answer.py
│   │   ├── vote.py
│   │   ├── user.py
│   │   ├── tag.py
│   │   └── reputation.py
│   ├── middleware/           # 中间件
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   └── cors.py
│   └── utils/               # 工具函数
│       ├── __init__.py
│       ├── security.py      # JWT、密码哈希
│       └── markdown.py      # Markdown 渲染
├── alembic/                 # 数据库迁移
│   ├── env.py
│   └── versions/
├── tests/                   # 测试
│   ├── __init__.py
│   ├── conftest.py          # pytest fixtures
│   ├── unit/
│   ├── integration/
│   └── contract/
├── alembic.ini
├── pyproject.toml
└── requirements.txt

frontend/
├── src/
│   ├── App.vue
│   ├── main.ts
│   ├── router/              # Vue Router 路由
│   │   └── index.ts
│   ├── stores/              # Pinia 状态管理
│   │   ├── auth.ts
│   │   ├── question.ts
│   │   └── user.ts
│   ├── api/                 # API 调用封装
│   │   ├── client.ts        # Axios 实例
│   │   ├── auth.ts
│   │   ├── question.ts
│   │   ├── answer.ts
│   │   ├── vote.ts
│   │   ├── user.ts
│   │   └── tag.ts
│   ├── components/          # 通用组件
│   │   ├── Header.vue
│   │   ├── Footer.vue
│   │   ├── MarkdownEditor.vue
│   │   ├── MarkdownPreview.vue
│   │   ├── VoteButton.vue
│   │   ├── TagList.vue
│   │   ├── Pagination.vue
│   │   └── UserCard.vue
│   ├── pages/               # 页面组件
│   │   ├── Home.vue
│   │   ├── Login.vue
│   │   ├── Register.vue
│   │   ├── AskQuestion.vue
│   │   ├── QuestionDetail.vue
│   │   ├── UserProfile.vue
│   │   └── TagList.vue
│   ├── types/               # TypeScript 类型定义
│   │   └── index.ts
│   ├── i18n/                # 国际化
│   │   ├── index.ts
│   │   ├── zh-CN.json
│   │   └── en-US.json
│   └── styles/              # 全局样式
│       └── main.css
├── public/
├── index.html
├── vite.config.ts
├── tsconfig.json
├── package.json
└── vitest.config.ts
```

**结构决策**：采用前后端分离的 Web 应用结构。后端 `backend/` 目录包含 FastAPI 应用，前端 `frontend/` 目录包含 Vue 3 SPA。两个项目独立部署，通过 RESTful API 通信。

## 复杂度追踪

> 宪法合规检查无违反项，无需记录。
