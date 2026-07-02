
# CloudNote AI - AI 驱动的智能云笔记系统

> 一个集笔记管理、AI 智能分析、数据统计于一体的全栈 Web 应用，采用 Flask + SQLAlchemy + OpenAI API 构建。

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)](https://flask.palletsprojects.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-pytest-orange.svg)](https://pytest.org)

## 项目简介

CloudNote AI 是一个智能云笔记系统，将传统笔记管理与大语言模型（LLM）能力结合，提供 AI 摘要生成、关键词提取、智能标签推荐、写作建议等功能。项目采用前后端分离架构，后端提供 RESTful API，前端为原生 JavaScript SPA。

### 核心亮点

- **AI 双模式设计**：集成 OpenAI API 实现高质量 AI 分析，同时内置本地 NLP 算法（提取式摘要、TF 关键词提取、规则写作检查），无 API Key 也可完整运行
- **JWT 认证体系**：基于 Access Token + Refresh Token 的无状态认证，支持自动续期
- **完整 CRUD**：笔记的创建、读取、更新、删除，支持标签管理、全文搜索、置顶、分页
- **数据可视化**：笔记统计仪表盘，展示总量、标签分布、30天活跃度
- **工程化实践**：应用工厂模式、Blueprint 模块化、分层架构（路由→服务→模型）、单元测试覆盖、Docker 容器化

## 技术栈

| 层级 | 技术选型 | 说明 |
|------|---------|------|
| 后端框架 | Flask 3.0 | 轻量级 WSGI 框架 |
| ORM | Flask-SQLAlchemy | 数据库抽象层 |
| 认证 | Flask-JWT-Extended | JWT Token 认证 |
| 限流 | Flask-Limiter | API 速率限制 |
| AI 服务 | OpenAI API / 本地 NLP | 双模式 AI 引擎 |
| 数据库 | SQLite（开发）/ PostgreSQL（生产） | 可配置切换 |
| 前端 | HTML + CSS + Vanilla JS | 无框架依赖 SPA |
| 测试 | pytest + pytest-cov | 单元测试 + 覆盖率 |
| 容器化 | Docker + Docker Compose | 一键部署 |

## 项目架构

```
CloudNote-AI/
├── app/                    # 后端应用
│   ├── __init__.py         # 应用工厂 (create_app)
│   ├── models.py           # 数据模型 (User, Note, Tag)
│   ├── auth.py             # 认证蓝图 (注册/登录/Token)
│   ├── notes.py            # 笔记蓝图 (CRUD/搜索/标签)
│   ├── ai.py               # AI 蓝图 (摘要/关键词/标签/建议)
│   ├── stats.py            # 统计蓝图 (仪表盘数据)
│   ├── services/
│   │   └── ai_service.py   # AI 服务层 (OpenAI + 本地算法)
│   └── utils/
│       └── validators.py   # 输入验证工具
├── frontend/               # 前端 SPA
│   ├── index.html          # 单页应用入口
│   ├── css/style.css       # 样式表
│   └── js/app.js           # 应用逻辑
├── tests/                  # 测试套件
│   ├── conftest.py         # 测试夹具
│   ├── test_auth.py        # 认证测试
│   ├── test_notes.py       # 笔记测试
│   └── test_ai.py          # AI 服务测试
├── scripts/
│   └── init_db.py          # 数据库初始化 + 演示数据
├── config.py               # 多环境配置
├── run.py                  # 启动入口
├── Dockerfile              # 容器构建
├── docker-compose.yml      # 容器编排
├── Makefile                # 开发命令
└── requirements.txt        # Python 依赖
```

## 快速开始

### 方式一：本地运行（推荐初次体验）

```bash
# 1. 克隆项目
git clone https://github.com/yourusername/CloudNote-AI.git
cd CloudNote-AI

# 2. 创建虚拟环境并安装依赖
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 3. 初始化数据库（含演示数据）
python scripts/init_db.py

# 4. 启动应用
python run.py

# 5. 打开浏览器
# 访问 http://localhost:5000
# 演示账号: demo@cloudnote.ai / demo123456
```

### 方式二：Docker 部署

```bash
# 一键启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止
docker-compose down
```

### 启用完整 AI 功能（可选）

```bash
# 复制环境变量文件
cp .env.example .env

# 在 .env 中填入你的 OpenAI API Key
OPENAI_API_KEY=sk-your-api-key-here

# 重启应用即可使用 GPT 驱动的 AI 功能
```

> **无 API Key 也能用**：项目内置本地 NLP 算法，不配置 OpenAI Key 时自动切换到 Demo 模式，所有功能均可体验。

## 功能演示

### 用户认证
- 注册 / 登录 / 退出
- JWT Access Token（24h）+ Refresh Token 自动续期
- 个人资料修改、密码修改

### 笔记管理
- 创建 / 编辑 / 删除笔记
- 富文本内容编辑，自动保存（2秒防抖）
- 标签系统（多对多关系）
- 全文搜索（标题 + 内容）
- 置顶功能
- 分页加载（每页10条，最多50条）

### AI 智能功能
| 功能 | OpenAI 模式 | 本地 Demo 模式 |
|------|------------|---------------|
| 智能摘要 | GPT 抽象式摘要 | 提取式摘要（句子频率评分） |
| 关键词提取 | 语义级关键词 | TF 词频 + Bigram 短语提取 |
| 标签推荐 | 上下文感知标签 | 基于关键词的标签映射 |
| 写作建议 | GPT 深度分析 | 规则引擎（长句检测、被动语态、重复词） |

### 数据统计
- 笔记总数、标签数、总字数、篇均字数
- 标签使用分布
- 30天写作活跃度时间线

## API 文档

### 认证接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | `/api/auth/register` | 用户注册 | 否 |
| POST | `/api/auth/login` | 用户登录 | 否 |
| POST | `/api/auth/refresh` | 刷新 Token | Refresh Token |
| GET | `/api/auth/me` | 获取个人信息 | 是 |
| PUT | `/api/auth/me` | 修改个人信息 | 是 |
| POST | `/api/auth/change-password` | 修改密码 | 是 |

### 笔记接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | `/api/notes` | 获取笔记列表（支持搜索/筛选/分页） | 是 |
| GET | `/api/notes/:id` | 获取单个笔记 | 是 |
| POST | `/api/notes` | 创建笔记 | 是 |
| PUT | `/api/notes/:id` | 更新笔记 | 是 |
| DELETE | `/api/notes/:id` | 删除笔记 | 是 |
| PATCH | `/api/notes/:id/pin` | 切换置顶状态 | 是 |

### AI 接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | `/api/ai/status` | AI 服务状态 | 否 |
| POST | `/api/ai/summarize/:id` | 生成摘要 | 是 |
| POST | `/api/ai/keywords/:id` | 提取关键词 | 是 |
| POST | `/api/ai/suggest-tags/:id` | 推荐标签 | 是 |
| POST | `/api/ai/improve/:id` | 写作建议 | 是 |

### 统计接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | `/api/stats/overview` | 统计概览 | 是 |
| GET | `/api/stats/tags` | 标签分布 | 是 |
| GET | `/api/stats/activity` | 活跃度时间线 | 是 |

## 运行测试

```bash
# 运行全部测试
pytest tests/ -v

# 生成覆盖率报告
pytest tests/ --cov=app --cov-report=term-missing

# 生成 HTML 覆盖率报告
pytest tests/ --cov=app --cov-report=html
# 打开 htmlcov/index.html 查看详细报告
```

## 数据库设计

### ER 关系图

```
┌──────────┐       ┌──────────┐       ┌──────────┐
│   User   │       │   Note   │       │   Tag    │
├──────────┤       ├──────────┤       ├──────────┤
│ id (PK)  │──┐    │ id (PK)  │──┐    │ id (PK)  │
│ username │  │    │ title    │  │    │ name     │
│ email    │  └───<│ user_id  │  │    │ user_id  │
│ password │       │ content  │  │    │created_at│
│created_at│       │is_pinned │  │    └──────────┘
│last_login│       │created_at│  │         │
└──────────┘       │updated_at│  │         │
                   └──────────┘  │         │
                       │         │         │
                       └────┬────┘         │
                            │              │
                    ┌───────┴───────┐      │
                    │   note_tags   │<─────┘
                    │ (association) │
                    ├───────────────┤
                    │ note_id (FK)  │
                    │ tag_id (FK)   │
                    └───────────────┘
```

## 开发命令

```bash
make help      # 查看所有命令
make install   # 安装依赖
make run       # 启动开发服务器
make test      # 运行测试
make test-cov  # 测试 + 覆盖率
make clean     # 清理缓存文件
make docker-build  # 构建 Docker 镜像
make docker-run    # Docker Compose 启动
```

## 技术决策说明

### 为什么选择 Flask 而不是 Django？
Flask 轻量灵活，适合展示架构设计能力。项目通过 Blueprint 实现模块化，通过应用工厂模式支持多环境配置，体现了对框架原理的理解。

### 为什么 AI 服务设计成双模式？
实际项目中，AI API 调用有成本和网络依赖。双模式设计（OpenAI + 本地算法）保证了项目开箱即用，同时展示了 API 集成和算法实现两种能力。

### 为什么前端用 Vanilla JS 而不是 React/Vue？
展示原生 JavaScript 能力（DOM 操作、Fetch API、状态管理、事件处理），同时避免构建工具依赖，项目可直接运行。

## License

[MIT](LICENSE)

## 联系方式

如有问题或建议，欢迎提 Issue 或 PR。
