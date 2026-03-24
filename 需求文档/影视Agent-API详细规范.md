# NAS 影视 Agent 助手 - API详细规范

> 版本：v1.0
> 日期：2026-03-24
> 协议：REST API + WebSocket
> 格式：JSON

---

## 1. API设计规范

### 1.1 基础信息

| 项目 | 说明 |
|------|------|
| 基础URL | `http://<nas-ip>:8080/api/v1` |
| 协议 | HTTP/1.1 或 HTTP/2 |
| 字符编码 | UTF-8 |
| 请求格式 | `application/json` |
| 响应格式 | `application/json` |
| 认证方式 | Bearer Token (JWT) |

### 1.2 URL设计规范

```
/api/v1/{资源}/{操作}

示例：
- GET    /api/v1/movies              # 获取影片列表
- GET    /api/v1/movies/{id}         # 获取单个影片
- POST   /api/v1/movies/search       # 搜索影片
- POST   /api/v1/chat/message        # 发送聊天消息
- GET    /api/v1/downloads/tasks     # 获取下载任务列表
```

### 1.3 通用请求头

```http
Content-Type: application/json
Authorization: Bearer <jwt_token>
X-Request-ID: <uuid>          # 可选，用于请求追踪
X-Client-Version: 1.0.0       # 可选，客户端版本
```

### 1.4 通用响应格式

```json
{
  "code": 200,           // HTTP状态码或业务状态码
  "message": "success",  // 状态描述
  "data": {},            // 响应数据（可选）
  "pagination": {        // 分页信息（可选）
    "page": 1,
    "page_size": 20,
    "total": 100,
    "total_pages": 5
  },
  "request_id": "uuid"   // 请求ID，用于排查
}
```

### 1.5 HTTP状态码

| 状态码 | 含义 | 使用场景 |
|--------|------|----------|
| 200 | OK | 请求成功 |
| 201 | Created | 资源创建成功 |
| 204 | No Content | 删除成功，无返回内容 |
| 400 | Bad Request | 请求参数错误 |
| 401 | Unauthorized | 未认证或Token过期 |
| 403 | Forbidden | 无权限访问 |
| 404 | Not Found | 资源不存在 |
| 409 | Conflict | 资源冲突（如重复创建）|
| 422 | Unprocessable Entity | 业务逻辑错误 |
| 429 | Too Many Requests | 请求频率限制 |
| 500 | Internal Server Error | 服务器内部错误 |
| 503 | Service Unavailable | 服务暂时不可用 |

### 1.6 错误响应格式

```json
{
  "code": 400,
  "message": "请求参数错误",
  "errors": [
    {
      "field": "username",
      "code": "required",
      "message": "用户名不能为空"
    },
    {
      "field": "password",
      "code": "min_length",
      "message": "密码长度至少8位"
    }
  ],
  "request_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

---

## 2. 认证模块 (Auth)

### 2.1 用户登录

**POST** `/auth/login`

**请求体：**
```json
{
  "username": "admin",
  "password": "password123",
  "remember_me": true
}
```

**响应：**
```json
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "Bearer",
    "expires_in": 3600,
    "user": {
      "id": 1,
      "username": "admin",
      "nickname": "管理员",
      "avatar": "/avatars/default.png",
      "role": "admin",
      "preferences": {
        "language": "zh-CN",
        "theme": "dark"
      }
    }
  }
}
```

### 2.2 Token刷新

**POST** `/auth/refresh`

**请求头：**
```http
Authorization: Bearer <refresh_token>
```

**响应：**
```json
{
  "code": 200,
  "message": "刷新成功",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "expires_in": 3600
  }
}
```

### 2.3 用户登出

**POST** `/auth/logout`

**响应：**
```json
{
  "code": 200,
  "message": "登出成功"
}
```

### 2.4 获取当前用户信息

**GET** `/auth/me`

**响应：**
```json
{
  "code": 200,
  "data": {
    "id": 1,
    "username": "admin",
    "nickname": "管理员",
    "avatar": "/avatars/default.png",
    "role": "admin",
    "created_at": "2024-01-01T00:00:00Z",
    "preferences": {
      "language": "zh-CN",
      "theme": "dark",
      "chat_style": "default"
    }
  }
}
```

---

## 3. 对话模块 (Chat)

### 3.1 发送消息

**POST** `/chat/message`

**请求体：**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "我想看星际穿越",
  "mode": "auto",
  "context": {
    "location": "living_room",
    "device": "tv"
  },
  "attachments": [
    {
      "type": "image",
      "url": "/uploads/image_123.jpg"
    }
  ]
}
```

**参数说明：**
| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| session_id | string | 否 | 会话ID，为空则创建新会话 |
| message | string | 是 | 用户消息内容 |
| mode | string | 否 | 处理模式：auto/local/cloud，默认auto |
| context | object | 否 | 上下文信息 |
| attachments | array | 否 | 附件列表（图片等）|

**响应（流式）：**
```json
{
  "code": 200,
  "data": {
    "message_id": "msg_123456",
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "type": "movie_list",
    "content": "为您找到《星际穿越》的相关信息：",
    "movies": [
      {
        "id": "tt1375666",
        "title": "星际穿越",
        "original_title": "Interstellar",
        "year": 2014,
        "poster": "https://image.tmdb.org/t/p/w500/...",
        "rating": 8.7,
        "local_available": true,
        "local_files": [
          {
            "id": 1,
            "resolution": "4K",
            "hdr": "HDR10",
            "audio": ["Dolby Atmos", "DTS-HD MA"],
            "size": 45000000000
          }
        ],
        "streaming": [
          {
            "platform": "netflix",
            "available": true,
            "quality": "4K",
            "hdr": "Dolby Vision"
          }
        ]
      }
    ],
    "suggested_actions": [
      {
        "type": "play",
        "label": "立即播放",
        "params": {
          "movie_id": "tt1375666",
          "source": "local",
          "file_id": 1
        }
      },
      {
        "type": "detail",
        "label": "查看详情",
        "params": {
          "movie_id": "tt1375666"
        }
      }
    ],
    "intent": "search_and_play",
    "confidence": 0.95,
    "created_at": "2024-03-24T10:30:00Z"
  }
}
```

**响应类型 (type)：**
| 类型 | 说明 | 适用场景 |
|------|------|----------|
| text | 纯文本回复 | 闲聊、说明 |
| movie_list | 影片列表 | 搜索结果 |
| movie_detail | 单个影片详情 | 详情查询 |
| play_options | 播放选项 | 需要用户选择播放源 |
| download_status | 下载状态 | 下载任务更新 |
| error | 错误提示 | 处理失败 |

### 3.2 获取会话历史

**GET** `/chat/sessions/{session_id}/messages`

**查询参数：**
| 参数 | 类型 | 说明 |
|------|------|------|
| page | int | 页码，默认1 |
| page_size | int | 每页条数，默认20 |
| before | string | 获取某消息之前的历史 |

**响应：**
```json
{
  "code": 200,
  "data": {
    "messages": [
      {
        "id": "msg_001",
        "role": "user",
        "content": "我想看星际穿越",
        "created_at": "2024-03-24T10:29:30Z"
      },
      {
        "id": "msg_002",
        "role": "assistant",
        "content": "为您找到《星际穿越》的相关信息...",
        "type": "movie_list",
        "movies": [...],
        "created_at": "2024-03-24T10:29:35Z"
      }
    ]
  },
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 50
  }
}
```

### 3.3 获取会话列表

**GET** `/chat/sessions`

**响应：**
```json
{
  "code": 200,
  "data": {
    "sessions": [
      {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "title": "星际穿越相关",
        "last_message": "我想看星际穿越",
        "last_message_time": "2024-03-24T10:29:30Z",
        "message_count": 5,
        "created_at": "2024-03-24T10:00:00Z"
      }
    ]
  }
}
```

### 3.4 删除会话

**DELETE** `/chat/sessions/{session_id}`

**响应：**
```json
{
  "code": 200,
  "message": "会话已删除"
}
```

---

## 4. 媒体库模块 (Library)

### 4.1 获取影片列表

**GET** `/library/movies`

**查询参数：**
| 参数 | 类型 | 说明 |
|------|------|------|
| page | int | 页码，默认1 |
| page_size | int | 每页条数，默认20，最大100 |
| sort_by | string | 排序字段：title/year/rating/created_at |
| sort_order | string | 排序方向：asc/desc |
| genre | string | 类型筛选，多个用逗号分隔 |
| year | int | 年份筛选 |
| min_rating | float | 最低评分 |
| has_local | bool | 是否只显示有本地文件的 |
| keyword | string | 关键词搜索 |

**响应：**
```json
{
  "code": 200,
  "data": {
    "movies": [
      {
        "id": "tt1375666",
        "title": "星际穿越",
        "original_title": "Interstellar",
        "year": 2014,
        "poster": "https://image.tmdb.org/t/p/w500/...",
        "backdrop": "https://image.tmdb.org/t/p/original/...",
        "rating": 8.7,
        "genres": ["科幻", "冒险", "剧情"],
        "runtime": 169,
        "overview": "在不久的将来，地球农作物因枯萎病...",
        "local_files": [
          {
            "id": 1,
            "path": "/movies/Interstellar.2014.2160p.BluRay.x265.mkv",
            "resolution": "4K",
            "video_codec": "HEVC",
            "audio_codecs": ["DTS-HD MA", "AC3"],
            "hdr": "HDR10",
            "size": 45000000000,
            "modified_at": "2024-03-01T00:00:00Z"
          }
        ],
        "watched": false,
        "favorite": true,
        "created_at": "2024-03-01T00:00:00Z",
        "updated_at": "2024-03-01T00:00:00Z"
      }
    ]
  },
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 1247,
    "total_pages": 63
  }
}
```

### 4.2 获取影片详情

**GET** `/library/movies/{movie_id}`

**响应：**
```json
{
  "code": 200,
  "data": {
    "id": "tt1375666",
    "title": "星际穿越",
    "original_title": "Interstellar",
    "year": 2014,
    "poster": "https://image.tmdb.org/t/p/w500/...",
    "backdrop": "https://image.tmdb.org/t/p/original/...",
    "rating": 8.7,
    "genres": ["科幻", "冒险", "剧情"],
    "runtime": 169,
    "overview": "在不久的将来，地球农作物因枯萎病...",
    "directors": [
      {
        "id": "nm0634240",
        "name": "克里斯托弗·诺兰",
        "photo": "https://image.tmdb.org/t/p/w200/..."
      }
    ],
    "cast": [
      {
        "id": "nm0000190",
        "name": "马修·麦康纳",
        "character": "Cooper",
        "photo": "https://image.tmdb.org/t/p/w200/...",
        "order": 0
      }
    ],
    "local_files": [...],
    "streaming_availability": [
      {
        "platform": "netflix",
        "name": "Netflix",
        "available": true,
        "quality": "4K",
        "hdr": "Dolby Vision",
        "url": "https://www.netflix.com/title/...",
        "expires_at": null
      }
    ],
    "recommendations": [
      {
        "id": "tt0816692",
        "title": "火星救援",
        "poster": "...",
        "rating": 8.0
      }
    ],
    "watched": false,
    "favorite": true,
    "watchlist": false,
    "user_rating": null,
    "user_review": null
  }
}
```

### 4.3 更新影片信息

**PATCH** `/library/movies/{movie_id}`

**请求体：**
```json
{
  "favorite": true,
  "watched": true,
  "user_rating": 10,
  "user_review": "诺兰最好的作品之一"
}
```

**响应：**
```json
{
  "code": 200,
  "message": "更新成功",
  "data": {
    "id": "tt1375666",
    "favorite": true,
    "watched": true,
    "user_rating": 10,
    "user_review": "诺兰最好的作品之一"
  }
}
```

### 4.4 触发媒体库扫描

**POST** `/library/scan`

**请求体：**
```json
{
  "paths": ["/movies", "/tv"],
  "mode": "incremental",
  "force_metadata_refresh": false
}
```

**参数说明：**
| 字段 | 类型 | 说明 |
|------|------|------|
| paths | array | 要扫描的路径，为空则扫描全部 |
| mode | string | 扫描模式：full(全量)/incremental(增量) |
| force_metadata_refresh | bool | 是否强制刷新元数据 |

**响应：**
```json
{
  "code": 202,
  "message": "扫描任务已启动",
  "data": {
    "task_id": "scan_123456",
    "status": "running",
    "started_at": "2024-03-24T10:30:00Z"
  }
}
```

### 4.5 获取扫描状态

**GET** `/library/scan/{task_id}`

**响应：**
```json
{
  "code": 200,
  "data": {
    "task_id": "scan_123456",
    "status": "running",
    "progress": 45,
    "current_file": "/movies/Dune.2021.mkv",
    "scanned_files": 450,
    "total_files": 1000,
    "new_movies": 3,
    "updated_movies": 5,
    "started_at": "2024-03-24T10:30:00Z",
    "estimated_completion": "2024-03-24T10:35:00Z"
  }
}
```

### 4.6 搜索影片

**POST** `/library/search`

**请求体：**
```json
{
  "query": "诺兰 科幻",
  "search_in": ["title", "original_title", "cast", "director"],
  "filters": {
    "year_from": 2010,
    "year_to": 2024,
    "genres": ["科幻"],
    "min_rating": 8.0
  },
  "page": 1,
  "page_size": 20
}
```

**响应：**
```json
{
  "code": 200,
  "data": {
    "movies": [...],
    "total": 5,
    "search_time_ms": 45
  },
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 5,
    "total_pages": 1
  }
}
```

---

## 5. 播放控制模块 (Player)

### 5.1 获取最佳播放源

**POST** `/player/best-source`

**请求体：**
```json
{
  "movie_id": "tt1375666",
  "preferences": {
    "priority": "quality",
    "preferred_resolution": "4K",
    "preferred_hdr": ["Dolby Vision", "HDR10"],
    "device": "tv"
  }
}
```

**参数说明：**
| 字段 | 类型 | 说明 |
|------|------|------|
| priority | string | quality/convenience/cost |
| device | string | tv/mobile/web |

**响应：**
```json
{
  "code": 200,
  "data": {
    "recommended": {
      "type": "local",
      "source": "jellyfin",
      "movie_id": "tt1375666",
      "file_id": 1,
      "reason": "本地4K HDR版本，画质最佳",
      "quality": {
        "resolution": "3840x2160",
        "hdr": "HDR10",
        "video_codec": "HEVC",
        "audio": ["DTS-HD MA", "AC3"]
      },
      "play_url": "http://jellyfin:8096/web/index.html#!/details?id=...",
      "direct_stream_url": "http://jellyfin:8096/Videos/.../stream.mkv"
    },
    "alternatives": [
      {
        "type": "streaming",
        "platform": "netflix",
        "name": "Netflix",
        "quality": "4K",
        "hdr": "Dolby Vision",
        "url": "https://www.netflix.com/title/...",
        "requires_subscription": true
      },
      {
        "type": "local",
        "source": "plex",
        "movie_id": "tt1375666",
        "file_id": 1,
        "reason": "1080p版本，适合网络不佳时",
        "quality": {
          "resolution": "1920x1080"
        }
      }
    ]
  }
}
```

### 5.2 启动播放

**POST** `/player/play`

**请求体：**
```json
{
  "movie_id": "tt1375666",
  "source_type": "local",
  "source": "jellyfin",
  "file_id": 1,
  "player_type": "external",
  "device_id": "living_room_tv"
}
```

**参数说明：**
| 字段 | 类型 | 说明 |
|------|------|------|
| player_type | string | internal/external/remote |
| device_id | string | 播放设备ID（用于投屏） |

**响应：**
```json
{
  "code": 200,
  "message": "播放已启动",
  "data": {
    "session_id": "play_123456",
    "status": "playing",
    "player": "jellyfin",
    "play_url": "http://jellyfin:8096/web/index.html#!/details?id=...",
    "started_at": "2024-03-24T10:30:00Z"
  }
}
```

### 5.3 获取播放设备列表

**GET** `/player/devices`

**响应：**
```json
{
  "code": 200,
  "data": {
    "devices": [
      {
        "id": "living_room_tv",
        "name": "客厅电视",
        "type": "dlna",
        "icon": "tv",
        "available": true,
        "last_seen": "2024-03-24T10:00:00Z"
      },
      {
        "id": "bedroom_appletv",
        "name": "卧室 Apple TV",
        "type": "airplay",
        "icon": "appletv",
        "available": true
      }
    ]
  }
}
```

---

## 6. 下载管理模块 (Download)

### 6.1 获取下载任务列表

**GET** `/downloads/tasks`

**查询参数：**
| 参数 | 类型 | 说明 |
|------|------|------|
| status | string | 状态筛选：pending/downloading/completed/error |
| page | int | 页码 |
| page_size | int | 每页条数 |

**响应：**
```json
{
  "code": 200,
  "data": {
    "tasks": [
      {
        "id": "task_123456",
        "movie_id": "tt15239678",
        "movie_title": "沙丘2",
        "movie_year": 2024,
        "poster": "https://image.tmdb.org/t/p/w200/...",
        "type": "torrent",
        "status": "downloading",
        "progress": 45.5,
        "downloaded_size": 12800000000,
        "total_size": 28000000000,
        "download_speed": 8500000,
        "upload_speed": 500000,
        "eta": 4800,
        "seeds": 45,
        "peers": 120,
        "source": {
          "name": "馒头",
          "type": "pt"
        },
        "downloader": "qbittorrent",
        "external_id": "torrent_hash",
        "save_path": "/downloads/movies/",
        "started_at": "2024-03-24T08:00:00Z",
        "created_at": "2024-03-24T08:00:00Z"
      }
    ],
    "summary": {
      "total_speed_down": 12500000,
      "total_speed_up": 2000000,
      "active_count": 3,
      "queued_count": 2,
      "completed_count": 156,
      "error_count": 1
    }
  },
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 10
  }
}
```

### 6.2 创建下载任务

**POST** `/downloads/tasks`

**请求体：**
```json
{
  "query": "沙丘2 4K",
  "movie_id": "tt15239678",
  "auto_select": true,
  "preferences": {
    "min_resolution": "2160p",
    "preferred_hdr": ["Dolby Vision", "HDR10"],
    "preferred_audio": ["Atmos", "DTS-X"],
    "max_size": 50000000000,
    "min_seeds": 10
  },
  "save_path": "/downloads/movies/",
  "priority": 1,
  "start_paused": false
}
```

**响应：**
```json
{
  "code": 201,
  "message": "下载任务已创建",
  "data": {
    "task_id": "task_789012",
    "status": "pending",
    "selected_source": {
      "name": "馒头",
      "title": "Dune.Part.Two.2024.2160p.BluRay.HEVC.DTS-HD.MA.TrueHD.7.1-Group",
      "size": 28500000000,
      "seeds": 156,
      "peers": 45
    },
    "created_at": "2024-03-24T10:30:00Z"
  }
}
```

### 6.3 搜索下载资源

**POST** `/downloads/search`

**请求体：**
```json
{
  "query": "沙丘2 4K",
  "movie_id": "tt15239678",
  "indexers": ["jackett_mteam", "jackett_pter"],
  "category": "movie",
  "timeout": 30
}
```

**响应：**
```json
{
  "code": 200,
  "data": {
    "search_id": "search_123",
    "status": "completed",
    "results": [
      {
        "id": "result_001",
        "title": "Dune.Part.Two.2024.2160p.BluRay.HEVC.DTS-HD.MA.TrueHD.7.1-Group",
        "size": 28500000000,
        "seeds": 156,
        "peers": 45,
        "download_url": "magnet:?xt=urn:btih:...",
        "indexer": "馒头",
        "category": "Movie/UHD",
        "publish_date": "2024-03-15T00:00:00Z",
        "resolution": "2160p",
        "hdr": "HDR10",
        "audio": ["DTS-HD MA", "TrueHD"],
        "health_score": 95
      },
      {
        "id": "result_002",
        "title": "Dune.Part.Two.2024.1080p.BluRay.x264-Group",
        "size": 15000000000,
        "seeds": 234,
        "peers": 89,
        "resolution": "1080p",
        "health_score": 90
      }
    ],
    "total_results": 15,
    "search_time_ms": 2500
  }
}
```

### 6.4 控制下载任务

**POST** `/downloads/tasks/{task_id}/control`

**请求体：**
```json
{
  "action": "pause"
}
```

**action可选值：**
| 值 | 说明 |
|----|------|
| pause | 暂停下载 |
| resume | 恢复下载 |
| stop | 停止下载 |
| remove | 删除任务（保留文件） |
| remove_and_delete | 删除任务和文件 |
| force_start | 强制开始 |
| recheck | 重新校验 |

**响应：**
```json
{
  "code": 200,
  "message": "操作成功",
  "data": {
    "task_id": "task_123456",
    "action": "pause",
    "previous_status": "downloading",
    "current_status": "paused"
  }
}
```

### 6.5 更新下载任务优先级

**PATCH** `/downloads/tasks/{task_id}/priority`

**请求体：**
```json
{
  "priority": 1
}
```

**响应：**
```json
{
  "code": 200,
  "message": "优先级已更新"
}
```

### 6.6 获取下载器状态

**GET** `/downloads/status`

**响应：**
```json
{
  "code": 200,
  "data": {
    "downloaders": [
      {
        "name": "qbittorrent",
        "type": "qbittorrent",
        "version": "4.6.0",
        "status": "connected",
        "global_speed_down": 12500000,
        "global_speed_up": 2000000,
        "active_downloads": 3,
        "active_uploads": 8,
        "queueing_enabled": true,
        "max_active_downloads": 5
      }
    ]
  }
}
```

---

## 7. 系统模块 (System)

### 7.1 获取系统状态

**GET** `/system/status`

**响应：**
```json
{
  "code": 200,
  "data": {
    "version": "1.0.0",
    "build_time": "2024-03-24T00:00:00Z",
    "uptime": 86400,
    "status": "healthy",
    "components": {
      "api": "healthy",
      "database": "healthy",
      "ai_model": "healthy",
      "download_client": "healthy",
      "media_server": {
        "jellyfin": "connected",
        "plex": "disconnected"
      }
    },
    "resources": {
      "cpu_percent": 25.5,
      "memory": {
        "total": 16777216000,
        "used": 8388608000,
        "percent": 50
      },
      "disk": {
        "path": "/movies",
        "total": 10995116277760,
        "used": 8246337208320,
        "free": 2748779069440,
        "percent": 75
      }
    }
  }
}
```

### 7.2 获取系统配置

**GET** `/system/config`

**响应：**
```json
{
  "code": 200,
  "data": {
    "general": {
      "language": "zh-CN",
      "theme": "dark",
      "timezone": "Asia/Shanghai"
    },
    "library": {
      "scan_interval": 3600,
      "auto_scan_on_start": true,
      "movie_paths": ["/movies"],
      "tv_paths": ["/tv"]
    },
    "ai": {
      "deployment_mode": "hybrid",
      "local_model": "qwen2.5-7b",
      "cloud_provider": "openrouter",
      "cloud_model": "qwen2.5-72b"
    },
    "download": {
      "default_save_path": "/downloads",
      "auto_start_download": true,
      "auto_import": true,
      "bandwidth_limit": 0
    },
    "notification": {
      "enabled": true,
      "channels": ["pushover"],
      "events": ["download_complete", "import_complete"]
    }
  }
}
```

### 7.3 更新系统配置

**PUT** `/system/config`

**请求体：**
```json
{
  "general": {
    "language": "zh-CN",
    "theme": "dark"
  }
}
```

**响应：**
```json
{
  "code": 200,
  "message": "配置已更新"
}
```

### 7.4 获取日志

**GET** `/system/logs`

**查询参数：**
| 参数 | 类型 | 说明 |
|------|------|------|
| level | string | 日志级别：debug/info/warning/error |
| module | string | 模块筛选 |
| start_time | string | 开始时间 ISO8601 |
| end_time | string | 结束时间 ISO8601 |
| limit | int | 条数限制 |

**响应：**
```json
{
  "code": 200,
  "data": {
    "logs": [
      {
        "timestamp": "2024-03-24T10:30:00Z",
        "level": "info",
        "module": "download",
        "message": "下载任务已创建：沙丘2",
        "context": {
          "task_id": "task_123"
        }
      }
    ]
  }
}
```

### 7.5 全局搜索

**POST** `/system/search`

**请求体：**
```json
{
  "query": "星际穿越",
  "types": ["movie", "command"],
  "limit": 10
}
```

**响应：**
```json
{
  "code": 200,
  "data": {
    "results": [
      {
        "type": "movie",
        "title": "星际穿越",
        "subtitle": "2014 · 科幻/冒险",
        "icon": "movie",
        "action": {
          "type": "navigate",
          "path": "/library/movies/tt1375666"
        }
      },
      {
        "type": "command",
        "title": "跳转到下载页面",
        "subtitle": "快捷键: Ctrl+3",
        "icon": "download",
        "action": {
          "type": "navigate",
          "path": "/downloads"
        }
      }
    ]
  }
}
```

---

## 8. WebSocket 实时通信

### 8.1 连接方式

```javascript
const ws = new WebSocket('ws://<nas-ip>:8080/api/v1/ws');

// 连接成功后发送认证
ws.onopen = () => {
  ws.send(JSON.stringify({
    type: 'auth',
    token: 'Bearer <jwt_token>'
  }));
};
```

### 8.2 消息格式

**客户端 -> 服务器：**
```json
{
  "type": "message_type",
  "data": {},
  "id": "uuid"
}
```

**服务器 -> 客户端：**
```json
{
  "type": "message_type",
  "data": {},
  "timestamp": "2024-03-24T10:30:00Z"
}
```

### 8.3 消息类型

#### 认证
```json
{
  "type": "auth",
  "token": "Bearer <jwt_token>"
}
```

#### 订阅事件
```json
{
  "type": "subscribe",
  "events": ["download.progress", "download.complete"]
}
```

#### 取消订阅
```json
{
  "type": "unsubscribe",
  "events": ["download.progress"]
}
```

### 8.4 推送事件

#### 下载进度
```json
{
  "type": "download.progress",
  "data": {
    "task_id": "task_123",
    "movie_title": "沙丘2",
    "progress": 45.5,
    "download_speed": 8500000,
    "eta": 4800,
    "timestamp": "2024-03-24T10:30:00Z"
  }
}
```

#### 下载完成
```json
{
  "type": "download.complete",
  "data": {
    "task_id": "task_123",
    "movie_id": "tt15239678",
    "movie_title": "沙丘2",
    "file_path": "/downloads/movies/Dune.Part.Two.2024.mkv",
    "total_size": 28000000000,
    "completed_at": "2024-03-24T10:30:00Z"
  }
}
```

#### 下载错误
```json
{
  "type": "download.error",
  "data": {
    "task_id": "task_123",
    "movie_title": "沙丘2",
    "error": "tracker连接超时",
    "error_code": "TRACKER_TIMEOUT",
    "timestamp": "2024-03-24T10:30:00Z"
  }
}
```

#### 媒体库更新
```json
{
  "type": "library.updated",
  "data": {
    "movie_id": "tt15239678",
    "movie_title": "沙丘2",
    "action": "added",
    "timestamp": "2024-03-24T10:30:00Z"
  }
}
```

#### 系统通知
```json
{
  "type": "system.notification",
  "data": {
    "level": "info",
    "title": "媒体库扫描完成",
    "message": "共扫描1000个文件，发现5部新影片",
    "actions": [
      {
        "label": "查看",
        "action": "navigate",
        "path": "/library"
      }
    ],
    "timestamp": "2024-03-24T10:30:00Z"
  }
}
```

---

## 9. 错误码参考

### 9.1 通用错误码

| 错误码 | 说明 | HTTP状态 |
|--------|------|----------|
| 400001 | 请求参数错误 | 400 |
| 400002 | JSON解析错误 | 400 |
| 401001 | 未提供认证信息 | 401 |
| 401002 | Token已过期 | 401 |
| 401003 | Token无效 | 401 |
| 403001 | 无权限访问 | 403 |
| 404001 | 资源不存在 | 404 |
| 404002 | 影片不存在 | 404 |
| 404003 | 下载任务不存在 | 404 |
| 409001 | 资源已存在 | 409 |
| 422001 | 业务逻辑错误 | 422 |
| 429001 | 请求过于频繁 | 429 |
| 500001 | 服务器内部错误 | 500 |
| 500002 | AI模型调用失败 | 500 |
| 500003 | 数据库错误 | 500 |
| 503001 | 服务暂时不可用 | 503 |

### 9.2 业务错误码

| 错误码 | 说明 | 场景 |
|--------|------|------|
| 422101 | 影片已存在 | 添加重复影片 |
| 422102 | 无法识别的影片文件 | 刮削失败 |
| 422201 | 下载链接无效 | 添加下载任务 |
| 422202 | 磁盘空间不足 | 创建下载任务 |
| 422203 | 下载器连接失败 | 操作下载任务 |
| 422301 | 播放器不可用 | 启动播放 |
| 422302 | 无可用播放源 | 获取播放源 |
| 422401 | AI模型加载失败 | 对话请求 |
| 422402 | 模型响应超时 | 对话请求 |

---

## 10. 示例代码

### 10.1 登录并获取Token

```python
import requests

BASE_URL = "http://nas.local:8080/api/v1"

# 登录
def login(username, password):
    response = requests.post(f"{BASE_URL}/auth/login", json={
        "username": username,
        "password": password,
        "remember_me": True
    })
    data = response.json()
    if data["code"] == 200:
        return data["data"]["access_token"]
    raise Exception(data["message"])

token = login("admin", "password123")
headers = {"Authorization": f"Bearer {token}"}
```

### 10.2 发送聊天消息

```python
import requests

def chat(message, session_id=None):
    response = requests.post(
        f"{BASE_URL}/chat/message",
        headers=headers,
        json={
            "session_id": session_id,
            "message": message,
            "mode": "auto"
        }
    )
    return response.json()

# 使用示例
result = chat("我想看星际穿越")
print(result["data"]["content"])

# 获取推荐影片
for movie in result["data"]["movies"]:
    print(f"{movie['title']} ({movie['year']}) - ★ {movie['rating']}")
```

### 10.3 WebSocket连接

```javascript
const WebSocket = require('ws');

class MovieAgentClient {
  constructor(url, token) {
    this.ws = new WebSocket(url);
    this.token = token;
    this.messageHandlers = new Map();

    this.ws.on('open', () => {
      // 发送认证
      this.send({
        type: 'auth',
        token: `Bearer ${token}`
      });

      // 订阅下载事件
      this.send({
        type: 'subscribe',
        events: ['download.progress', 'download.complete', 'download.error']
      });
    });

    this.ws.on('message', (data) => {
      const message = JSON.parse(data);
      this.handleMessage(message);
    });
  }

  send(data) {
    this.ws.send(JSON.stringify(data));
  }

  handleMessage(message) {
    switch (message.type) {
      case 'download.progress':
        console.log(`下载进度: ${message.data.movie_title} - ${message.data.progress}%`);
        break;
      case 'download.complete':
        console.log(`下载完成: ${message.data.movie_title}`);
        break;
      case 'download.error':
        console.error(`下载错误: ${message.data.movie_title} - ${message.data.error}`);
        break;
    }
  }
}

// 使用示例
const client = new MovieAgentClient(
  'ws://nas.local:8080/api/v1/ws',
  'your-jwt-token'
);
```

### 10.4 创建下载任务

```python
def create_download(query, movie_id=None):
    response = requests.post(
        f"{BASE_URL}/downloads/tasks",
        headers=headers,
        json={
            "query": query,
            "movie_id": movie_id,
            "auto_select": True,
            "preferences": {
                "min_resolution": "1080p",
                "max_size": 50000000000
            }
        }
    )
    return response.json()

# 使用示例
result = create_download("沙丘2 4K", movie_id="tt15239678")
print(f"任务ID: {result['data']['task_id']}")
print(f"状态: {result['data']['status']}")
```

### 10.5 获取播放链接

```python
def get_play_url(movie_id, priority="quality"):
    response = requests.post(
        f"{BASE_URL}/player/best-source",
        headers=headers,
        json={
            "movie_id": movie_id,
            "preferences": {
                "priority": priority,
                "device": "tv"
            }
        }
    )
    data = response.json()["data"]
    return {
        "recommended": data["recommended"],
        "alternatives": data["alternatives"]
    }

# 使用示例
sources = get_play_url("tt1375666")
print(f"推荐源: {sources['recommended']['source']}")
print(f"播放链接: {sources['recommended']['play_url']}")
```

---

## 11. 版本历史

| 版本 | 日期 | 变更内容 |
|------|------|----------|
| 1.0 | 2026-03-24 | 初始版本，定义完整API规范 |

---

## 12. 附录

### 12.1 标准响应时间

| API类型 | 目标响应时间 | 最大响应时间 |
|---------|-------------|-------------|
| 认证API | <100ms | <500ms |
| 查询API | <200ms | <1s |
| 列表API | <300ms | <2s |
| AI对话API | <2s | <10s |
| 下载操作API | <200ms | <1s |
| WebSocket推送 | <50ms | <100ms |

### 12.2 限流策略

| 接口 | 限流规则 |
|------|----------|
| 认证接口 | 5次/分钟/IP |
| AI对话 | 30次/分钟/用户 |
| 搜索 | 60次/分钟/用户 |
| 下载操作 | 20次/分钟/用户 |
| 其他 | 120次/分钟/用户 |

### 12.3 数据类型定义

```typescript
// TypeScript类型定义参考

interface Movie {
  id: string;
  title: string;
  original_title: string;
  year: number;
  poster?: string;
  backdrop?: string;
  rating: number;
  genres: string[];
  runtime?: number;
  overview?: string;
  local_files: LocalFile[];
  watched: boolean;
  favorite: boolean;
}

interface LocalFile {
  id: number;
  path: string;
  resolution: string;
  video_codec: string;
  audio_codecs: string[];
  hdr?: string;
  size: number;
}

interface DownloadTask {
  id: string;
  movie_id?: string;
  movie_title: string;
  status: 'pending' | 'downloading' | 'completed' | 'error' | 'paused';
  progress: number;
  download_speed: number;
  eta?: number;
}

interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  type?: string;
  movies?: Movie[];
  suggested_actions?: Action[];
  created_at: string;
}

interface Action {
  type: string;
  label: string;
  params: Record<string, any>;
}
```

---

*本文档为API开发规范，后端实现需严格遵循。前端调用请参考对应的SDK或示例代码。*
