"""
Library API Routes - Media library management
"""
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func, or_, and_

from app.db.database import get_db
from app.models.models import Movie, LocalFile, ScanTask
from app.api.auth import get_current_active_user
from app.schemas.schemas import (
    ResponseBase, MovieListItem, MovieDetail,
    MovieSearchRequest, ScanRequest, ScanStatusResponse,
    ScanStatusSchema
)

router = APIRouter(prefix="/library", tags=["Library"])


@router.get("/movies", response_model=ResponseBase)
async def get_movies(
    page: int = 1,
    page_size: int = 20,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    genre: Optional[str] = None,
    year: Optional[int] = None,
    min_rating: Optional[float] = None,
    has_local: Optional[bool] = None,
    keyword: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get list of movies with filtering and pagination"""

    # Build query
    query = select(Movie)

    # Apply filters
    if genre:
        query = query.where(Movie.genres.contains([genre]))

    if year:
        query = query.where(Movie.year == year)

    if min_rating:
        query = query.where(Movie.rating >= min_rating)

    if keyword:
        search_filter = or_(
            Movie.title.ilike(f"%{keyword}%"),
            Movie.original_title.ilike(f"%{keyword}%")
        )
        query = query.where(search_filter)

    # Get total count
    count_result = await db.execute(select(func.count(Movie.id)).select_from(query.subquery()))
    total = count_result.scalar()

    # Apply sorting
    sort_column = getattr(Movie, sort_by, Movie.created_at)
    if sort_order == "desc":
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(sort_column)

    # Apply pagination
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)

    result = await db.execute(query)
    movies = result.scalars().all()

    movie_list = []
    for movie in movies:
        local_files = []
        for f in movie.local_files:
            local_files.append({
                "id": f.id,
                "path": f.file_path,
                "file_name": f.file_name,
                "file_size": f.file_size,
                "resolution": f.resolution,
                "video_codec": f.video_codec,
                "audio_codecs": f.audio_codecs or [],
                "hdr_format": f.hdr_format
            })

        movie_list.append({
            "id": movie.id,
            "title": movie.title,
            "original_title": movie.original_title,
            "year": movie.year,
            "poster": movie.poster_path,
            "backdrop": movie.backdrop_path,
            "rating": movie.rating,
            "genres": movie.genres or [],
            "runtime": movie.runtime,
            "overview": movie.overview,
            "local_files": local_files,
            "watched": False,  # TODO: Implement watch status
            "favorite": False  # TODO: Implement favorites
        })

    return ResponseBase(
        data={"movies": movie_list},
        pagination={
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    )


@router.get("/movies/{movie_id}", response_model=ResponseBase)
async def get_movie_detail(
    movie_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get detailed information about a specific movie"""

    result = await db.execute(
        select(Movie).where(Movie.id == movie_id)
    )
    movie = result.scalar_one_or_none()

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    local_files = []
    for f in movie.local_files:
        local_files.append({
            "id": f.id,
            "path": f.file_path,
            "file_name": f.file_name,
            "file_size": f.file_size,
            "resolution": f.resolution,
            "video_codec": f.video_codec,
            "audio_codecs": f.audio_codecs or [],
            "hdr_format": f.hdr_format
        })

    return ResponseBase(
        data={
            "id": movie.id,
            "title": movie.title,
            "original_title": movie.original_title,
            "year": movie.year,
            "poster": movie.poster_path,
            "backdrop": movie.backdrop_path,
            "rating": movie.rating,
            "genres": movie.genres or [],
            "runtime": movie.runtime,
            "overview": movie.overview,
            "directors": movie.directors or [],
            "cast": movie.cast or [],
            "local_files": local_files,
            "streaming_availability": [],  # TODO: Implement streaming availability
            "recommendations": [],  # TODO: Implement recommendations
            "watched": False,
            "favorite": False,
            "watchlist": False,
            "user_rating": None,
            "user_review": None
        }
    )


@router.patch("/movies/{movie_id}", response_model=ResponseBase)
async def update_movie(
    movie_id: str,
    updates: dict,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update movie information (watched, favorite, rating, etc.)"""

    result = await db.execute(
        select(Movie).where(Movie.id == movie_id)
    )
    movie = result.scalar_one_or_none()

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    # TODO: Implement user-specific updates (watchlist, ratings)

    return ResponseBase(message="Movie updated successfully")


@router.post("/search", response_model=ResponseBase)
async def search_movies(
    request: MovieSearchRequest,
    db: AsyncSession = Depends(get_db)
):
    """Search movies with advanced filters"""

    # Build search query
    query = select(Movie)

    # Search in specified fields
    search_conditions = []
    search_term = f"%{request.query}%"

    if "title" in request.search_in:
        search_conditions.append(Movie.title.ilike(search_term))
    if "original_title" in request.search_in:
        search_conditions.append(Movie.original_title.ilike(search_term))

    if search_conditions:
        query = query.where(or_(*search_conditions))

    # Apply additional filters
    if request.filters:
        if "year_from" in request.filters:
            query = query.where(Movie.year >= request.filters["year_from"])
        if "year_to" in request.filters:
            query = query.where(Movie.year <= request.filters["year_to"])
        if "genres" in request.filters:
            for genre in request.filters["genres"]:
                query = query.where(Movie.genres.contains([genre]))
        if "min_rating" in request.filters:
            query = query.where(Movie.rating >= request.filters["min_rating"])

    # Get total count
    count_result = await db.execute(select(func.count(Movie.id)).select_from(query.subquery()))
    total = count_result.scalar()

    # Apply pagination
    offset = (request.page - 1) * request.page_size
    query = query.offset(offset).limit(request.page_size)

    result = await db.execute(query)
    movies = result.scalars().all()

    movie_list = []
    for movie in movies:
        movie_list.append({
            "id": movie.id,
            "title": movie.title,
            "original_title": movie.original_title,
            "year": movie.year,
            "poster": movie.poster_path,
            "rating": movie.rating,
            "genres": movie.genres or [],
            "local_files": [{"resolution": f.resolution} for f in movie.local_files]
        })

    return ResponseBase(
        data={
            "movies": movie_list,
            "total": total,
            "search_time_ms": 0  # TODO: Add timing
        },
        pagination={
            "page": request.page,
            "page_size": request.page_size,
            "total": total,
            "total_pages": (total + request.page_size - 1) // request.page_size
        }
    )


@router.post("/scan", response_model=ResponseBase)
async def start_scan(
    request: ScanRequest,
    background_tasks: BackgroundTasks,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Start a media library scan"""

    import uuid
    task_id = str(uuid.uuid4())

    scan_task = ScanTask(
        task_id=task_id,
        status="running",
        mode=request.mode,
        paths=request.paths or [],
        progress=0.0,
        scanned_files=0,
        total_files=0,
        new_movies=0,
        updated_movies=0
    )

    db.add(scan_task)
    await db.commit()

    # Start scan in background
    # TODO: Implement actual scan logic

    return ResponseBase(
        code=202,
        message="Scan task started",
        data={
            "task_id": task_id,
            "status": "running",
            "started_at": scan_task.started_at.isoformat() if scan_task.started_at else None
        }
    )


@router.get("/scan/{task_id}", response_model=ResponseBase)
async def get_scan_status(
    task_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get scan task status"""

    result = await db.execute(
        select(ScanTask).where(ScanTask.task_id == task_id)
    )
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(status_code=404, detail="Scan task not found")

    return ResponseBase(
        data={
            "task_id": task.task_id,
            "status": task.status,
            "progress": task.progress,
            "current_file": task.current_file,
            "scanned_files": task.scanned_files,
            "total_files": task.total_files,
            "new_movies": task.new_movies,
            "updated_movies": task.updated_movies,
            "started_at": task.started_at.isoformat() if task.started_at else None,
            "estimated_completion": None  # TODO: Calculate ETA
        }
    )
