"""
Player API Routes - Playback control
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.database import get_db
from app.models.models import Movie, LocalFile
from app.api.auth import get_current_active_user
from app.core.config import settings
from app.schemas.schemas import ResponseBase, BestSourceRequest, PlayRequest

router = APIRouter(prefix="/player", tags=["Player"])


@router.post("/best-source", response_model=ResponseBase)
async def get_best_play_source(
    request: BestSourceRequest,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get the best playback source for a movie"""

    result = await db.execute(
        select(Movie).where(Movie.id == request.movie_id)
    )
    movie = result.scalar_one_or_none()

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    alternatives = []

    # Check local files
    local_files = movie.local_files
    if local_files:
        best_local = local_files[0]  # TODO: Implement quality scoring

        alternatives.append({
            "type": "local",
            "source": "jellyfin",
            "movie_id": movie.id,
            "file_id": best_local.id,
            "reason": "本地4K HDR版本，画质最佳",
            "quality": {
                "resolution": "3840x2160" if best_local.resolution == "4K" else "1920x1080",
                "hdr": best_local.hdr_format,
                "video_codec": best_local.video_codec,
                "audio": best_local.audio_codecs or []
            },
            "play_url": f"{settings.JELLYFIN_URL}/web/index.html#!/details?id={movie.id}" if settings.JELLYFIN_URL else None,
            "direct_stream_url": None  # TODO: Generate direct stream URL
        })

    # Check streaming availability (mock)
    alternatives.append({
        "type": "streaming",
        "platform": "netflix",
        "name": "Netflix",
        "quality": "4K",
        "hdr": "Dolby Vision",
        "url": f"https://www.netflix.com/title/{movie.id}",
        "requires_subscription": True
    })

    # Determine recommended source based on preferences
    recommended = alternatives[0] if alternatives else None

    return ResponseBase(
        data={
            "recommended": recommended,
            "alternatives": alternatives[1:] if len(alternatives) > 1 else []
        }
    )


@router.post("/play", response_model=ResponseBase)
async def start_playback(
    request: PlayRequest,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Start playback on selected source"""

    # TODO: Implement actual playback control
    # This could involve:
    # - Calling Jellyfin/Plex API
    # - Sending DLNA commands
    # - Opening streaming service URLs

    return ResponseBase(
        message="Playback started",
        data={
            "session_id": f"play_{request.movie_id}",
            "status": "playing",
            "player": request.source,
            "play_url": None,  # TODO: Generate actual play URL
            "started_at": None
        }
    )


@router.get("/devices", response_model=ResponseBase)
async def get_playback_devices(
    current_user = Depends(get_current_active_user)
):
    """Get list of available playback devices"""

    # TODO: Discover DLNA, AirPlay, Chromecast devices
    # For now, return mock devices

    return ResponseBase(
        data={
            "devices": [
                {
                    "id": "living_room_tv",
                    "name": "客厅电视",
                    "type": "dlna",
                    "icon": "tv",
                    "available": True,
                    "last_seen": None
                },
                {
                    "id": "bedroom_appletv",
                    "name": "卧室 Apple TV",
                    "type": "airplay",
                    "icon": "appletv",
                    "available": True
                }
            ]
        }
    )
