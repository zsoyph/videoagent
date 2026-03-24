"""
Database Models for NAS Movie Agent
"""
from datetime import datetime
from typing import Optional, List
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey,
    JSON, ARRAY, BigInteger, Index, UniqueConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=True)
    hashed_password = Column(String(255), nullable=False)
    nickname = Column(String(100), nullable=True)
    avatar = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    preferences = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    conversations = relationship("Conversation", back_populates="user")
    watchlist = relationship("Watchlist", back_populates="user")


class Movie(Base):
    __tablename__ = "movies"

    id = Column(String(32), primary_key=True, index=True)  # TMDB ID
    title = Column(String(255), nullable=False, index=True)
    original_title = Column(String(255), nullable=True)
    year = Column(Integer, nullable=True, index=True)
    tmdb_data = Column(JSON, default=dict)
    rating = Column(Float, nullable=True)
    genres = Column(ARRAY(String), default=list)
    poster_path = Column(String(500), nullable=True)
    backdrop_path = Column(String(500), nullable=True)
    overview = Column(Text, nullable=True)
    runtime = Column(Integer, nullable=True)
    directors = Column(ARRAY(String), default=list)
    cast = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    local_files = relationship("LocalFile", back_populates="movie")
    download_tasks = relationship("DownloadTask", back_populates="movie")

    __table_args__ = (
        Index('idx_movie_title_year', 'title', 'year'),
    )


class LocalFile(Base):
    __tablename__ = "local_files"

    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(String(32), ForeignKey("movies.id"), nullable=True)
    file_path = Column(Text, nullable=False)
    file_name = Column(String(500), nullable=True)
    file_size = Column(BigInteger, nullable=True)
    resolution = Column(String(20), nullable=True)  # 4K/1080p/720p
    video_codec = Column(String(50), nullable=True)
    audio_codecs = Column(ARRAY(String), default=list)
    hdr_format = Column(String(50), nullable=True)
    bitrate = Column(Integer, nullable=True)
    file_type = Column(String(20), default="movie")  # movie/tv
    last_scanned = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    movie = relationship("Movie", back_populates="local_files")


class DownloadTask(Base):
    __tablename__ = "download_tasks"

    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(String(32), ForeignKey("movies.id"), nullable=True)
    title = Column(String(255), nullable=False)
    source_name = Column(String(100), nullable=True)
    source_url = Column(Text, nullable=True)
    download_type = Column(String(20), default="torrent")  # torrent/magnet/http
    status = Column(String(20), default="pending")  # pending/downloading/completed/paused/error
    progress = Column(Float, default=0.0)
    downloaded_size = Column(BigInteger, default=0)
    total_size = Column(BigInteger, nullable=True)
    download_speed = Column(BigInteger, default=0)
    upload_speed = Column(BigInteger, default=0)
    eta = Column(Integer, nullable=True)  # seconds
    seeds = Column(Integer, default=0)
    peers = Column(Integer, default=0)
    save_path = Column(Text, nullable=True)
    downloader = Column(String(50), nullable=True)  # qbittorrent/transmission/aria2
    external_id = Column(String(100), nullable=True)  # ID in downloader
    error_message = Column(Text, nullable=True)
    metadata = Column(JSON, default=dict)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    movie = relationship("Movie", back_populates="download_tasks")


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    session_id = Column(String(64), unique=True, index=True, nullable=False)
    title = Column(String(255), nullable=True)
    message_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", order_by="Message.created_at")


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    role = Column(String(20), nullable=False)  # user/assistant/system
    content = Column(Text, nullable=False)
    message_type = Column(String(50), default="text")  # text/movie_list/play_options/etc
    metadata = Column(JSON, default=dict)  # Additional data like movies, actions, etc.
    intent = Column(String(50), nullable=True)
    confidence = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    conversation = relationship("Conversation", back_populates="messages")


class Watchlist(Base):
    __tablename__ = "watchlist"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    movie_id = Column(String(32), ForeignKey("movies.id"), nullable=False)
    status = Column(String(20), default="planned")  # planned/watching/completed
    user_rating = Column(Float, nullable=True)
    user_review = Column(Text, nullable=True)
    watched_at = Column(DateTime(timezone=True), nullable=True)
    favorite = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="watchlist")
    movie = relationship("Movie")


class SystemConfig(Base):
    __tablename__ = "system_config"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, index=True, nullable=False)
    value = Column(JSON, nullable=False)
    description = Column(Text, nullable=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class ScanTask(Base):
    __tablename__ = "scan_tasks"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String(64), unique=True, index=True, nullable=False)
    status = Column(String(20), default="running")  # running/completed/failed
    mode = Column(String(20), default="incremental")  # full/incremental
    paths = Column(ARRAY(String), default=list)
    progress = Column(Float, default=0.0)
    current_file = Column(Text, nullable=True)
    scanned_files = Column(Integer, default=0)
    total_files = Column(Integer, default=0)
    new_movies = Column(Integer, default=0)
    updated_movies = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
