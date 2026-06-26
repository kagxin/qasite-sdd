# 任务清单：QASite MVP

**输入**: 设计文档 `specs/001-qasite-mvp/`

**前置条件**: plan.md（必需）, spec.md（必需）, data-model.md, contracts/api.md, research.md, quickstart.md

**组织方式**: 任务按用户场景分组，每个场景可独立实现和测试。

## 格式: `[ID] [P?] [Story?] 描述`

- **[P]**: 可并行执行（不同文件，无依赖）
- **[Story]**: 任务所属用户场景（如 US1, US2, US3）
- 包含精确文件路径

---

## Phase 1: 项目初始化

**目的**: 项目结构创建和基础配置

- [x] T001 创建后端项目结构 `backend/`（app/, tests/, alembic/）
- [x] T002 创建前端项目结构 `frontend/`（src/, public/）
- [x] T003 [P] 配置后端 pyproject.toml 依赖（FastAPI, SQLAlchemy, Pydantic, PyJWT, passlib, python-jose）`backend/pyproject.toml`
- [x] T004 [P] 配置前端 package.json 依赖（Vue 3, TypeScript, Vite, Element Plus, Pinia, Axios, vue-i18n, markdown-it）`frontend/package.json`
- [x] T005 [P] 配置后端代码规范（ruff, black, isort）`backend/pyproject.toml`
- [x] T006 [P] 配置前端代码规范（ESLint, Prettier）`frontend/.eslintrc.cjs`
- [x] T007 [P] 配置 Vite 构建工具 `frontend/vite.config.ts`
- [x] T008 [P] 配置 TypeScript `frontend/tsconfig.json`

---

## Phase 2: 基础设施（阻塞性前置条件）

**目的**: 核心基础设施，所有用户场景的前置依赖

**⚠️ 关键**: 用户场景开发必须等此阶段完成

- [x] T009 创建数据库连接模块 `backend/app/database.py`
- [x] T010 配置 Alembic 数据库迁移 `backend/alembic.ini` 和 `backend/alembic/env.py`
- [x] T011 [P] 创建 User 模型 `backend/app/models/user.py`
- [x] T012 [P] 创建 Question 模型 `backend/app/models/question.py`
- [x] T013 [P] 创建 Answer 模型 `backend/app/models/answer.py`
- [x] T014 [P] 创建 Tag 和 QuestionTag 模型 `backend/app/models/tag.py`
- [x] T015 [P] 创建 Vote 模型 `backend/app/models/vote.py`
- [x] T016 [P] 创建 ReputationLog 模型 `backend/app/models/reputation.py`
- [x] T017 [P] 创建 RefreshToken 模型 `backend/app/models/refresh_token.py`
- [ ] T018 创建初始数据库迁移（包含所有表、索引、zhparser 全文检索触发器）`backend/alembic/versions/001_initial.py`
- [x] T019 实现密码哈希工具函数 `backend/app/utils/security.py`
- [x] T020 实现 JWT 工具函数（生成/验证 Access Token 和 Refresh Token）`backend/app/utils/security.py`
- [x] T021 实现 Markdown 渲染工具函数 `backend/app/utils/markdown.py`
- [x] T022 创建认证中间件（JWT Cookie 解析）`backend/app/middleware/auth.py`
- [x] T023 创建 CORS 中间件 `backend/app/middleware/cors.py`
- [x] T024 创建 FastAPI 应用入口 `backend/app/main.py`
- [x] T025 创建 pytest 测试配置和 fixtures `backend/tests/conftest.py`
- [x] T026 [P] 创建 Vue Router 路由配置 `frontend/src/router/index.ts`
- [x] T027 [P] 创建 Axios HTTP 客户端封装 `frontend/src/api/client.ts`
- [x] T028 [P] 创建 TypeScript 类型定义 `frontend/src/types/index.ts`
- [x] T029 [P] 创建 i18n 配置和中文语言包 `frontend/src/i18n/index.ts` 和 `frontend/src/i18n/zh-CN.json`
- [x] T030 [P] 创建全局样式 `frontend/src/styles/main.css`
- [x] T031 [P] 创建应用入口组件 `frontend/src/App.vue` 和 `frontend/src/main.ts`

**检查点**: 基础设施就绪，用户场景开发可以开始

---

## Phase 3: 用户场景 1 - 注册与登录 (P1) 🎯 MVP

**目标**: 用户可以通过邮箱注册、登录、退出登录

**独立测试**: 注册新账号 → 登录 → 退出登录的完整流程

### 用户场景 1 实现

- [x] T032 [P] [US1] 创建 Auth Pydantic schemas（RegisterRequest, LoginRequest, UserResponse）`backend/app/schemas/auth.py`
- [x] T033 [P] [US1] 创建 Auth Service（register, login, logout, refresh）`backend/app/services/auth.py`
- [x] T034 [US1] 实现注册 API 端点 POST /api/v1/auth/register `backend/app/api/auth.py`
- [x] T035 [US1] 实现登录 API 端点 POST /api/v1/auth/login `backend/app/api/auth.py`
- [x] T036 [US1] 实现退出登录 API 端点 POST /api/v1/auth/logout `backend/app/api/auth.py`
- [x] T037 [US1] 实现 Token 刷新 API 端点 POST /api/v1/auth/refresh `backend/app/api/auth.py`
- [x] T038 [P] [US1] 创建 Pinia 认证状态管理 `frontend/src/stores/auth.ts`
- [x] T039 [P] [US1] 创建 Auth API 调用封装 `frontend/src/api/auth.ts`
- [x] T040 [US1] 创建 Header 组件（登录状态展示、登录/注册/退出按钮）`frontend/src/components/Header.vue`
- [x] T041 [US1] 创建注册页面 `frontend/src/pages/Register.vue`
- [x] T042 [US1] 创建登录页面 `frontend/src/pages/Login.vue`
- [x] T043 [US1] 创建首页占位组件（将在 T065 中替换为完整实现）`frontend/src/pages/Home.vue`

**检查点**: 用户可以注册、登录、退出登录

---

## Phase 4: 用户场景 2 - 提问 (P1) 🎯 MVP

**目标**: 已登录用户可以发布包含标题、Markdown 正文、标签的问题

**独立测试**: 登录 → 点击提问 → 填写表单 → 提交 → 验证问题展示

### 用户场景 2 实现

- [x] T044 [P] [US2] 创建 Tag Service（创建、查找、列表）`backend/app/services/tag.py`
- [x] T045 [P] [US2] 创建 Question Pydantic schemas（CreateRequest, UpdateRequest, QuestionResponse, QuestionListResponse）`backend/app/schemas/question.py`
- [x] T046 [US2] 创建 Question Service（创建、查询详情、查询列表、搜索）`backend/app/services/question.py`
- [x] T047 [US2] 实现创建问题 API 端点 POST /api/v1/questions（FR-016: 校验标题、正文、标签必填）`backend/app/api/questions.py`
- [x] T048 [US2] 实现问题详情 API 端点 GET /api/v1/questions/{id} `backend/app/api/questions.py`
- [x] T049 [US2] 实现问题列表 API 端点 GET /api/v1/questions `backend/app/api/questions.py`
- [x] T050 [P] [US2] 创建 Tag API 端点 GET /api/v1/tags `backend/app/api/tags.py`
- [x] T051 [P] [US2] 创建 Question API 调用封装 `frontend/src/api/question.ts`
- [x] T052 [P] [US2] 创建 Tag API 调用封装 `frontend/src/api/tag.ts`
- [x] T053 [US2] 创建 Markdown 编辑器组件（FR-014: 支持实时预览）`frontend/src/components/MarkdownEditor.vue`
- [x] T054 [US2] 创建 Markdown 预览组件（FR-014: 安全渲染 Markdown 为 HTML）`frontend/src/components/MarkdownPreview.vue`
- [x] T055 [US2] 创建标签列表组件 `frontend/src/components/TagList.vue`
- [x] T056 [US2] 创建提问页面 `frontend/src/pages/AskQuestion.vue`
- [x] T057 [US2] 更新路由配置，添加提问页面路由 `frontend/src/router/index.ts`

**检查点**: 用户可以发布问题，问题在详情页展示

---

## Phase 5: 用户场景 3 - 浏览与搜索问题 (P1) 🎯 MVP

**目标**: 任何用户可以浏览问题列表、搜索问题、按标签筛选

**独立测试**: 访问首页 → 浏览问题列表 → 搜索关键词 → 点击标签筛选

### 用户场景 3 实现

- [x] T058 [US3] 实现搜索功能（PostgreSQL 全文检索 + zhparser）`backend/app/services/question.py`
- [x] T059 [US3] 实现标签筛选功能 `backend/app/services/question.py`
- [x] T060 [US3] 实现排序功能（按时间、按投票数）`backend/app/services/question.py`
- [x] T061 [P] [US3] 创建 Pinia 问题状态管理 `frontend/src/stores/question.ts`
- [x] T062 [US3] 创建可复用问题列表组件（展示标题、标签、投票数、回答数）`frontend/src/components/QuestionList.vue`
- [x] T063 [US3] 创建搜索框组件 `frontend/src/components/SearchBar.vue`
- [x] T064 [US3] 创建分页组件 `frontend/src/components/Pagination.vue`
- [x] T065 [US3] 更新首页，集成问题列表、搜索、标签筛选 `frontend/src/pages/Home.vue`
- [x] T066 [US3] 创建标签列表页面 `frontend/src/pages/TagList.vue`
- [x] T067 [US3] 更新路由配置，添加标签页面路由 `frontend/src/router/index.ts`

**检查点**: 用户可以浏览问题列表、搜索、按标签筛选

---

## Phase 6: 用户场景 4 - 回答问题 (P1) 🎯 MVP

**目标**: 已登录用户可以对问题提交 Markdown 回答

**独立测试**: 登录 → 打开问题详情 → 提交回答 → 验证回答展示

### 用户场景 4 实现

- [x] T068 [P] [US4] 创建 Answer Pydantic schemas（CreateRequest, AnswerResponse）`backend/app/schemas/answer.py`
- [x] T069 [US4] 创建 Answer Service（创建、查询列表；并发策略：各自独立提交，数据库唯一约束保证一致性）`backend/app/services/answer.py`
- [x] T070 [US4] 实现创建回答 API 端点 POST /api/v1/questions/{id}/answers `backend/app/api/answers.py`
- [x] T071 [US4] 实现回答列表 API 端点 GET /api/v1/questions/{id}/answers `backend/app/api/answers.py`
- [x] T072 [US4] 更新问题详情 API，包含回答列表 `backend/app/api/questions.py`
- [x] T073 [P] [US4] 创建 Answer API 调用封装 `frontend/src/api/answer.ts`
- [x] T074 [US4] 创建回答列表组件 `frontend/src/components/AnswerList.vue`
- [x] T075 [US4] 创建问题详情页面（FR-017: 展示问题正文、所有回答、投票状态；FR-015: 未登录用户隐藏编辑器并提示登录）`frontend/src/pages/QuestionDetail.vue`
- [x] T076 [US4] 更新路由配置，添加问题详情页面路由 `frontend/src/router/index.ts`

**检查点**: 用户可以查看问题详情并提交回答

---

## Phase 7: 用户场景 5 - 投票与采纳 (P2)

**目标**: 已登录用户可以投票，问题作者可以采纳回答

**独立测试**: 登录 → 对内容投票 → 采纳回答 → 验证投票数和声誉变化

### 用户场景 5 实现

- [x] T077 [P] [US5] 创建 Vote Pydantic schemas（VoteRequest, VoteResponse）`backend/app/schemas/vote.py`
- [x] T078 [US5] 创建 Reputation Service（计算声誉、记录日志）`backend/app/services/reputation.py`
- [x] T079 [US5] 创建 Vote Service（投票、取消投票、采纳）`backend/app/services/vote.py`
- [x] T080 [US5] 实现投票 API 端点 POST /api/v1/votes `backend/app/api/votes.py`
- [x] T081 [US5] 实现取消投票 API 端点 DELETE /api/v1/votes/{target_type}/{target_id} `backend/app/api/votes.py`
- [x] T082 [US5] 实现采纳 API 端点 POST /api/v1/questions/{id}/accept/{answer_id} `backend/app/api/questions.py`
- [x] T083 [US5] 实现取消采纳 API 端点 DELETE /api/v1/questions/{id}/accept `backend/app/api/questions.py`
- [x] T084 [P] [US5] 创建 Vote API 调用封装 `frontend/src/api/vote.ts`
- [x] T085 [US5] 创建投票按钮组件（赞同/反对）`frontend/src/components/VoteButton.vue`
- [x] T086 [US5] 更新问题详情页，集成投票和采纳功能 `frontend/src/pages/QuestionDetail.vue`
- [x] T087 [US5] 更新问题列表页，显示投票数 `frontend/src/pages/Home.vue`

**检查点**: 用户可以投票，问题作者可以采纳回答，声誉自动更新

---

## Phase 8: 用户场景 6 - 个人主页与声誉 (P2)

**目标**: 用户可以查看个人主页、提问列表、回答列表、声誉记录

**独立测试**: 登录 → 点击用户名 → 查看个人主页 → 验证数据展示

### 用户场景 6 实现

- [x] T088 [P] [US6] 创建 User Pydantic schemas（UserResponse, UserProfileResponse）`backend/app/schemas/user.py`
- [x] T089 [US6] 创建 User Service（查询用户信息、提问列表、回答列表、声誉记录）`backend/app/services/user.py`
- [x] T090 [US6] 实现当前用户信息 API 端点 GET /api/v1/users/me（FR-018）`backend/app/api/users.py`
- [x] T090b [US6] 实现用户公开信息 API 端点 GET /api/v1/users/{id} `backend/app/api/users.py`
- [x] T091 [US6] 实现用户提问列表 API 端点 GET /api/v1/users/{id}/questions `backend/app/api/users.py`
- [x] T092 [US6] 实现用户回答列表 API 端点 GET /api/v1/users/{id}/answers `backend/app/api/users.py`
- [x] T093 [US6] 实现用户声誉记录 API 端点 GET /api/v1/users/{id}/reputation `backend/app/api/users.py`
- [x] T094 [P] [US6] 创建 User API 调用封装 `frontend/src/api/user.ts`
- [x] T095 [P] [US6] 创建 Pinia 用户状态管理 `frontend/src/stores/user.ts`
- [x] T096 [US6] 创建用户卡片组件 `frontend/src/components/UserCard.vue`
- [x] T097 [US6] 创建个人主页页面（声誉、提问列表、回答列表）`frontend/src/pages/UserProfile.vue`
- [x] T098 [US6] 更新路由配置，添加个人主页路由 `frontend/src/router/index.ts`

**检查点**: 用户可以查看个人主页和声誉记录

---

## Phase 9: 收尾与跨场景优化

**目的**: 跨场景改进和质量保障

- [x] T099 [P] 添加全局异常处理器和统一错误响应格式（422 参数校验、401 未认证、403 无权限、500 内部错误）`backend/app/main.py`
- [x] T100 [P] 添加前端全局错误处理和加载状态 `frontend/src/App.vue`
- [x] T101 [P] 添加前端路由守卫（未登录访问需登录页面时跳转登录）`frontend/src/router/index.ts`
- [x] T102 [P] 优化 Markdown 渲染安全性（XSS 防护）`backend/app/utils/markdown.py`
- [x] T103 [P] 添加数据库 seed 数据（测试用标签）`backend/scripts/seed.py`
- [x] T104 [P] 创建 Footer 组件 `frontend/src/components/Footer.vue`
- [ ] T105 更新快速验证指南，验证所有场景 `specs/001-qasite-mvp/quickstart.md`
- [ ] T106 [P] UX 走查：验证 SC-006（新用户无需帮助文档即可完成提问和回答）`specs/001-qasite-mvp/quickstart.md`
- [ ] T107 [P] 搜索质量验证：验证 SC-007（90% 搜索返回相关结果）`specs/001-qasite-mvp/quickstart.md`
- [ ] T108 [P] 恶意行为自动检测与处罚机制设计（宪法原则 V，后续版本实现）`specs/001-qasite-mvp/plan.md`

---

## 依赖关系与执行顺序

### Phase 依赖

- **Phase 1（项目初始化）**: 无依赖，立即开始
- **Phase 2（基础设施）**: 依赖 Phase 1 完成，阻塞所有用户场景
- **Phase 3-6（P1 用户场景）**: 依赖 Phase 2 完成，可并行开发
- **Phase 7-8（P2 用户场景）**: 依赖 Phase 2 完成，可与 P1 并行开发
- **Phase 9（收尾）**: 依赖所有用户场景完成

### 用户场景依赖

- **US1（注册与登录）**: 可在 Phase 2 后立即开始，无其他场景依赖
- **US2（提问）**: 依赖 US1（需要登录状态），但可独立测试
- **US3（浏览与搜索）**: 可在 Phase 2 后立即开始，无需登录
- **US4（回答问题）**: 依赖 US1（需要登录）和 US2（需要问题存在）
- **US5（投票与采纳）**: 依赖 US2（需要问题）和 US4（需要回答）
- **US6（个人主页）**: 依赖 US1（需要用户数据）

### 场景内执行顺序

- 测试（如有）→ 模型 → 服务 → API 端点 → 前端 API 封装 → 前端组件 → 前端页面
- 后端先行，前端跟进
- 同一文件的任务不能并行

---

## 并行执行示例

```bash
# Phase 1 并行任务
Task: T003, T004, T005, T006, T007, T008

# Phase 2 并行任务（模型创建）
Task: T011, T012, T013, T014, T015, T016, T017

# Phase 2 并行任务（前端基础）
Task: T026, T027, T028, T029, T030, T031

# Phase 3 并行任务（Schemas 和 Service）
Task: T032, T033, T038, T039

# Phase 4 并行任务
Task: T044, T045, T051, T052
```

---

## 实施策略

### MVP 优先（仅用户场景 1 + 2 + 3 + 4）

1. 完成 Phase 1：项目初始化
2. 完成 Phase 2：基础设施
3. 完成 Phase 3：用户场景 1（注册与登录）
4. 完成 Phase 4：用户场景 2（提问）
5. 完成 Phase 5：用户场景 3（浏览与搜索）
6. 完成 Phase 6：用户场景 4（回答问题）
7. **停止并验证**: 独立测试所有 P1 场景
8. 部署/演示

### 增量交付

1. 完成 Phase 1 + 2 → 基础设施就绪
2. 添加 US1 → 测试 → 部署（用户管理）
3. 添加 US2 → 测试 → 部署（提问功能）
4. 添加 US3 → 测试 → 部署（浏览搜索）
5. 添加 US4 → 测试 → 部署（MVP 完成！）
6. 添加 US5 → 测试 → 部署（投票采纳）
7. 添加 US6 → 测试 → 部署（个人主页）

---

## 备注

- [P] 任务 = 不同文件，无依赖，可并行
- [Story] 标签映射任务到具体用户场景
- 每个用户场景应可独立完成和测试
- 每完成一个任务或逻辑组后提交代码
- 在任何检查点可独立验证场景
- 避免：模糊任务、同文件冲突、破坏独立性的跨场景依赖
