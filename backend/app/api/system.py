"""
System API Routes - System status and configuration
"""
import time
from datetime import datetime
from typing import Dict, Any

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.api.auth import get_current_active_user
from app.core.config import settings
from app.schemas.schemas import ResponseBase, SystemStatusResponse, SystemConfigResponse

router = APIRouter(prefix="/system", tags=["System"])

# Store server start time
START_TIME = time.time()


@router.get("/status", response_model=ResponseBase)
async def get_system_status(
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get system status and health information"""

    import psutil

    # Calculate uptime
    uptime = int(time.time() - START_TIME)

    # Get system resources
    cpu_percent = psutil.cpu_percent(interval=0.1)
    memory = psutil.virtual_memory()

    # Check disk space for movie paths
    disk_info = {}
    try:
        disk = psutil.disk_usage(settings.MOVIE_PATHS[0])
        disk_info = {
            "path": settings.MOVIE_PATHS[0],
            "total": disk.total,
            "used": disk.used,
            "free": disk.free,
            "percent": disk.percent
        }
    except Exception:
        pass

    return ResponseBase(
        data={
            "version": settings.APP_VERSION,
            "build_time": datetime.utcnow().isoformat(),
            "uptime": uptime,
            "status": "healthy",
            "components": {
                "api": "healthy",
                "database": "healthy",
                "ai_model": "healthy" if settings.AI_DEPLOYMENT_MODE == "cloud" or settings.LOCAL_MODEL_PATH else "disabled",
                "download_client": "healthy" if settings.QBITTORRENT_URL else "disconnected",
                "media_server": {
                    "jellyfin": "connected" if settings.JELLYFIN_URL else "disconnected",
                    "plex": "connected" if settings.PLEX_URL else "disconnected"
                }
            },
            "resources": {
                "cpu_percent": cpu_percent,
                "memory": {
                    "total": memory.total,
                    "used": memory.used,
                    "percent": memory.percent
                },
                "disk": disk_info
            }
        }
    )


@router.get("/config", response_model=ResponseBase)
async def get_system_config(
    current_user = Depends(get_current_active_user)
):
    """Get system configuration"""

    return ResponseBase(
        data={
            "general": {
                "language": "zh-CN",
                "theme": "dark",
                "timezone": "Asia/Shanghai"
            },
            "library": {
                "scan_interval": 3600,
                "auto_scan_on_start": True,
                "movie_paths": settings.MOVIE_PATHS,
                "tv_paths": settings.TV_PATHS
            },
            "ai": {
                "deployment_mode": settings.AI_DEPLOYMENT_MODE,
                "local_model": settings.LOCAL_MODEL_PATH,
                "cloud_provider": "openrouter" if settings.OPENROUTER_API_KEY else None,
                "cloud_model": "qwen2.5-72b"
            },
            "download": {
                "default_save_path": "/downloads",
                "auto_start_download": True,
                "auto_import": True,
                "bandwidth_limit": 0
            },
            "notification": {
                "enabled": True,
                "channels": [],
                "events": ["download_complete", "import_complete"]
            }
        }
    )


@router.put("/config", response_model=ResponseBase)
async def update_system_config(
    config: dict,
    current_user = Depends(get_current_active_user)
):
    """Update system configuration"""

    # TODO: Validate and update configuration
    # TODO: Persist configuration changes

    return ResponseBase(message="Configuration updated")


@router.get("/logs", response_model=ResponseBase)
async def get_system_logs(
    level: str = "info",
    module: str = None,
    start_time: str = None,
    end_time: str = None,
    limit: int = 100,
    current_user = Depends(get_current_active_user)
):
    """Get system logs"""

    # TODO: Implement log retrieval from database or file

    return ResponseBase(
        data={
            "logs": [
                {
                    "timestamp": datetime.utcnow().isoformat(),
                    "level": "info",
                    "module": "system",
                    "message": "System started",
                    "context": {}
                }
            ]
        }
    )


@router.post("/search", response_model=ResponseBase)
async def global_search(
    query: dict,
    current_user = Depends(get_current_active_user)
):
    """Global search across movies, commands, etc."""

    search_query = query.get("query", "")
    types = query.get("types", ["movie"])
    limit = query.get("limit", 10)

    results = []

    # TODO: Implement actual search
    # For now, return mock results
    if "movie" in types:
        results.append({
            "type": "movie",
            "title": f"Search result for: {search_query}",
            "subtitle": "Movie",
            "icon": "movie",
            "action": {
                "type": "navigate",
                "path": "/library"
            }
        })

    if "command" in types:
        results.append({
            "type": "command",
            "title": "跳转到下载页面",
            "subtitle": "快捷键: Ctrl+3",
            "icon": "download",
            "action": {
                "type": "navigate",
                "path": "/downloads"
            }
        })

    return ResponseBase(data={"results": results[:limit]})
