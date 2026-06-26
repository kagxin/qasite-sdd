# API 接口契约：QASite MVP

**功能分支**: `001-qasite-mvp`

**创建日期**: 2026-06-25

**基础路径**: `/api/v1`

**认证方式**: JWT（HttpOnly Cookie）

## 通用约定

### 请求格式

- Content-Type: `application/json`
- 请求体使用 JSON 格式
- 路径参数使用 UUID 格式

### 响应格式

**成功响应**：

```json
{
  "data": { ... }
}
```

**列表响应**：

```json
{
  "data": [ ... ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 100
  }
}
```

**错误响应**：

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "标题不能为空"
  }
}
```

### HTTP 状态码

| 状态码 | 含义 |
|--------|------|
| 200 | 成功 |
| 201 | 创建成功 |
| 400 | 请求参数错误 |
| 401 | 未认证 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 409 | 冲突（如邮箱已注册） |
| 422 | 校验失败 |
| 500 | 服务器内部错误 |

---

## 认证接口

### POST /auth/register

用户注册。

**请求体**：

```json
{
  "email": "user@example.com",
  "username": "testuser",
  "password": "SecurePass123!"
}
```

**校验规则**：
- email：有效邮箱格式
- username：2-50 字符，仅允许字母、数字、下划线、中文
- password：至少 8 位，包含大小写字母和数字

**成功响应** - 201：

```json
{
  "data": {
    "id": "uuid",
    "email": "user@example.com",
    "username": "testuser",
    "reputation": 0,
    "created_at": "2026-06-25T10:00:00Z"
  }
}
```

**错误响应**：
- 409：邮箱或用户名已存在

---

### POST /auth/login

用户登录。

**请求体**：

```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**成功响应** - 200：

```json
{
  "data": {
    "user": {
      "id": "uuid",
      "email": "user@example.com",
      "username": "testuser",
      "reputation": 100
    }
  }
}
```

**Cookie 设置**：
- `access_token`：JWT，HttpOnly, Secure, SameSite=Strict, Max-Age=900
- `refresh_token`：Refresh Token，HttpOnly, Secure, SameSite=Strict, Max-Age=604800

**错误响应**：
- 401：邮箱或密码错误

---

### POST /auth/logout

用户退出登录。

**认证**: 需要登录

**成功响应** - 200：

```json
{
  "data": {
    "message": "已退出登录"
  }
}
```

**行为**：
- 清除 access_token 和 refresh_token Cookie
- 吊销数据库中的 Refresh Token

---

### POST /auth/refresh

刷新 Access Token。

**认证**: 需要有效的 refresh_token Cookie

**成功响应** - 200：

```json
{
  "data": {
    "message": "Token 已刷新"
  }
}
```

**Cookie 设置**：更新 access_token

---

## 问题接口

### GET /questions

获取问题列表。

**查询参数**：

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| page | int | 1 | 页码 |
| page_size | int | 20 | 每页数量（最大 100） |
| sort | string | "newest" | 排序方式：newest, votes, active |
| tag | string | — | 标签筛选 |
| search | string | — | 关键词搜索 |

**成功响应** - 200：

```json
{
  "data": [
    {
      "id": "uuid",
      "title": "如何使用 FastAPI？",
      "tags": ["python", "fastapi"],
      "vote_count": 5,
      "answer_count": 3,
      "has_accepted_answer": true,
      "author": {
        "id": "uuid",
        "username": "testuser",
        "reputation": 100
      },
      "created_at": "2026-06-25T10:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 50
  }
}
```

---

### POST /questions

发布问题。

**认证**: 需要登录

**请求体**：

```json
{
  "title": "如何使用 FastAPI 实现异步接口？",
  "body": "我想了解如何在 FastAPI 中使用 async/await...",
  "tags": ["python", "fastapi", "async"]
}
```

**校验规则**：
- title：1-200 字符
- body：至少 1 字符
- tags：1-5 个标签，每个标签 1-50 字符

**成功响应** - 201：

```json
{
  "data": {
    "id": "uuid",
    "title": "如何使用 FastAPI 实现异步接口？",
    "body": "...",
    "body_html": "<p>...</p>",
    "tags": ["python", "fastapi", "async"],
    "vote_count": 0,
    "answer_count": 0,
    "author": {
      "id": "uuid",
      "username": "testuser",
      "reputation": 100
    },
    "created_at": "2026-06-25T10:00:00Z"
  }
}
```

---

### GET /questions/{id}

获取问题详情。

**路径参数**：
- id：问题 UUID

**成功响应** - 200：

```json
{
  "data": {
    "id": "uuid",
    "title": "如何使用 FastAPI 实现异步接口？",
    "body": "原始 Markdown",
    "body_html": "<p>渲染后的 HTML</p>",
    "tags": ["python", "fastapi", "async"],
    "vote_count": 5,
    "answer_count": 3,
    "accepted_answer_id": "uuid",
    "author": {
      "id": "uuid",
      "username": "testuser",
      "reputation": 100
    },
    "created_at": "2026-06-25T10:00:00Z",
    "updated_at": "2026-06-25T12:00:00Z"
  }
}
```

**错误响应**：
- 404：问题不存在或已删除

---

## 回答接口

### GET /questions/{question_id}/answers

获取问题的所有回答。

**查询参数**：

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| sort | string | "votes" | 排序方式：votes, newest |

**成功响应** - 200：

```json
{
  "data": [
    {
      "id": "uuid",
      "body": "原始 Markdown",
      "body_html": "<p>渲染后的 HTML</p>",
      "vote_count": 3,
      "is_accepted": true,
      "author": {
        "id": "uuid",
        "username": "helper",
        "reputation": 500
      },
      "created_at": "2026-06-25T11:00:00Z"
    }
  ]
}
```

---

### POST /questions/{question_id}/answers

提交回答。

**认证**: 需要登录

**路径参数**：
- question_id：问题 UUID

**请求体**：

```json
{
  "body": "你可以使用 async def 来定义异步函数..."
}
```

**校验规则**：
- body：至少 1 字符

**成功响应** - 201：

```json
{
  "data": {
    "id": "uuid",
    "body": "你可以使用 async def 来定义异步函数...",
    "body_html": "<p>...</p>",
    "vote_count": 0,
    "is_accepted": false,
    "author": {
      "id": "uuid",
      "username": "helper",
      "reputation": 500
    },
    "created_at": "2026-06-25T11:00:00Z"
  }
}
```

**错误响应**：
- 404：问题不存在
- 400：问题已删除

---

## 投票接口

### POST /votes

投票（赞同/反对）。

**认证**: 需要登录

**请求体**：

```json
{
  "target_type": "question",
  "target_id": "uuid",
  "direction": 1
}
```

**校验规则**：
- target_type：`question` 或 `answer`
- direction：`1`（赞同）或 `-1`（反对）
- 不能对自己的内容投票

**成功响应** - 201：

```json
{
  "data": {
    "vote_count": 6,
    "reputation_change": 10
  }
}
```

**错误响应**：
- 400：不能对自己的内容投票
- 409：已投过票（需先取消再重新投票）
- 404：目标内容不存在

---

### DELETE /votes/{target_type}/{target_id}

取消投票。

**认证**: 需要登录

**成功响应** - 200：

```json
{
  "data": {
    "vote_count": 5,
    "reputation_change": -10
  }
}
```

**错误响应**：
- 404：未投过票

---

## 采纳接口

### POST /questions/{question_id}/accept/{answer_id}

采纳回答。

**认证**: 需要登录，且必须是问题作者

**路径参数**：
- question_id：问题 UUID
- answer_id：回答 UUID

**成功响应** - 200：

```json
{
  "data": {
    "accepted_answer_id": "uuid",
    "message": "回答已采纳"
  }
}
```

**错误响应**：
- 403：不是问题作者
- 404：问题或回答不存在
- 400：回答不属于该问题

---

### DELETE /questions/{question_id}/accept

取消采纳。

**认证**: 需要登录，且必须是问题作者

**成功响应** - 200：

```json
{
  "data": {
    "accepted_answer_id": null,
    "message": "已取消采纳"
  }
}
```

---

## 用户接口

### GET /users/me

获取当前登录用户信息。

**认证**: 需要登录

**成功响应** - 200：

```json
{
  "data": {
    "id": "uuid",
    "email": "user@example.com",
    "username": "testuser",
    "reputation": 100,
    "question_count": 5,
    "answer_count": 10,
    "created_at": "2026-06-25T10:00:00Z"
  }
}
```

---

### GET /users/{id}

获取用户公开信息。

**成功响应** - 200：

```json
{
  "data": {
    "id": "uuid",
    "username": "testuser",
    "reputation": 100,
    "question_count": 5,
    "answer_count": 10,
    "created_at": "2026-06-25T10:00:00Z"
  }
}
```

---

### GET /users/{id}/questions

获取用户的提问列表。

**查询参数**：

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| page | int | 1 | 页码 |
| page_size | int | 20 | 每页数量 |

**成功响应** - 200：与 GET /questions 格式相同

---

### GET /users/{id}/answers

获取用户的回答列表。

**查询参数**：

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| page | int | 1 | 页码 |
| page_size | int | 20 | 每页数量 |

**成功响应** - 200：

```json
{
  "data": [
    {
      "id": "uuid",
      "body_html": "<p>...</p>",
      "vote_count": 3,
      "is_accepted": true,
      "question": {
        "id": "uuid",
        "title": "如何使用 FastAPI？"
      },
      "created_at": "2026-06-25T11:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 10
  }
}
```

---

### GET /users/{id}/reputation

获取用户声誉变化记录。

**查询参数**：

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| page | int | 1 | 页码 |
| page_size | int | 20 | 每页数量 |

**成功响应** - 200：

```json
{
  "data": [
    {
      "id": "uuid",
      "change": 10,
      "reason": "upvote_question",
      "source_type": "question",
      "source_id": "uuid",
      "created_at": "2026-06-25T10:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 50
  }
}
```

---

## 标签接口

### GET /tags

获取标签列表。

**查询参数**：

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| sort | string | "popular" | 排序方式：popular, name |
| search | string | — | 标签名称搜索 |

**成功响应** - 200：

```json
{
  "data": [
    {
      "id": "uuid",
      "name": "python",
      "description": "Python 编程语言相关问题",
      "question_count": 100
    }
  ]
}
```
