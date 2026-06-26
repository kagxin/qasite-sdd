# 技术选型研究报告：QASite MVP

**功能分支**: `001-qasite-mvp`

**创建日期**: 2026-06-25

**状态**: 草稿

**输入**: 功能规格说明 `specs/001-qasite-mvp/spec.md`

## 背景与约束

本项目是一个类 StackOverflow 的问答网站 MVP，核心约束如下：

- 前后端分离架构（SPA + RESTful API）
- 关系型数据库存储结构化数据，搜索引擎支持全文检索
- 必须支持水平扩展
- 中文优先，需具备国际化（i18n）能力
- 响应式设计，适配桌面与移动端
- 目标 100 并发用户
- 页面加载时间 < 2 秒

---

## 1. 后端语言/框架

### 决策：Python + FastAPI

### 理由

1. **开发效率高**：FastAPI 基于 Python 类型提示自动生成 OpenAPI 文档和请求校验，极大减少样板代码。对于 MVP 阶段，快速迭代是核心诉求。

2. **异步性能优秀**：FastAPI 基于 ASGI（Starlette + Uvicorn），原生支持异步 I/O，单机即可轻松应对 100 并发用户的 API 请求。

3. **中文分词生态**：全文检索是本项目的核心需求之一。Python 拥有成熟的中文 NLP 工具链（jieba、pkuseg 等），与 Elasticsearch 的集成库文档完善、社区活跃。

4. **自动文档降低联调成本**：FastAPI 自动生成 Swagger UI 和 ReDoc，前后端分离架构下可大幅减少接口联调时间。

5. **学习曲线平缓**：团队成员无需深入了解装饰器、依赖注入等复杂模式即可上手。

### 备选方案

| 方案 | 优势 | 劣势 | 未选择原因 |
|------|------|------|-----------|
| **Node.js/TypeScript + NestJS** | 全栈 TypeScript 一致；企业级模块化架构 | 学习曲线陡峭；中文 NLP 生态弱于 Python | MVP 阶段不需要企业级架构复杂度 |
| **Node.js/TypeScript + Express** | 极简灵活 | 缺少结构化约束 | 不适合需要清晰分层的项目 |
| **Go + Gin** | 极高性能 | 开发效率低；中文 NLP 库较少 | MVP 阶段性能需求不高，开发速度更重要 |

### 关键技术选型细节

- **Web 框架**: FastAPI 0.115+
- **ASGI 服务器**: Uvicorn（开发）+ Gunicorn + Uvicorn workers（生产）
- **ORM**: SQLAlchemy 2.0（异步模式）+ Alembic（数据库迁移）
- **数据校验**: Pydantic v2（FastAPI 原生集成）
- **Python 版本**: 3.12+

---

## 2. 前端框架

### 决策：Vue 3（Composition API）+ TypeScript

### 理由

1. **中文社区优势**：Vue 在中国开发者社区的采用率和活跃度显著高于 React。中文文档、教程、组件库极为丰富。

2. **学习曲线平缓**：Vue 的模板语法对前端经验有限的团队更友好，Composition API 又提供了与 React Hooks 类似的逻辑复用能力。

3. **i18n 支持成熟**：vue-i18n 是 Vue 3 的官方推荐国际化方案，API 设计简洁。

4. **响应式设计工具丰富**：Vant（移动端）和 Element Plus（桌面端）均有成熟的 Vue 3 版本。

5. **构建工具链完善**：Vite 是 Vue 团队主导的构建工具，开发环境热更新极快，生产构建体积小。

### 备选方案

| 方案 | 优势 | 劣势 | 未选择原因 |
|------|------|------|-----------|
| **React 19 + TypeScript** | 最大的生态系统 | 中文社区资源略逊于 Vue；JSX 对新手不够直观 | 团队中文环境下 Vue 生态更成熟 |
| **Svelte** | 编译时框架，极小运行时 | 生态尚不成熟；中文社区小 | 风险过高，不适合 MVP |
| **Angular** | 企业级全功能框架 | 过于重量级；学习曲线最陡 | MVP 阶段不需要 |

### 关键技术选型细节

- **框架**: Vue 3.5+（Composition API + `<script setup>`）
- **类型系统**: TypeScript 5.x
- **构建工具**: Vite 6.x
- **路由**: Vue Router 4
- **状态管理**: Pinia
- **HTTP 客户端**: Axios
- **UI 库**: Element Plus（桌面端）+ Vant 4（移动端）
- **CSS 方案**: UnoCSS 或 Tailwind CSS
- **i18n**: vue-i18n 10+

---

## 3. 数据库

### 决策：PostgreSQL 17

### 理由

1. **全文检索能力**：PostgreSQL 内置 `tsvector`/`tsquery` 全文检索引擎，配合 `zhparser` 扩展可直接支持中文分词。

2. **数据完整性**：PostgreSQL 严格遵循 SQL 标准，对 CHECK 约束、外键、事务隔离级别的支持优于 MySQL。

3. **JSON 支持**：`jsonb` 类型支持高效的 JSON 存储和查询，适合存储半结构化数据。

4. **扩展性**：支持表分区、逻辑复制，为后续水平扩展提供基础。

5. **并发性能**：MVCC 实现在高并发读写场景下表现优异。

6. **许可证友好**：PostgreSQL License（类似 MIT），无商业许可风险。

### 备选方案

| 方案 | 优势 | 劣势 | 未选择原因 |
|------|------|------|-----------|
| **MySQL 8.x** | 简单易用；读性能优秀 | 全文检索能力较弱 | 全文检索是核心需求 |
| **SQLite** | 零配置 | 不支持并发写入 | 不适合 Web 应用 |
| **MongoDB** | 灵活 schema | 不适合关系型数据 | 问答数据天然具有强关系型特征 |

### 关键技术选型细节

- **数据库版本**: PostgreSQL 17
- **中文分词扩展**: zhparser
- **ORM**: SQLAlchemy 2.0 + Alembic
- **连接池**: asyncpg（异步）
- **索引策略**: GIN 索引（全文检索）、B-tree 索引（常规查询）

---

## 4. 搜索引擎

### 决策：MVP 阶段使用 PostgreSQL 全文检索，后续引入 Elasticsearch

### 理由

**MVP 阶段**：PostgreSQL 全文检索 + zhparser

1. **架构简洁**：不需要额外部署 Elasticsearch 集群，减少运维复杂度。
2. **数据一致性**：搜索与存储在同一数据库中，无需处理数据同步问题。
3. **功能足够**：`tsvector`/`tsquery` 配合 `zhparser` 可实现中文分词、相关性排序。
4. **开发速度快**：使用标准 SQL 即可完成搜索功能。

**后续阶段**：当数据量增长到十万级以上或需要模糊搜索、搜索建议等高级功能时引入 Elasticsearch。

---

## 5. 认证方案

### 决策：JWT（HttpOnly Cookie 存储）+ Refresh Token 机制

### 理由

1. **水平扩展友好**：JWT 是无状态令牌，服务端无需存储会话信息。
2. **安全性可控**：存储在 HttpOnly + Secure + SameSite=Strict 的 Cookie 中，可有效防止 XSS 攻击。
3. **前后端分离契合**：SPA 架构下，JWT 天然适合跨域 API 调用。
4. **Refresh Token 机制**：Access Token 短有效期（15 分钟）+ Refresh Token 长有效期（7 天），兼顾安全性和用户体验。

### 关键技术选型细节

- **JWT 库**: PyJWT
- **密码哈希**: bcrypt（passlib 封装）
- **Access Token 有效期**: 15 分钟
- **Refresh Token 有效期**: 7 天，存储于数据库
- **Cookie 属性**: HttpOnly, Secure, SameSite=Strict
- **CSRF 防护**: Double Submit Cookie 模式

---

## 6. Markdown 渲染库

### 决策：前端 markdown-it + 后端 markdown-it-py

### 理由

1. **前后端一致性**：同一解析规范的两种实现，确保渲染结果一致。
2. **插件生态丰富**：代码高亮、数学公式、任务列表等。
3. **CommonMark 兼容**：严格遵循规范，行为可预测。
4. **安全性**：配合 DOMPurify（前端）/ bleach（后端）进行 HTML 净化。

---

## 7. 测试框架

### 决策：后端 pytest + 前端 Vitest

### 理由

**后端 pytest**：Python 事实标准，简洁语法，强大的 fixture 机制，插件丰富。

**前端 Vitest**：Vite 原生集成，Jest 兼容 API，速度快，Vue 支持好。

### 关键技术选型细节

- **后端**: pytest + pytest-asyncio + pytest-cov + httpx
- **前端**: Vitest + @vue/test-utils
- **测试数据**: factory_boy（后端）
- **覆盖率目标**: 核心业务逻辑 > 80%

---

## 总结：技术栈全景

| 层次 | 技术选型 | 版本 |
|------|---------|------|
| 后端语言 | Python | 3.12+ |
| 后端框架 | FastAPI | 0.115+ |
| ORM | SQLAlchemy（异步模式） | 2.0+ |
| 数据库迁移 | Alembic | 最新稳定版 |
| 数据库 | PostgreSQL | 17 |
| 中文分词 | zhparser | 最新稳定版 |
| 搜索引擎 | PostgreSQL 全文检索（MVP） | -- |
| 前端框架 | Vue 3（Composition API） | 3.5+ |
| 类型系统 | TypeScript | 5.x |
| 构建工具 | Vite | 6.x |
| 状态管理 | Pinia | 2.x |
| UI 库 | Element Plus + Vant 4 | 最新稳定版 |
| CSS 方案 | UnoCSS 或 Tailwind CSS | 最新稳定版 |
| 国际化 | vue-i18n | 10+ |
| HTTP 客户端 | Axios | 1.x |
| Markdown 渲染 | markdown-it + markdown-it-py | 14.x |
| 认证 | JWT（HttpOnly Cookie）+ Refresh Token | -- |
| 后端测试 | pytest + pytest-asyncio | 最新稳定版 |
| 前端测试 | Vitest + @vue/test-utils | 最新稳定版 |
