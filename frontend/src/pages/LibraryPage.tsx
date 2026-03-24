import React, { useEffect, useState } from 'react';
import {
  Search, Filter, Grid, List, RefreshCw, Film,
  Play, Download, Info, Heart, Check
} from 'lucide-react';
import { useLibraryStore } from '@/stores';
import { libraryApi } from '@/services/api';
import type { Movie } from '@/types';

const MovieCard: React.FC<{ movie: Movie }> = ({ movie }) => {
  return (
    <div className="group relative bg-dark-tertiary rounded-xl overflow-hidden hover:scale-[1.02] transition-all duration-200 hover:shadow-lg">
      {/* Poster */}
      <div className="relative aspect-[2/3] bg-dark-elevated">
        {movie.poster ? (
          <img
            src={movie.poster}
            alt={movie.title}
            className="w-full h-full object-cover"
            loading="lazy"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-gray-500">
            <Film className="w-16 h-16" />
          </div>
        )}

        {/* Overlays */}
        <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />

        {/* Badges */}
        <div className="absolute top-2 left-2 flex flex-col gap-1">
          {movie.local_files?.some(f => f.resolution === '4K') && (
            <span className="px-2 py-0.5 bg-green-500/80 text-white text-xs rounded">
              4K
            </span>
          )}
          {movie.local_files?.some(f => f.hdr_format) && (
            <span className="px-2 py-0.5 bg-blue-500/80 text-white text-xs rounded">
              HDR
            </span>
          )}
        </div>

        {/* Action buttons */}
        <div className="absolute bottom-2 left-2 right-2 flex gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
          <button className="flex-1 py-2 bg-primary-600 hover:bg-primary-500 text-white text-sm rounded-lg flex items-center justify-center gap-1">
            <Play className="w-4 h-4" /> 播放
          </button>
          <button className="p-2 bg-dark-elevated/80 hover:bg-dark-elevated text-white rounded-lg">
            <Info className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Info */}
      <div className="p-3">
        <h3 className="font-medium text-white truncate">{movie.title}</h3>
        <div className="flex items-center gap-2 text-sm text-gray-400 mt-1">
          <span>★ {movie.rating || 'N/A'}</span>
          <span>·</span>
          <span>{movie.year || 'N/A'}</span>
        </div>
        <div className="flex flex-wrap gap-1 mt-2">
          {movie.genres?.slice(0, 2).map((genre) => (
            <span
              key={genre}
              className="px-2 py-0.5 bg-white/5 text-gray-400 text-xs rounded-full"
            >
              {genre}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
};

export const LibraryPage: React.FC = () => {
  const movies = useLibraryStore((state) => state.movies);
  const total = useLibraryStore((state) => state.total);
  const isLoading = useLibraryStore((state) => state.isLoading);
  const page = useLibraryStore((state) => state.page);
  const pageSize = useLibraryStore((state) => state.pageSize);
  const setMovies = useLibraryStore((state) => state.setMovies);
  const setLoading = useLibraryStore((state) => state.setLoading);

  const [searchQuery, setSearchQuery] = useState('');
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');

  useEffect(() => {
    loadMovies();
  }, [page]);

  const loadMovies = async () => {
    setLoading(true);
    try {
      const response = await libraryApi.getMovies({
        page,
        page_size: pageSize,
        keyword: searchQuery || undefined,
      });
      setMovies(response.data.data.movies, response.data.pagination?.total || 0);
    } catch (error) {
      console.error('Failed to load movies:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    loadMovies();
  };

  const handleScan = async () => {
    try {
      await libraryApi.startScan();
      alert('扫描任务已启动');
    } catch (error) {
      console.error('Failed to start scan:', error);
    }
  };

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="p-4 border-b border-white/5 bg-dark-secondary">
        <div className="flex items-center justify-between mb-4">
          <h1 className="text-xl font-semibold text-white">媒体库</h1>
          <div className="flex items-center gap-2">
            <button
              onClick={handleScan}
              className="p-2 bg-dark-tertiary hover:bg-dark-elevated text-gray-300 rounded-lg transition-colors"
              title="刷新媒体库"
            >
              <RefreshCw className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Filters */}
        <div className="flex flex-wrap items-center gap-3">
          <form onSubmit={handleSearch} className="flex-1 max-w-md">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="搜索影片..."
                className="w-full pl-10 pr-4 py-2 bg-dark-tertiary border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-primary-500"
              />
            </div>
          </form>

          <div className="flex items-center gap-2">
            <button className="flex items-center gap-1.5 px-3 py-2 bg-dark-tertiary hover:bg-dark-elevated text-gray-300 text-sm rounded-lg transition-colors">
              <Filter className="w-4 h-4" /> 筛选
            </button>

            <div className="flex items-center bg-dark-tertiary rounded-lg p-0.5">
              <button
                onClick={() => setViewMode('grid')}
                className={`p-1.5 rounded ${viewMode === 'grid' ? 'bg-primary-600 text-white' : 'text-gray-400'}`}
              >
                <Grid className="w-4 h-4" />
              </button>
              <button
                onClick={() => setViewMode('list')}
                className={`p-1.5 rounded ${viewMode === 'list' ? 'bg-primary-600 text-white' : 'text-gray-400'}`}
              >
                <List className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>

        {/* Stats */}
        <div className="mt-3 text-sm text-gray-400">
          共 {total} 部影片
        </div>
      </div>

      {/* Movie Grid */}
      <div className="flex-1 overflow-y-auto p-4">
        {isLoading ? (
          <div className="flex items-center justify-center h-full">
            <RefreshCw className="w-8 h-8 animate-spin text-primary-500" />
          </div>
        ) : (
          <div className={`grid gap-4 ${
            viewMode === 'grid'
              ? 'grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6'
              : 'grid-cols-1'
          }`}>
            {movies.map((movie) => (
              <MovieCard key={movie.id} movie={movie} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
