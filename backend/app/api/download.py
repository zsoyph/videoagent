"""
Download API Routes - Download management
"""
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func

from app.db.database import get_db
from app.models.models import DownloadTask
from app.api.auth import get_current_active_user
from app.schemas.schemas import (
    ResponseBase, DownloadTaskSchema, CreateDownloadRequest,
    SearchDownloadRequest, DownloadSourceSchema
)

router = APIRouter(prefix="/downloads", tags=["Downloads"])


@router.get("/tasks", response_model=ResponseBase)
async def get_download_tasks(
    status: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get list of download tasks"""

    query = select(DownloadTask)

    if status:
        query = query.where(DownloadTask.status == status)

    # Get summary stats
    summary_result = await db.execute(
        select(
            func.count(DownloadTask.id).filter(DownloadTask.status == "downloading"),
            func.count(DownloadTask.id).filter(DownloadTask.status == "pending"),
            func.count(DownloadTask.id).filter(DownloadTask.status == "completed"),
            func.count(DownloadTask.id).filter(DownloadTask.status == "error"),
            func.sum(DownloadTask.download_speed).filter(DownloadTask.status == "downloading"),
            func.sum(DownloadTask.upload_speed).filter(DownloadTask.status == "downloading"),
        )
    )
    active_count, queued_count, completed_count, error_count, total_down, total_up = summary_result.first()

    # Get total count for pagination
    count_result = await db.execute(select(func.count(DownloadTask.id)).select_from(query.subquery()))
    total = count_result.scalar()

    # Apply pagination
    offset = (page - 1) * page_size
    query = query.order_by(desc(DownloadTask.created_at)).offset(offset).limit(page_size)

    result = await db.execute(query)
    tasks = result.scalars().all()

    task_list = []
    for task in tasks:
        task_list.append({
            "id": f"task_{task.id}",
            "movie_id": task.movie_id,
            "movie_title": task.title,
            "type": task.download_type,
            "status": task.status,
            "progress": task.progress,
            "downloaded_size": task.downloaded_size,
            "total_size": task.total_size,
            "download_speed": task.download_speed,
            "upload_speed": task.upload_speed,
            "eta": task.eta,
            "seeds": task.seeds,
            "peers": task.peers,
            "source": {
                "name": task.source_name,
                "type": "pt" if task.source_name else "public"
            },
            "downloader": task.downloader,
            "started_at": task.started_at.isoformat() if task.started_at else None,
            "created_at": task.created_at.isoformat() if task.created_at else None
        })

    return ResponseBase(
        data={
            "tasks": task_list,
            "summary": {
                "total_speed_down": total_down or 0,
                "total_speed_up": total_up or 0,
                "active_count": active_count or 0,
                "queued_count": queued_count or 0,
                "completed_count": completed_count or 0,
                "error_count": error_count or 0
            }
        },
        pagination={
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    )


@router.post("/tasks", response_model=ResponseBase)
async def create_download_task(
    request: CreateDownloadRequest,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new download task"""

    # TODO: Search for sources if auto_select is True
    # TODO: Add task to download client

    task = DownloadTask(
        movie_id=request.movie_id,
        title=request.query,
        status="pending",
        progress=0.0,
        save_path=request.save_path,
        metadata={
            "preferences": request.preferences,
            "auto_select": request.auto_select
        }
    )

    db.add(task)
    await db.commit()
    await db.refresh(task)

    return ResponseBase(
        code=201,
        message="Download task created",
        data={
            "task_id": f"task_{task.id}",
            "status": task.status,
            "selected_source": None,  # TODO: Return selected source
            "created_at": task.created_at.isoformat() if task.created_at else None
        }
    )


@router.post("/search", response_model=ResponseBase)
async def search_download_sources(
    request: SearchDownloadRequest,
    current_user = Depends(get_current_active_user)
):
    """Search for download sources"""

    # TODO: Implement search via Jackett/Prowlarr

    return ResponseBase(
        data={
            "search_id": "search_123",
            "status": "completed",
            "results": [],
            "total_results": 0,
            "search_time_ms": 0
        }
    )


@router.post("/tasks/{task_id}/control", response_model=ResponseBase)
async def control_download_task(
    task_id: str,
    action: dict,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Control a download task (pause, resume, stop, etc.)"""

    # Extract actual task ID
    actual_id = int(task_id.replace("task_", ""))

    result = await db.execute(
        select(DownloadTask).where(DownloadTask.id == actual_id)
    )
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    action_type = action.get("action")
    previous_status = task.status

    # Update task status based on action
    if action_type == "pause":
        task.status = "paused"
    elif action_type == "resume":
        task.status = "downloading"
    elif action_type in ["remove", "remove_and_delete"]:
        await db.delete(task)
        await db.commit()
        return ResponseBase(
            message="Task removed",
            data={
                "task_id": task_id,
                "action": action_type
            }
        )

    await db.commit()

    return ResponseBase(
        message="Operation successful",
        data={
            "task_id": task_id,
            "action": action_type,
            "previous_status": previous_status,
            "current_status": task.status
        }
    )


@router.patch("/tasks/{task_id}/priority", response_model=ResponseBase)
async def update_task_priority(
    task_id: str,
    priority: dict,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update download task priority"""

    actual_id = int(task_id.replace("task_", ""))

    result = await db.execute(
        select(DownloadTask).where(DownloadTask.id == actual_id)
    )
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # TODO: Update priority in download client

    return ResponseBase(message="Priority updated")


@router.get("/status", response_model=ResponseBase)
async def get_downloader_status(
    current_user = Depends(get_current_active_user)
):
    """Get download client status"""

    # TODO: Get actual status from download clients

    return ResponseBase(
        data={
            "downloaders": [
                {
                    "name": "qbittorrent",
                    "type": "qbittorrent",
                    "version": "4.6.0",
                    "status": "connected",
                    "global_speed_down": 0,
                    "global_speed_up": 0,
                    "active_downloads": 0,
                    "active_uploads": 0,
                    "queueing_enabled": True,
                    "max_active_downloads": 5
                }
            ]
        }
    )
