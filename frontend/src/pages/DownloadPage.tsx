import React, { useEffect, useState } from 'react';
import { Download, Play, Folder, Trash2, Pause, RotateCw, AlertCircle } from 'lucide-react';
import { useDownloadStore } from '@/stores';
import { downloadApi } from '@/services/api';
import type { DownloadTask } from '@/types';

const formatBytes = (bytes?: number): string => {
  if (!bytes) return '0 B';
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
  const i = Math.floor(Math.log(bytes) / Math.log(1024));
  return `${(bytes / Math.pow(1024, i)).toFixed(2)} ${sizes[i]}`;
};

const formatSpeed = (bytes?: number): string => {
  if (!bytes) return '0 B/s';
  return `${formatBytes(bytes)}/s`;
};

const formatTime = (seconds?: number): string => {
  if (!seconds || seconds < 0) return '计算中...';
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  if (hours > 0) return `${hours}小时 ${minutes}分钟`;
  return `${minutes}分钟`;
};

const TaskCard: React.FC<{ task: DownloadTask }> = ({ task }) => {
  const getStatusIcon = () => {
    switch (task.status) {
      case 'downloading':
        return <Download className="w-5 h-5 text-blue-400" />;
      case 'completed':
        return <Play className="w-5 h-5 text-green-400" />;
      case 'paused':
        return <Pause className="w-5 h-5 text-yellow-400" />;
      case 'error':
        return <AlertCircle className="w-5 h-5 text-red-400" />;
      default:
        return <RotateCw className="w-5 h-5 text-gray-400 animate-spin" />;
    }
  };

  const getStatusText = () => {
    switch (task.status) {
      case 'downloading':
        return '下载中';
      case 'completed':
        return '已完成';
      case 'paused':
        return '已暂停';
      case 'error':
        return '错误';
      case 'pending':
        return '等待中';
      default:
        return task.status;
    }
  };

  const handleControl = async (action: string) => {
    try {
      await downloadApi.controlTask(task.id, action);
    } catch (error) {
      console.error('Failed to control task:', error);
    }
  };

  return (
    <div className="bg-dark-tertiary rounded-xl p-4 border border-white/5">
      <div className="flex items-start gap-4">
        {/* Poster placeholder */}
        <div className="w-16 h-24 bg-dark-elevated rounded-lg flex items-center justify-center flex-shrink-0">
          {task.poster ? (
            <img src={task.poster} alt={task.movie_title} className="w-full h-full object-cover rounded-lg" />
          ) : (
            <Download className="w-6 h-6 text-gray-500" />
          )}
        </div>

        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between gap-2">
            <div>
              <h3 className="font-medium text-white truncate">{task.movie_title}</h3>
              <div className="flex items-center gap-2 mt-1">
                {getStatusIcon()}
                <span className="text-sm text-gray-400">{getStatusText()}</span>
                {task.source?.name && (
                  <span className="text-xs px-2 py-0.5 bg-white/5 text-gray-400 rounded">
                    来源: {task.source.name}
                  </span>
                )}
              </div>
            </div>

            <div className="flex items-center gap-1">
              {task.status === 'downloading' && (
                <button
                  onClick={() => handleControl('pause')}
                  className="p-2 hover:bg-white/5 rounded-lg transition-colors"
                >
                  <Pause className="w-4 h-4 text-gray-400" />
                </button>
              )}
              {task.status === 'paused' && (
                <button
                  onClick={() => handleControl('resume')}
                  className="p-2 hover:bg-white/5 rounded-lg transition-colors"
                >
                  <Play className="w-4 h-4 text-gray-400" />
                </button>
              )}
              {task.status === 'completed' ? (
                <>
                  <button className="p-2 hover:bg-white/5 rounded-lg transition-colors">
                    <Play className="w-4 h-4 text-green-400" />
                  </button>
                  <button className="p-2 hover:bg-white/5 rounded-lg transition-colors">
                    <Folder className="w-4 h-4 text-gray-400" />
                  </button>
                </>
              ) : (
                <button
                  onClick={() => handleControl('remove')}
                  className="p-2 hover:bg-white/5 rounded-lg transition-colors"
                >
                  <Trash2 className="w-4 h-4 text-red-400" />
                </button>
              )}
            </div>
          </div>

          {/* Progress */}
          <div className="mt-3">
            <div className="flex items-center justify-between text-sm mb-1">
              <span className="text-gray-400">{task.progress.toFixed(1)}%</span>
              <span className="text-gray-400">
                {formatBytes(task.downloaded_size)} / {formatBytes(task.total_size)}
              </span>
            </div>
            <div className="h-2 bg-dark-elevated rounded-full overflow-hidden">
              <div
                className={`h-full rounded-full transition-all ${
                  task.status === 'completed'
                    ? 'bg-green-500'
                    : task.status === 'error'
                    ? 'bg-red-500'
                    : 'bg-primary-500'
                }`}
                style={{ width: `${task.progress}%` }}
              />
            </div>

            {task.status === 'downloading' && (
              <div className="flex items-center justify-between mt-2 text-xs text-gray-500">
                <span>⬇️ {formatSpeed(task.download_speed)}</span>
                <span>⬆️ {formatSpeed(task.upload_speed)}</span>
                <span>⏱️ {formatTime(task.eta)}</span>
                <span>👥 {task.seeds} / {task.peers}</span>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export const DownloadPage: React.FC = () => {
  const tasks = useDownloadStore((state) => state.tasks);
  const summary = useDownloadStore((state) => state.summary);
  const isLoading = useDownloadStore((state) => state.isLoading);
  const setTasks = useDownloadStore((state) => state.setTasks);
  const setLoading = useDownloadStore((state) => state.setLoading);

  const [statusFilter, setStatusFilter] = useState<string>('all');

  useEffect(() => {
    loadTasks();
    const interval = setInterval(loadTasks, 5000); // Refresh every 5 seconds
    return () => clearInterval(interval);
  }, [statusFilter]);

  const loadTasks = async () => {
    setLoading(true);
    try {
      const params = statusFilter !== 'all' ? { status: statusFilter } : {};
      const response = await downloadApi.getTasks(params);
      setTasks(response.data.data.tasks, response.data.data.summary);
    } catch (error) {
      console.error('Failed to load tasks:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="p-4 border-b border-white/5 bg-dark-secondary">
        <div className="flex items-center justify-between mb-4">
          <h1 className="text-xl font-semibold text-white">下载管理</h1>
          <button className="flex items-center gap-1.5 px-4 py-2 bg-primary-600 hover:bg-primary-500 text-white rounded-lg transition-colors">
            <Download className="w-4 h-4" /> 新建下载
          </button>
        </div>

        {/* Filters and Stats */}
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            {['all', 'downloading', 'pending', 'completed', 'error'].map((status) => (
              <button
                key={status}
                onClick={() => setStatusFilter(status)}
                className={`px-3 py-1.5 rounded-lg text-sm transition-colors ${
                  statusFilter === status
                    ? 'bg-primary-600 text-white'
                    : 'bg-dark-tertiary text-gray-400 hover:text-white'
                }`}
              >
                {status === 'all' && '全部'}
                {status === 'downloading' && '下载中'}
                {status === 'pending' && '等待中'}
                {status === 'completed' && '已完成'}
                {status === 'error' && '错误'}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-4 text-sm text-gray-400">
            <span>📊 总速度: ⬇️ {formatSpeed(summary.total_speed_down)} ⬆️ {formatSpeed(summary.total_speed_up)}</span>
            <span>🔄 活动: {summary.active_count}</span>
            <span>⏳ 排队: {summary.queued_count}</span>
          </div>
        </div>
      </div>

      {/* Task List */}
      <div className="flex-1 overflow-y-auto p-4">
        {isLoading && tasks.length === 0 ? (
          <div className="flex items-center justify-center h-full">
            <RotateCw className="w-8 h-8 animate-spin text-primary-500" />
          </div>
        ) : (
          <div className="space-y-3 max-w-4xl">
            {tasks.map((task) => (
              <TaskCard key={task.id} task={task} />
            ))}
            {tasks.length === 0 && (
              <div className="text-center py-20">
                <Download className="w-16 h-16 mx-auto text-gray-600 mb-4" />
                <p className="text-gray-400">暂无下载任务</p>
                <button className="mt-4 px-4 py-2 bg-primary-600 hover:bg-primary-500 text-white rounded-lg transition-colors">
                  添加下载
                </button>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};
