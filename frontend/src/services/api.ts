import axios, { AxiosError } from 'axios';
import type { ApiResponse, User, Movie, DownloadTask, ChatMessage, Session } from '@/types';

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth-storage');
  if (token) {
    const parsed = JSON.parse(token);
    if (parsed.state?.token) {
      config.headers.Authorization = `Bearer ${parsed.state.token}`;
    }
  }
  return config;
});

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error: AxiosError<ApiResponse<any>>) => {
    if (error.response?.status === 401) {
      // Clear auth and redirect to login
      localStorage.removeItem('auth-storage');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authApi = {
  login: (username: string, password: string) =>
    api.post<ApiResponse<{ user: User; access_token: string; refresh_token: string }>>('/auth/login', {
      username,
      password,
    }),

  logout: () => api.post<ApiResponse<void>>('/auth/logout'),

  me: () => api.get<ApiResponse<User>>('/auth/me'),
};

// Chat API
export const chatApi = {
  sendMessage: (message: string, sessionId?: string) =>
    api.post<ApiResponse<ChatMessage>>('/chat/message', {
      message,
      session_id: sessionId,
      mode: 'auto',
    }),

  getSessions: () => api.get<ApiResponse<{ sessions: Session[] }>>('/chat/sessions'),

  getSessionMessages: (sessionId: string, page = 1, pageSize = 20) =>
    api.get<ApiResponse<{ messages: ChatMessage[] }>>(`/chat/sessions/${sessionId}/messages`, {
      params: { page, page_size: pageSize },
    }),

  deleteSession: (sessionId: string) =>
    api.delete<ApiResponse<void>>(`/chat/sessions/${sessionId}`),
};

// Library API
export const libraryApi = {
  getMovies: (params?: {
    page?: number;
    page_size?: number;
    sort_by?: string;
    sort_order?: string;
    genre?: string;
    year?: number;
    min_rating?: number;
    has_local?: boolean;
    keyword?: string;
  }) => api.get<ApiResponse<{ movies: Movie[] }>>('/library/movies', { params }),

  getMovieDetail: (movieId: string) =>
    api.get<ApiResponse<Movie>>(`/library/movies/${movieId}`),

  searchMovies: (query: string, filters?: Record<string, any>) =>
    api.post<ApiResponse<{ movies: Movie[] }>>('/library/search', {
      query,
      filters,
    }),

  startScan: (paths?: string[], mode: 'full' | 'incremental' = 'incremental') =>
    api.post<ApiResponse<{ task_id: string }>>('/library/scan', {
      paths,
      mode,
    }),

  getScanStatus: (taskId: string) =>
    api.get<ApiResponse<any>>(`/library/scan/${taskId}`),
};

// Download API
export const downloadApi = {
  getTasks: (params?: { status?: string; page?: number; page_size?: number }) =>
    api.get<ApiResponse<{ tasks: DownloadTask[]; summary: any }>>('/downloads/tasks', { params }),

  createTask: (query: string, movieId?: string, preferences?: Record<string, any>) =>
    api.post<ApiResponse<{ task_id: string }>>('/downloads/tasks', {
      query,
      movie_id: movieId,
      auto_select: true,
      preferences,
    }),

  searchSources: (query: string, movieId?: string) =>
    api.post<ApiResponse<{ results: any[] }>>('/downloads/search', {
      query,
      movie_id: movieId,
    }),

  controlTask: (taskId: string, action: string) =>
    api.post<ApiResponse<void>>(`/downloads/tasks/${taskId}/control`, { action }),

  getStatus: () => api.get<ApiResponse<{ downloaders: any[] }>>('/downloads/status'),
};

// System API
export const systemApi = {
  getStatus: () => api.get<ApiResponse<any>>('/system/status'),

  getConfig: () => api.get<ApiResponse<any>>('/system/config'),

  updateConfig: (config: Record<string, any>) =>
    api.put<ApiResponse<void>>('/system/config', config),

  globalSearch: (query: string, types?: string[]) =>
    api.post<ApiResponse<{ results: any[] }>>('/system/search', {
      query,
      types,
    }),
};

export default api;
