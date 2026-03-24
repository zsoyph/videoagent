# NAS Movie Agent - 智能影视助手

运行在NAS上的AI影音管家，通过自然语言交互实现一站式观影体验。

## 功能特性

- **AI对话搜索**: 使用自然语言查找影片，如"我想看诺兰的电影"、"推荐一部科幻片"
- **本地媒体库管理**: 自动扫描、索引和刮削影视元数据
- **多源播放**: 支持本地Jellyfin/Plex/Emby和流媒体平台
- **下载管理**: 集成qBittorrent/Transmission，支持BT/PT站点搜索
- **智能推荐**: 基于用户偏好和观影历史的个性化推荐
- **Web界面**: 响应式设计，支持桌面、平板和手机访问

## 系统架构

```
┌─────────────────────────────────────────────────────────────────┐
│                         用户交互层 (Frontend)                      │
│                     React + TypeScript + Tailwind CSS            │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                         AI Agent 编排层 (Backend)                  │
│                      Python + FastAPI + SQLAlchemy                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐            │
│  │ 影视聊天Agent │  │  协调Agent    │  │ 下载Agent    │            │
│  └──────────────┘  └──────────────┘  └──────────────┘            │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                         工具/服务层 (Tools/Services)               │
│  PostgreSQL  Redis  TMDB  Jellyfin  qBittorrent  Jackett         │
└─────────────────────────────────────────────────────────────────┘
```

## 快速开始

### 使用 Docker Compose 部署（推荐）

1. **克隆项目**
```bash
git clone <repository-url>
cd nas-movie-agent
```

2. **配置环境变量**
```bash
cp .env.example .env
# 编辑 .env 文件，填入你的配置
```

3. **启动服务**
```bash
docker-compose up -d
```

4. **访问应用**
- Web界面: http://your-nas-ip
- API文档: http://your-nas-ip:8080/docs
- 默认账号: admin / admin123

### 环境变量配置

```env
# AI Providers
OPENAI_API_KEY=sk-...           # OpenAI API密钥（可选）
ANTHROPIC_API_KEY=sk-ant-...    # Anthropic API密钥（可选）

# TMDB（用于影视元数据刮削）
TMDB_API_KEY=...                # 从 https://www.themoviedb.org/settings/api 获取

# 媒体路径（根据你的NAS调整）
MOVIE_PATH=/path/to/movies
TV_PATH=/path/to/tv
DOWNLOAD_PATH=/path/to/downloads

# 媒体服务器（可选）
JELLYFIN_URL=http://jellyfin:8096
JELLYFIN_API_KEY=...

# 下载客户端（可选）
QBITTORRENT_URL=http://qbittorrent:8080
QBITTORRENT_USERNAME=admin
QBITTORRENT_PASSWORD=...

# 索引器（可选，用于资源搜索）
JACKETT_URL=http://jackett:9117
JACKETT_API_KEY=...
```

## 开发指南

### 后端开发

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

### 前端开发

```bash
cd frontend
npm install
npm run dev
```

## API文档

启动服务后访问: http://your-nas-ip:8080/docs

主要API模块：
- `/api/v1/auth` - 认证管理
- `/api/v1/chat` - AI对话
- `/api/v1/library` - 媒体库管理
- `/api/v1/downloads` - 下载管理
- `/api/v1/player` - 播放控制
- `/api/v1/system` - 系统管理

## 支持的NAS平台

- [x] Synology DSM 7.0+
- [x] QNAP QTS 5.0+
- [x] UGREEN NAS
- [x] ZSpace (极空间)
- [x] 自托管Docker环境

## 技术栈

**后端:**
- Python 3.11
- FastAPI
- SQLAlchemy (PostgreSQL)
- Redis
- OpenAI/Anthropic API

**前端:**
- React 18
- TypeScript
- Tailwind CSS
- Zustand (状态管理)
- TanStack Query (数据获取)

**部署:**
- Docker & Docker Compose
- Nginx

## 系统要求

**最低配置:**
- CPU: 2核
- 内存: 4GB RAM
- 存储: 1GB (应用) + 媒体存储
- 网络: 可访问互联网（AI功能和元数据刮削）

**推荐配置:**
- CPU: 4核+
- 内存: 8GB RAM (如使用本地AI模型需16GB+)
- 存储: SSD推荐
- GPU: 可选（用于本地AI模型加速）

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

## 致谢

- [TMDB](https://www.themoviedb.org/) - 影视元数据
- [FastAPI](https://fastapi.tiangolo.com/) - Web框架
- [Tailwind CSS](https://tailwindcss.com/) - CSS框架
