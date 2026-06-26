.PHONY: help install dev up down restart logs seed migrate test test-integration test-auth test-questions test-answers test-users test-votes test-cov test-frontend clean build

# Python venv path
VENV = backend/venv/bin/activate

# Default target
help: ## 显示帮助信息
	@echo "QASite MVP - 可用命令:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

# ============================================================
# 开发环境
# ============================================================

install: ## 安装所有依赖
	@echo "📦 创建 Python 虚拟环境..."
	cd backend && python3 -m venv venv
	@echo "📦 安装后端依赖..."
	cd backend && . venv/bin/activate && pip install -e ".[dev]"
	@echo "📦 安装前端依赖..."
	cd frontend && npm install
	@echo "✅ 依赖安装完成"

dev: ## 启动开发环境（仅数据库）
	docker compose up -d db
	@echo "✅ 数据库已启动"
	@echo "   运行以下命令启动应用:"
	@echo "   终端1: make dev-backend"
	@echo "   终端2: make dev-frontend"

dev-backend: ## 启动后端开发服务器
	. $(VENV) && cd backend && uvicorn app.main:app --reload --port 8000

dev-frontend: ## 启动前端开发服务器
	cd frontend && npm run dev

# ============================================================
# Docker 环境
# ============================================================

up: ## 启动所有服务（Docker）
	docker compose up -d
	@echo "✅ 所有服务已启动"
	@echo "   前端: http://localhost:5173"
	@echo "   后端: http://localhost:8000"
	@echo "   API 文档: http://localhost:8000/docs"

up-build: ## 重建并启动所有服务
	docker compose up -d --build
	@echo "✅ 所有服务已重建并启动"

down: ## 停止所有服务
	docker compose down

restart: ## 重启所有服务
	docker compose restart

logs: ## 查看所有服务日志
	docker compose logs -f

logs-backend: ## 查看后端日志
	docker compose logs -f backend

logs-frontend: ## 查看前端日志
	docker compose logs -f frontend

logs-db: ## 查看数据库日志
	docker compose logs -f db

# ============================================================
# 数据库操作
# ============================================================

migrate: ## 运行数据库迁移
	. $(VENV) && cd backend && alembic upgrade head
	@echo "✅ 数据库迁移完成"

migrate-create: ## 创建新的数据库迁移
	. $(VENV) && cd backend && alembic revision --autogenerate -m "$(MSG)"

migrate-downgrade: ## 回滚数据库迁移
	. $(VENV) && cd backend && alembic downgrade -1

seed: ## 导入初始数据
	. $(VENV) && cd backend && python scripts/seed.py
	@echo "✅ 初始数据导入完成"

db-shell: ## 进入数据库命令行
	docker compose exec db psql -U postgres -d qasite

db-reset: ## 重置数据库（⚠️ 会删除所有数据）
	docker compose down -v
	docker compose up -d db
	@echo "✅ 数据库已重置"

# ============================================================
# 测试
# ============================================================

test: ## 运行所有测试
	. $(VENV) && cd backend && pytest -v

test-integration: ## 运行 API 集成测试
	. $(VENV) && cd backend && pytest tests/integration/ -v

test-auth: ## 运行认证相关测试
	. $(VENV) && cd backend && pytest tests/integration/test_auth.py -v

test-questions: ## 运行问题相关测试
	. $(VENV) && cd backend && pytest tests/integration/test_questions.py -v

test-answers: ## 运行回答相关测试
	. $(VENV) && cd backend && pytest tests/integration/test_answers.py -v

test-users: ## 运行用户相关测试
	. $(VENV) && cd backend && pytest tests/integration/test_users.py -v

test-votes: ## 运行投票相关测试
	. $(VENV) && cd backend && pytest tests/integration/test_votes.py -v

test-cov: ## 运行测试并生成覆盖率报告
	. $(VENV) && cd backend && pytest --cov=app --cov-report=html --cov-report=term

test-frontend: ## 运行前端测试
	cd frontend && npm run test

# ============================================================
# 代码质量
# ============================================================

lint: ## 运行代码检查
	. $(VENV) && cd backend && ruff check .
	cd frontend && npm run lint

format: ## 格式化代码
	. $(VENV) && cd backend && ruff format .
	cd frontend && npm run format

# ============================================================
# 构建与部署
# ============================================================

build: ## 构建生产镜像
	docker compose -f docker-compose.yaml build

build-backend: ## 构建后端镜像
	docker build -t qasite-backend ./backend

build-frontend: ## 构建前端镜像
	docker build -t qasite-frontend ./frontend

# ============================================================
# 清理
# ============================================================

clean: ## 清理临时文件和缓存
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf backend/dist backend/*.egg-info
	@echo "✅ 清理完成"

clean-all: clean ## 清理所有（包括 venv、node_modules 和 Docker 数据）
	docker compose down -v
	rm -rf backend/venv frontend/node_modules frontend/dist
	@echo "✅ 全部清理完成"

# ============================================================
# 快捷命令
# ============================================================

setup: install migrate seed dev ## 首次安装：安装依赖 + 运行迁移 + 导入数据 + 启动服务

status: ## 查看服务状态
	docker compose ps

venv: ## 激活虚拟环境（提示）
	@echo "运行以下命令激活虚拟环境:"
	@echo "  source backend/venv/bin/activate"

.PHONY: dev-backend dev-frontend migrate-create db-reset test-cov build-backend build-frontend clean-all setup status venv
