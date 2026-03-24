"""
Pydantic Schemas for API Request/Response
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


# Common
class PaginationParams(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class PaginationResponse(BaseModel):
    page: int
    page_size: int
    total: int
    total_pages: int


class ResponseBase(BaseModel):
    code: int = 200
    message: str = "success"
    request_id: Optional[str] = None


# User
class UserBase(BaseModel):
    username: str
    nickname: Optional[str] = None
    avatar: Optional[str] = None


class UserCreate(UserBase):
    password: str
    email: Optional[str] = None


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str
    preferences: Dict[str, Any]
    created_at: datetime


class UserPreferences(BaseModel):
    language: str = "zh-CN"
    theme: str = "dark"
    chat_style: str = "default"


# Auth
class LoginRequest(BaseModel):
    username: str
    password: str
    remember_me: bool = False


class LoginResponse(ResponseBase):
    data: Dict[str, Any]


# Movie
class LocalFileSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    path: str
    file_name: Optional[str]
    file_size: Optional[int]
    resolution: Optional[str]
    video_codec: Optional[str]
    audio_codecs: List[str]
    hdr_format: Optional[str]


class MovieBase(BaseModel):
    id: str
    title: str
    original_title: Optional[str]
    year: Optional[int]
    poster: Optional[str]
    backdrop: Optional[str]
    rating: Optional[float]
    genres: List[str]
    runtime: Optional[int]
    overview: Optional[str]


class MovieListItem(MovieBase):
    model_config = ConfigDict(from_attributes=True)

    local_files: List[LocalFileSchema] = []
    watched: bool = False
    favorite: bool = False


class MovieDetail(MovieListItem):
    directors: List[Dict[str, Any]] = []
    cast: List[Dict[str, Any]] = []
    streaming_availability: List[Dict[str, Any]] = []
    recommendations: List[MovieBase] = []
    watchlist: bool = False
    user_rating: Optional[float] = None
    user_review: Optional[str] = None


class MovieListResponse(ResponseBase):
    data: List[MovieListItem]
    pagination: PaginationResponse


class MovieSearchRequest(BaseModel):
    query: str
    search_in: List[str] = ["title", "original_title"]
    filters: Optional[Dict[str, Any]] = None
    page: int = 1
    page_size: int = 20


# Download
class DownloadTaskSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    movie_id: Optional[str]
    movie_title: str
    poster: Optional[str]
    type: str
    status: str
    progress: float
    downloaded_size: int
    total_size: Optional[int]
    download_speed: int
    upload_speed: int
    eta: Optional[int]
    seeds: int
    peers: int
    source: Dict[str, Any]
    downloader: Optional[str]
    started_at: Optional[datetime]
    created_at: datetime


class DownloadTaskListResponse(ResponseBase):
    data: Dict[str, Any]
    pagination: PaginationResponse


class CreateDownloadRequest(BaseModel):
    query: str
    movie_id: Optional[str] = None
    auto_select: bool = True
    preferences: Optional[Dict[str, Any]] = None
    save_path: Optional[str] = None
    priority: int = 1
    start_paused: bool = False


class DownloadSourceSchema(BaseModel):
    id: str
    title: str
    size: int
    seeds: int
    peers: int
    download_url: str
    indexer: str
    category: str
    publish_date: datetime
    resolution: Optional[str]
    hdr: Optional[str]
    audio: List[str]
    health_score: int


class SearchDownloadRequest(BaseModel):
    query: str
    movie_id: Optional[str] = None
    indexers: Optional[List[str]] = None
    category: str = "movie"
    timeout: int = 30


# Chat
class ChatMessageSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    role: str
    content: str
    type: Optional[str]
    movies: Optional[List[MovieListItem]]
    suggested_actions: Optional[List[Dict[str, Any]]]
    created_at: datetime


class SendMessageRequest(BaseModel):
    session_id: Optional[str] = None
    message: str
    mode: str = "auto"  # auto/local/cloud
    context: Optional[Dict[str, Any]] = None
    attachments: Optional[List[Dict[str, Any]]] = None


class ChatResponse(ResponseBase):
    data: Dict[str, Any]


class SessionListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    last_message: Optional[str]
    last_message_time: Optional[datetime]
    message_count: int
    created_at: datetime


# Player
class PlayPreferences(BaseModel):
    priority: str = "quality"  # quality/convenience/cost
    preferred_resolution: Optional[str] = None
    preferred_hdr: Optional[List[str]] = None
    device: str = "web"


class PlaySourceSchema(BaseModel):
    type: str  # local/streaming
    source: Optional[str]
    movie_id: str
    file_id: Optional[int]
    reason: str
    quality: Dict[str, Any]
    play_url: str


class BestSourceRequest(BaseModel):
    movie_id: str
    preferences: PlayPreferences


class BestSourceResponse(ResponseBase):
    data: Dict[str, Any]


class PlayRequest(BaseModel):
    movie_id: str
    source_type: str
    source: Optional[str]
    file_id: Optional[int]
    player_type: str = "external"
    device_id: Optional[str] = None


# System
class SystemStatus(BaseModel):
    version: str
    build_time: str
    uptime: int
    status: str
    components: Dict[str, Any]
    resources: Dict[str, Any]


class SystemStatusResponse(ResponseBase):
    data: SystemStatus


class SystemConfigSchema(BaseModel):
    general: Dict[str, Any]
    library: Dict[str, Any]
    ai: Dict[str, Any]
    download: Dict[str, Any]
    notification: Dict[str, Any]


class SystemConfigResponse(ResponseBase):
    data: SystemConfigSchema


# Scan
class ScanRequest(BaseModel):
    paths: Optional[List[str]] = None
    mode: str = "incremental"
    force_metadata_refresh: bool = False


class ScanStatusSchema(BaseModel):
    task_id: str
    status: str
    progress: float
    current_file: Optional[str]
    scanned_files: int
    total_files: int
    new_movies: int
    updated_movies: int
    estimated_completion: Optional[datetime]


class ScanStatusResponse(ResponseBase):
    data: ScanStatusSchema


# WebSocket
class WebSocketMessage(BaseModel):
    type: str
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
