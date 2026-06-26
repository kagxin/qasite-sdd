# 数据模型：QASite MVP

**功能分支**: `001-qasite-mvp`

**创建日期**: 2026-06-25

**输入**: 功能规格说明 `specs/001-qasite-mvp/spec.md`

## 实体关系概览

```text
User ──1:N──> Question ──1:N──> Answer
  │               │                 │
  │               ├──M:N──> Tag     │
  │               │                 │
  ├──1:N──> Vote ─┘─────────────────┘
  │
  └──1:N──> ReputationLog
```

## 实体定义

### User（用户）

平台注册用户，拥有身份信息和声誉值。

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 用户唯一标识 |
| email | VARCHAR(255) | UNIQUE, NOT NULL | 登录邮箱，全局唯一 |
| username | VARCHAR(50) | UNIQUE, NOT NULL | 用户名，全局唯一 |
| password_hash | VARCHAR(255) | NOT NULL | bcrypt 哈希后的密码 |
| reputation | INTEGER | NOT NULL, DEFAULT 0 | 声誉值，根据投票动态变化 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 注册时间 |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 最后更新时间 |

**约束**：
- email 必须符合邮箱格式（应用层校验）
- username 长度 2-50 字符，仅允许字母、数字、下划线、中文
- reputation 不能低于 0（最低声誉保护，新用户初始值为 0）

---

### Question（问题）

用户发布的问题，包含标题、正文和标签。

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 问题唯一标识 |
| title | VARCHAR(200) | NOT NULL | 问题标题 |
| body | TEXT | NOT NULL | 问题正文（Markdown 格式） |
| body_html | TEXT | NOT NULL | 渲染后的 HTML（预计算） |
| search_vector | TSVECTOR | — | PostgreSQL 全文检索向量 |
| author_id | UUID | FK → User.id, NOT NULL | 提问者 |
| vote_count | INTEGER | NOT NULL, DEFAULT 0 | 投票净数（赞同 - 反对） |
| answer_count | INTEGER | NOT NULL, DEFAULT 0 | 回答数 |
| accepted_answer_id | UUID | FK → Answer.id, NULL | 被采纳的回答（NULL 表示未采纳） |
| is_deleted | BOOLEAN | NOT NULL, DEFAULT FALSE | 软删除标记 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 发布时间 |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 最后更新时间 |

**约束**：
- title 长度 1-200 字符
- body 长度至少 1 字符
- 每个问题最多有一个 accepted_answer_id
- accepted_answer_id 必须属于该问题的回答

**索引**：
- `idx_question_search`：GIN 索引（search_vector），用于全文检索
- `idx_question_created`：B-tree 索引（created_at DESC），用于时间排序
- `idx_question_vote_count`：B-tree 索引（vote_count DESC），用于投票排序
- `idx_question_author`：B-tree 索引（author_id），用于用户问题列表

---

### Answer（回答）

用户对问题的回答。

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 回答唯一标识 |
| body | TEXT | NOT NULL | 回答正文（Markdown 格式） |
| body_html | TEXT | NOT NULL | 渲染后的 HTML（预计算） |
| question_id | FK → Question.id | NOT NULL | 所属问题 |
| author_id | FK → User.id | NOT NULL | 回答者 |
| vote_count | INTEGER | NOT NULL, DEFAULT 0 | 投票净数 |
| is_accepted | BOOLEAN | NOT NULL, DEFAULT FALSE | 是否被采纳 |
| is_deleted | BOOLEAN | NOT NULL, DEFAULT FALSE | 软删除标记 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 发布时间 |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 最后更新时间 |

**约束**：
- body 长度至少 1 字符
- 每个问题最多有一个 is_accepted = TRUE 的回答（部分唯一索引）

**索引**：
- `idx_answer_question`：B-tree 索引（question_id, created_at），用于问题详情页回答列表
- `idx_answer_author`：B-tree 索引（author_id），用于用户回答列表

---

### Tag（标签）

问题的分类标记。

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 标签唯一标识 |
| name | VARCHAR(50) | UNIQUE, NOT NULL | 标签名称 |
| description | VARCHAR(500) | NULL | 标签描述 |
| question_count | INTEGER | NOT NULL, DEFAULT 0 | 使用该标签的问题数（冗余计数） |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |

**约束**：
- name 长度 1-50 字符，仅允许小写字母、数字、连字符、中文

**索引**：
- `idx_tag_name`：唯一索引（name），用于标签查找
- `idx_tag_question_count`：B-tree 索引（question_count DESC），用于热门标签排序

---

### QuestionTag（问题-标签关联）

多对多关联表。

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| question_id | UUID | FK → Question.id, PK | 问题 ID |
| tag_id | UUID | FK → Tag.id, PK | 标签 ID |

**约束**：
- 联合主键（question_id, tag_id）
- 级联删除：问题删除时自动删除关联记录

---

### Vote（投票）

用户对问题或回答的投票记录。

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 投票唯一标识 |
| user_id | UUID | FK → User.id, NOT NULL | 投票者 |
| target_type | VARCHAR(10) | NOT NULL, CHECK IN ('question', 'answer') | 目标类型 |
| target_id | UUID | NOT NULL | 目标 ID（Question.id 或 Answer.id） |
| direction | SMALLINT | NOT NULL, CHECK IN (1, -1) | 投票方向（1=赞同，-1=反对） |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 投票时间 |

**约束**：
- 每个用户对每个目标只能有一条投票记录（UNIQUE(user_id, target_type, target_id)）
- 用户不能对自己的内容投票（应用层校验）

**索引**：
- `idx_vote_target`：B-tree 索引（target_type, target_id），用于查询内容的投票
- `idx_vote_user`：B-tree 索引（user_id），用于查询用户的投票历史
- `idx_vote_unique`：唯一索引（user_id, target_type, target_id）

---

### ReputationLog（声誉记录）

用户声誉变化的日志。

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 记录唯一标识 |
| user_id | UUID | FK → User.id, NOT NULL | 用户 ID |
| change | INTEGER | NOT NULL | 变化值（正数加分，负数扣分） |
| reason | VARCHAR(50) | NOT NULL | 变化原因 |
| source_type | VARCHAR(10) | NULL | 来源类型（question/answer） |
| source_id | UUID | NULL | 来源 ID |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 变化时间 |

**变化原因枚举**：
- `upvote_question`：问题被赞同，+10
- `downvote_question`：问题被反对，-2
- `upvote_answer`：回答被赞同，+10
- `downvote_answer`：回答被反对，-2
- `accept_answer`：回答被采纳，+15
- `answer_accepted`：提问者采纳回答，+2

**索引**：
- `idx_reputation_user`：B-tree 索引（user_id, created_at DESC），用于用户声誉历史

---

### RefreshToken（刷新令牌）

JWT Refresh Token 存储，用于令牌刷新和吊销。

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 令牌唯一标识 |
| user_id | UUID | FK → User.id, NOT NULL | 用户 ID |
| token_hash | VARCHAR(255) | UNIQUE, NOT NULL | 令牌哈希值 |
| expires_at | TIMESTAMP | NOT NULL | 过期时间 |
| is_revoked | BOOLEAN | NOT NULL, DEFAULT FALSE | 是否已吊销 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |

**索引**：
- `idx_refresh_token_hash`：唯一索引（token_hash），用于令牌查找
- `idx_refresh_token_user`：B-tree 索引（user_id），用于用户令牌管理

---

## 声誉规则

| 事件 | 声誉变化 | 触发条件 |
|------|---------|---------|
| 问题被赞同 | +10 | 其他用户点击赞同 |
| 问题被反对 | -2 | 其他用户点击反对 |
| 回答被赞同 | +10 | 其他用户点击赞同 |
| 回答被反对 | -2 | 其他用户点击反对 |
| 回答被采纳 | +15 | 问题作者采纳回答 |
| 提问者采纳回答 | +2 | 问题作者采纳回答 |

## 全文检索策略

使用 PostgreSQL 的 `tsvector` + `zhparser` 实现中文全文检索：

1. **存储**：Question 表增加 `search_vector` 列（TSVECTOR 类型）
2. **索引**：在 `search_vector` 上创建 GIN 索引
3. **更新**：通过数据库触发器，在 title 或 body 变更时自动更新 search_vector
4. **查询**：使用 `ts_rank` 计算相关性分数，按分数排序
5. **中文分词**：zhparser 扩展提供中文分词能力

**触发器定义**：

```sql
CREATE OR REPLACE FUNCTION update_question_search_vector()
RETURNS TRIGGER AS $$
BEGIN
  NEW.search_vector := to_tsvector('zhparser', NEW.title || ' ' || NEW.body);
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_question_search_vector
BEFORE INSERT OR UPDATE OF title, body ON questions
FOR EACH ROW EXECUTE FUNCTION update_question_search_vector();
```
