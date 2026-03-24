import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { User, ChatMessage, Session, Movie, DownloadTask } from '@/types';

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  setAuth: (user: User, token: string) => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      setAuth: (user, token) => set({ user, token, isAuthenticated: true }),
      logout: () => set({ user: null, token: null, isAuthenticated: false }),
    }),
    {
      name: 'auth-storage',
    }
  )
);

interface ChatState {
  sessions: Session[];
  currentSessionId: string | null;
  messages: ChatMessage[];
  isLoading: boolean;
  setSessions: (sessions: Session[]) => void;
  setCurrentSession: (sessionId: string | null) => void;
  setMessages: (messages: ChatMessage[]) => void;
  addMessage: (message: ChatMessage) => void;
  setLoading: (loading: boolean) => void;
}

export const useChatStore = create<ChatState>((set) => ({
  sessions: [],
  currentSessionId: null,
  messages: [],
  isLoading: false,
  setSessions: (sessions) => set({ sessions }),
  setCurrentSession: (sessionId) => set({ currentSessionId: sessionId }),
  setMessages: (messages) => set({ messages }),
  addMessage: (message) => set((state) => ({ messages: [...state.messages, message] })),
  setLoading: (loading) => set({ isLoading: loading }),
}));

interface LibraryState {
  movies: Movie[];
  total: number;
  page: number;
  pageSize: number;
  isLoading: boolean;
  setMovies: (movies: Movie[], total: number) => void;
  setPage: (page: number) => void;
  setLoading: (loading: boolean) => void;
}

export const useLibraryStore = create<LibraryState>((set) => ({
  movies: [],
  total: 0,
  page: 1,
  pageSize: 20,
  isLoading: false,
  setMovies: (movies, total) => set({ movies, total }),
  setPage: (page) => set({ page }),
  setLoading: (loading) => set({ isLoading: loading }),
}));

interface DownloadState {
  tasks: DownloadTask[];
  summary: {
    total_speed_down: number;
    total_speed_up: number;
    active_count: number;
    queued_count: number;
    completed_count: number;
    error_count: number;
  };
  isLoading: boolean;
  setTasks: (tasks: DownloadTask[], summary: DownloadState['summary']) => void;
  setLoading: (loading: boolean) => void;
}

export const useDownloadStore = create<DownloadState>((set) => ({
  tasks: [],
  summary: {
    total_speed_down: 0,
    total_speed_up: 0,
    active_count: 0,
    queued_count: 0,
    completed_count: 0,
    error_count: 0,
  },
  isLoading: false,
  setTasks: (tasks, summary) => set({ tasks, summary }),
  setLoading: (loading) => set({ isLoading: loading }),
}));
