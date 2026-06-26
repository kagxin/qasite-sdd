# QASite - 问答社区

[![CI](https://github.com/kagxin/qasite-sdd/actions/workflows/ci.yml/badge.svg)](https://github.com/kagxin/qasite-sdd/actions)
[![Python](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/)
[![Vue.js](https://img.shields.io/badge/vue.js-3.x-brightgreen.svg)](https://vuejs.org/)
[![FastAPI](https://img.shields.io/badge/fastapi-0.115+-009688.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/postgresql-17-336791.svg)](https://www.postgresql.org/)
[![License](https://img.shields.io/badge/license-MIT-000000.svg)](https://github.com/kagxin/qasite-sdd/blob/main/LICENSE)

一个类似 StackOverflow 的问答网站，支持用户提问、回答、投票、标签分类和全文搜索。

> 使用 [Spec-Kit](https://github.com/anthropics/spec-kit) 和 SDD (Specification-Driven Development) 方法开发

## ✨ 功能特性

### 核心功能
- **用户系统** - 邮箱注册、登录、退出，JWT 认证
- **提问与回答** - Markdown 编辑器，实时预览，标签分类
- **投票系统** - 赞同/反对投票，影响内容排序和用户声誉
- **采纳机制** - 问题作者可采纳最佳回答
- **全文搜索** - PostgreSQL 中文分词搜索
- **标签系统** - 问题分类，按标签筛选
- **个人主页** - 声誉值、提问列表、回答列表

### 声誉规则
| 事件 | 声誉变化 |
|------|---------|
| 问题被赞同 | +10 |
| 问题被反对 | -2 |
| 回答被赞同 | +10 |
| 回答被反对 | -2 |
| 回答被采纳 | +15 |

## 🛠 技术栈

| 层次 | 技术 |
|------|------|
| 后端 | Python 3.12 + FastAPI + SQLAlchemy 2.0 |
| 前端 | Vue 3 + TypeScript + Vite + Element Plus |
| 数据库 | PostgreSQL 17 + zhparser 中文分词 |
| 认证 | JWT (HttpOnly Cookie) |
| 测试 | pytest (34 个集成测试) |

## 📋 开发方法

本项目使用 **[Spec-Kit](https://github.com/anthropics/spec-kit)** 和 **SDD (Specification-Driven Development)** 方法开发。

### 什么是 SDD？

SDD 是一种以规格说明为驱动的开发方法，核心流程：

```
规格说明 (spec.md) → 实施计划 (plan.md) → 任务清单 (tasks.md) → 实施 → 验证
```

### 本项目的 SDD 文档

```
specs/001-qasite-mvp/
├── spec.md          # 功能规格说明（用户场景、验收标准）
├── plan.md          # 实施计划（技术选型、项目结构）
├── research.md      # 技术选型研究报告
├── data-model.md    # 数据模型设计
├── quickstart.md    # 快速验证指南
├── tasks.md         # 任务清单（109 项）
└── contracts/
    └── api.md       # API 接口契约
```

### 宪法 (Constitution)

项目遵循 `.specify/memory/constitution.md` 中定义的开发原则：

- 用户体验优先
- 内容质量驱动
- 声誉与激励体系
- 搜索与可发现性
- 社区自治与审核
- 安全与数据保护
- **API 集成测试必须覆盖所有接口**

## 🚀 快速开始

### 前置条件
- Docker Desktop
- Python 3.12+
- Node.js 20+

### 安装

```bash
# 克隆项目
git clone <repo-url>
cd qasite-sdd

# 安装依赖
make install

# 启动数据库
make dev

# 运行数据库迁移
make migrate

# 导入初始数据
make seed
```

### 启动

```bash
# 终端 1 - 启动后端
make dev-backend

# 终端 2 - 启动前端
make dev-frontend
```

访问 http://localhost:5173

### 常用命令

```bash
make help              # 查看所有命令
make test              # 运行所有测试
make test-integration  # 运行 API 集成测试
make lint              # 代码检查
make format            # 格式化代码
```

## 📁 项目结构

```
qasite-sdd/
├── backend/                 # 后端服务
│   ├── app/
│   │   ├── api/             # API 路由
│   │   ├── models/          # 数据模型
│   │   ├── schemas/         # 请求/响应模型
│   │   ├── middleware/      # 中间件
│   │   └── utils/           # 工具函数
│   └── tests/
│       └── integration/     # 集成测试 (34 个)
│
├── frontend/                # 前端应用
│   └── src/
│       ├── api/             # API 调用封装
│       ├── components/      # 通用组件
│       ├── pages/           # 页面组件
│       ├── stores/          # 状态管理
│       └── types/           # TypeScript 类型
│
├── specs/                   # SDD 文档
├── Makefile                 # 快捷命令
└── docker-compose.yaml      # Docker 配置
```

## 📄 许可证

MIT License
