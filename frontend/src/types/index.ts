export interface User {
  id: number;
  username: string;
  nickname?: string;
  avatar?: string;
  role: string;
  preferences: Record<string, any>;
}

export interface Movie {
  id: string;
  title: string;
  original_title?: string;
  year?: number;
  poster?: string;
  backdrop?: string;
  rating?: number;
  genres: string[];
  runtime?: number;
  overview?: string;
  local_files: LocalFile[];
  watched: boolean;
  favorite: boolean;
}

export interface LocalFile {
  id: number;
  path: string;
  file_name?: string;
  file_size?: number;
  resolution?: string;
  video_codec?: string;
  audio_codecs: string[];
  hdr_format?: string;
}

export interface DownloadTask {
  id: string;
  movie_id?: string;
  movie_title: string;
  poster?: string;
  type: string;
  status: 'pending' | 'downloading' | 'completed' | 'paused' | 'error';
  progress: number;
  downloaded_size: number;
  total_size?: number;
  download_speed: number;
  upload_speed: number;
  eta?: number;
  seeds: number;
  peers: number;
  source: {
    name: string;
    type: string;
  };
  downloader?: string;
  started_at?: string;
  created_at: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  type?: string;
  movies?: Movie[];
  suggested_actions?: Action[];
  created_at: string;
}

export interface Action {
  type: string;
  label: string;
  params: Record<string, any>;
}

export interface Session {
  id: string;
  title: string;
  last_message?: string;
  last_message_time?: string;
  message_count: number;
  created_at: string;
}

export interface ApiResponse<T> {
  code: number;
  message: string;
  data: T;
  pagination?: {
    page: number;
    page_size: number;
    total: number;
    total_pages: number;
  };
}
