import React, { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Send, Mic, Paperclip, Loader2, Play, Info, Download,
  MessageSquare, Film, Download as DownloadIcon, Settings, Menu, X
} from 'lucide-react';
import { useChatStore, useAuthStore } from '@/stores';
import { chatApi } from '@/services/api';
import type { ChatMessage, Movie } from '@/types';

const MovieCard: React.FC<{ movie: Movie; onPlay: () => void; onDetail: () => void }> = ({
  movie,
  onPlay,
  onDetail
}) => {
  return (
    <div className="flex-shrink-0 w-40 bg-dark-tertiary rounded-xl overflow-hidden group hover:scale-105 transition-transform">
      <div className="relative aspect-[2/3] bg-dark-elevated">
        {movie.poster ? (
          <img src={movie.poster} alt={movie.title} className="w-full h-full object-cover" />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-gray-500">
            <Film className="w-12 h-12" />
          </div>
        )}
        {movie.local_files?.some(f => f.resolution === '4K') && (
          <span className="absolute top-2 left-2 px-2 py-1 bg-green-500/20 text-green-400 text-xs rounded">
            4K
          </span>
        )}
      </div>
      <div className="p-3">
        <h4 className="font-medium text-white truncate">{movie.title}</h4>
        <p className="text-sm text-gray-400">★ {movie.rating} · {movie.year}</p>
        <div className="flex gap-2 mt-2">
          <button
            onClick={onPlay}
            className="flex-1 py-1.5 bg-primary-600 hover:bg-primary-500 text-white text-sm rounded-lg flex items-center justify-center gap-1"
          >
            <Play className="w-3 h-3" /> 播放
          </button>
          <button
            onClick={onDetail}
            className="p-1.5 bg-dark-elevated hover:bg-white/10 text-gray-300 rounded-lg"
          >
            <Info className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
};

const MessageBubble: React.FC<{ message: ChatMessage }> = ({ message }) => {
  const isUser = message.role === 'user';

  return (
    <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : ''}`}>
      <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
        isUser ? 'bg-primary-600' : 'bg-dark-elevated'
      }`}>
        {isUser ? '👤' : '🤖'}
      </div>
      <div className={`max-w-[80%] ${isUser ? 'items-end' : 'items-start'}`}>
        <div className={`p-4 rounded-2xl ${
          isUser
            ? 'bg-primary-600 text-white rounded-br-md'
            : 'bg-dark-tertiary text-gray-100 rounded-bl-md'
        }`}>
          <p className="whitespace-pre-wrap">{message.content}</p>

          {/* Movie cards if present */}
          {message.movies && message.movies.length > 0 && (
            <div className="flex gap-4 mt-4 overflow-x-auto pb-2">
              {message.movies.map((movie) => (
                <MovieCard
                  key={movie.id}
                  movie={movie}
                  onPlay={() => console.log('Play', movie.id)}
                  onDetail={() => console.log('Detail', movie.id)}
                />
              ))}
            </div>
          )}
        </div>

        {/* Suggested actions */}
        {message.suggested_actions && message.suggested_actions.length > 0 && (
          <div className="flex flex-wrap gap-2 mt-2">
            {message.suggested_actions.map((action, idx) => (
              <button
                key={idx}
                className="px-3 py-1.5 bg-dark-elevated hover:bg-primary-600/20 text-primary-400 text-sm rounded-full transition-colors"
              >
                {action.label}
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export const ChatPage: React.FC = () => {
  const navigate = useNavigate();
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const messages = useChatStore((state) => state.messages);
  const isLoading = useChatStore((state) => state.isLoading);
  const currentSessionId = useChatStore((state) => state.currentSessionId);
  const addMessage = useChatStore((state) => state.addMessage);
  const setLoading = useChatStore((state) => state.setLoading);
  const setCurrentSession = useChatStore((state) => state.setCurrentSession);

  const [input, setInput] = useState('');

  // Auto scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      created_at: new Date().toISOString(),
    };

    addMessage(userMessage);
    setInput('');
    setLoading(true);

    try {
      const response = await chatApi.sendMessage(input, currentSessionId || undefined);
      const data = response.data.data;

      if (data.session_id && !currentSessionId) {
        setCurrentSession(data.session_id);
      }

      addMessage({
        id: data.message_id,
        role: 'assistant',
        content: data.content,
        type: data.type,
        movies: data.movies,
        suggested_actions: data.suggested_actions,
        created_at: data.created_at,
      });
    } catch (error) {
      console.error('Failed to send message:', error);
      addMessage({
        id: Date.now().toString(),
        role: 'assistant',
        content: '抱歉，发送消息时出现了错误。请稍后再试。',
        created_at: new Date().toISOString(),
      });
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="flex flex-col h-full">
      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-6">
        {messages.length === 0 ? (
          <div className="text-center py-20">
            <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-primary-500/10 text-primary-400 mb-4">
              <MessageSquare className="w-8 h-8" />
            </div>
            <h2 className="text-xl font-semibold text-white mb-2">开始对话</h2>
            <p className="text-gray-400 max-w-md mx-auto">
              我是您的影视助手。今天想看什么？可以直接告诉我电影名、演员，或者描述一下心情，我帮您推荐。
            </p>
            <div className="flex flex-wrap justify-center gap-2 mt-6">
              {['播放星际穿越', '推荐诺兰的悬疑片', '我想看那种轻松搞笑的'].map((suggestion) => (
                <button
                  key={suggestion}
                  onClick={() => {
                    setInput(suggestion);
                  }}
                  className="px-4 py-2 bg-dark-tertiary hover:bg-dark-elevated text-gray-300 rounded-full text-sm transition-colors"
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((message) => (
            <MessageBubble key={message.id} message={message} />
          ))
        )}
        {isLoading && (
          <div className="flex gap-3">
            <div className="w-8 h-8 rounded-full bg-dark-elevated flex items-center justify-center">
              🤖
            </div>
            <div className="p-4 bg-dark-tertiary rounded-2xl rounded-bl-md">
              <Loader2 className="w-5 h-5 animate-spin text-primary-400" />
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="p-4 border-t border-white/5 bg-dark-secondary">
        <div className="max-w-4xl mx-auto">
          <div className="relative">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="输入消息，如播放星际穿越或推荐科幻片..."
              className="w-full px-4 py-4 pr-24 bg-dark-tertiary border border-white/10 rounded-xl text-white placeholder-gray-500 resize-none focus:outline-none focus:border-primary-500 min-h-[56px] max-h-[200px]"
              rows={1}
            />
            <div className="absolute right-2 top-1/2 -translate-y-1/2 flex items-center gap-1">
              <button className="p-2 text-gray-400 hover:text-white transition-colors">
                <Mic className="w-5 h-5" />
              </button>
              <button className="p-2 text-gray-400 hover:text-white transition-colors">
                <Paperclip className="w-5 h-5" />
              </button>
              <button
                onClick={handleSend}
                disabled={!input.trim() || isLoading}
                className="p-2 bg-primary-600 hover:bg-primary-500 disabled:opacity-50 text-white rounded-lg transition-colors"
              >
                <Send className="w-5 h-5" />
              </button>
            </div>
          </div>

          {/* Quick actions */}
          <div className="flex gap-2 mt-3 overflow-x-auto">
            {[
              { icon: '🎲', label: '随机推荐' },
              { icon: '🔥', label: '热门榜单' },
              { icon: '📅', label: '今日更新' },
              { icon: '⬇️', label: '下载进度' },
            ].map((action) => (
              <button
                key={action.label}
                className="flex items-center gap-1.5 px-3 py-1.5 bg-dark-tertiary hover:bg-dark-elevated text-gray-300 text-sm rounded-full transition-colors whitespace-nowrap"
              >
                <span>{action.icon}</span>
                {action.label}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
