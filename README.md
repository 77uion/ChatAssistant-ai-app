# 🤖 AI Chat Assistant - 轻量化AI对话小助手

基于 **DeepSeek 大模型** 的轻量化多轮对话助手，前后端分离架构，开箱即用。

## ✨ 核心功能

- 🤖 **多轮对话**: 自动拼接上下文历史，实现连贯的多轮对话
- ✂️ **智能截断**: 超长对话自动截断早期消息，确保不超 Token 上限
- 💬 **会话管理**: 新建、切换、删除对话会话
- 📝 **持久化存储**: 所有聊天记录存入 MySQL，支持历史回溯
- 🔑 **密钥安全**: API Key 独立文件存放，`.gitignore` 已配置不上传代码仓库
- 🔌 **模型可换**: LLM 调用统一封装，更换大模型只需修改 `config.py` 一行配置
- 🎨 **可视化界面**: Streamlit 构建的美观聊天 UI
- 📡 **接口标准化**: 所有 API 适配 Apifox 调试，自动生成 Swagger 文档

## 🏗️ 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 前端 | Streamlit | 网页聊天界面 |
| 后端 | FastAPI | RESTful API 服务 |
| 数据库 | MySQL | 会话与消息持久化 |
| ORM | SQLAlchemy | 数据库对象映射 |
| AI | DeepSeek API | 大模型对话引擎（可替换） |
| 接口调试 | Apifox / Swagger | API 文档与测试 |

## 📁 项目结构

```
ai-chat-assistant/
├── backend/                    # FastAPI 后端
│   ├── routers/                # API 路由层
│   │   ├── chat.py             # 对话接口（发送消息 / 获取历史）
│   │   └── session.py          # 会话管理接口（创建 / 列表 / 删除）
│   ├── services/               # 业务逻辑层
│   │   ├── llm_client.py       # 统一 LLM 调用客户端（换模型只改 config）
│   │   └── chat_service.py     # 对话核心逻辑（上下文拼接 / 截断）
│   ├── utils/
│   │   └── token_counter.py    # Token 估算计数器
│   ├── config.py               # 全局配置（密钥 / 数据库 / 模型参数）
│   ├── database.py             # 数据库连接池与 Session 管理
│   ├── models.py               # SQLAlchemy ORM 模型
│   ├── schemas.py              # Pydantic 请求 / 响应模型
│   └── main.py                 # FastAPI 应用入口
├── frontend/
│   └── app.py                  # Streamlit 聊天界面
├── sql/
│   └── init.sql                # 数据库初始化 SQL
├── api-key.txt                 # DeepSeek API Key（不上传）
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 三步部署教程

### 环境要求

- Python 3.10+
- MySQL 5.7+ / 8.0+
- [DeepSeek API Key](https://platform.deepseek.com/api_keys)

---

### 第一步：环境安装

```bash
# 1. 克隆项目
git clone <your-repo-url>
cd ai-chat-assistant

# 2. 创建虚拟环境（推荐）
python -m venv venv

# 3. 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

# 4. 安装依赖
pip install -r requirements.txt

# 5. 配置 API Key（在项目根目录创建 api-key.txt，写入你的真实 Key）
echo sk-your-real-api-key > api-key.txt
```

> ⚠️ `api-key.txt` 已写入 `.gitignore`，不会被提交到 Git 仓库。

---

### 第二步：数据库初始化

```bash
# 方式一：命令行导入（推荐）
mysql -u root -p < sql/init.sql

# 方式二：登录 MySQL 后手动执行
# mysql -u root -p
# source sql/init.sql;
```

接着修改 `backend/config.py` 中的数据库连接信息：

```python
DB_HOST     = "127.0.0.1"        # MySQL 地址
DB_PORT     = 3306               # 端口
DB_USER     = "root"             # 用户名
DB_PASSWORD = "your_password"    # 密码
DB_NAME     = "ai_chat_assistant"# 数据库名
```

> 也可通过环境变量 `DB_HOST` / `DB_PORT` / `DB_USER` / `DB_PASSWORD` / `DB_NAME` 覆盖配置。

---

### 第三步：项目启动

**终端 1 — 启动后端（FastAPI）：**

```bash
# 在项目根目录 ai-chat-assistant/ 下执行
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

启动成功后可访问：
- Swagger 文档: http://127.0.0.1:8000/docs
- ReDoc 文档: http://127.0.0.1:8000/redoc
- 健康检查: http://127.0.0.1:8000/

**终端 2 — 启动前端（Streamlit）：**

```bash
streamlit run frontend/app.py
```

浏览器自动打开 http://localhost:8501 即可开始对话。

---

## 📡 API 接口一览

所有接口均可导入 **Apifox** 调试。启动后端后，在 Apifox 中选择「导入 → URL 导入」，
输入 `http://127.0.0.1:8000/openapi.json` 即可自动生成接口文档。

### 会话管理

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/sessions/create` | 创建新会话 |
| GET | `/api/sessions/list?user_id=1` | 获取会话列表 |
| DELETE | `/api/sessions/delete/{id}` | 删除会话（级联删除消息） |

### 对话管理

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/chat/send` | 发送消息，获取 AI 回复 |
| GET | `/api/chat/messages/{session_id}` | 获取会话历史消息 |

---

## 🗄️ 数据库表结构

### users（用户表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT | 主键，自增 |
| username | VARCHAR(64) | 用户名（唯一） |
| password | VARCHAR(256) | 密码（预留） |
| avatar | VARCHAR(512) | 头像 URL |
| created_at | DATETIME | 注册时间 |
| updated_at | DATETIME | 更新时间 |

### sessions（会话表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT | 主键，自增 |
| user_id | BIGINT | 所属用户（外键） |
| title | VARCHAR(255) | 会话标题 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 最后活跃时间 |

### messages（消息表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT | 主键，自增 |
| session_id | BIGINT | 所属会话（外键） |
| role | VARCHAR(16) | 角色：user / assistant |
| content | TEXT | 消息内容 |
| token_count | INT | Token 估算数 |
| created_at | DATETIME | 发送时间 |

---

## 🔧 更换大模型

本项目 LLM 调用已统一封装在 `backend/services/llm_client.py`，更换模型只需修改 `backend/config.py`：

```python
# 示例：换成通义千问
DEEPSEEK_API_KEY  = "sk-your-qwen-key"
DEEPSEEK_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
DEEPSEEK_MODEL    = "qwen-turbo"

# 示例：换成 GLM
DEEPSEEK_API_KEY  = "your-glm-key"
DEEPSEEK_BASE_URL = "https://open.bigmodel.cn/api/paas/v4"
DEEPSEEK_MODEL    = "glm-4-flash"
```

无需修改任何业务代码。

---

## 🔧 PyCharm 配置

1. 用 PyCharm 打开项目根目录 `ai-chat-assistant/`
2. 配置 Python 解释器为项目虚拟环境
3. 运行配置：
   - **后端**: Script path → `backend/main.py`
   - **前端**: Module name → `streamlit`，Parameters → `run frontend/app.py`
4. 右键根目录 → Mark Directory as → Sources Root

---

## 📄 License

MIT License
