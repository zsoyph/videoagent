import React, { useState } from 'react';
import { Server, Database, Download, Bell, Users, Info, ChevronRight } from 'lucide-react';

interface SettingsSection {
  id: string;
  title: string;
  icon: React.ReactNode;
  description: string;
}

const sections: SettingsSection[] = [
  { id: 'general', title: '通用', icon: <Server className="w-5 h-5" />, description: '基本设置和偏好' },
  { id: 'ai', title: 'AI 模型', icon: <Database className="w-5 h-5" />, description: '模型配置和API设置' },
  { id: 'library', title: '媒体库', icon: <Server className="w-5 h-5" />, description: '扫描路径和元数据' },
  { id: 'download', title: '下载', icon: <Download className="w-5 h-5" />, description: '下载客户端配置' },
  { id: 'notification', title: '通知', icon: <Bell className="w-5 h-5" />, description: '推送通知设置' },
  { id: 'users', title: '用户', icon: <Users className="w-5 h-5" />, description: '用户管理和权限' },
  { id: 'about', title: '关于', icon: <Info className="w-5 h-5" />, description: '版本信息和系统状态' },
];

export const SettingsPage: React.FC = () => {
  const [activeSection, setActiveSection] = useState('general');

  const renderContent = () => {
    switch (activeSection) {
      case 'general':
        return (
          <div className="space-y-6">
            <h2 className="text-xl font-semibold text-white">通用设置</h2>

            <div className="space-y-4">
              <div className="bg-dark-tertiary rounded-xl p-4">
                <label className="block text-sm font-medium text-gray-300 mb-2">语言</label>
                <select className="w-full px-3 py-2 bg-dark-elevated border border-white/10 rounded-lg text-white">
                  <option value="zh-CN">简体中文</option>
                  <option value="en">English</option>
                </select>
              </div>

              <div className="bg-dark-tertiary rounded-xl p-4">
                <label className="block text-sm font-medium text-gray-300 mb-2">主题</label>
                <div className="flex gap-4">
                  <label className="flex items-center gap-2">
                    <input type="radio" name="theme" value="dark" defaultChecked className="text-primary-500" />
                    <span className="text-gray-300">深色</span>
                  </label>
                  <label className="flex items-center gap-2">
                    <input type="radio" name="theme" value="light" className="text-primary-500" />
                    <span className="text-gray-300">浅色</span>
                  </label>
                  <label className="flex items-center gap-2">
                    <input type="radio" name="theme" value="auto" className="text-primary-500" />
                    <span className="text-gray-300">跟随系统</span>
                  </label>
                </div>
              </div>

              <div className="bg-dark-tertiary rounded-xl p-4">
                <label className="flex items-center justify-between">
                  <span className="text-gray-300">启动时自动扫描媒体库</span>
                  <input type="checkbox" defaultChecked className="w-5 h-5 rounded border-white/20 bg-dark-elevated text-primary-500" />
                </label>
              </div>
            </div>
          </div>
        );

      case 'ai':
        return (
          <div className="space-y-6">
            <h2 className="text-xl font-semibold text-white">AI 模型设置</h2>

            <div className="bg-dark-tertiary rounded-xl p-4">
              <label className="block text-sm font-medium text-gray-300 mb-3">部署模式</label>
              <div className="grid grid-cols-3 gap-4">
                {['local', 'hybrid', 'cloud'].map((mode) => (
                  <label
                    key={mode}
                    className={`p-4 rounded-xl border cursor-pointer transition-colors ${
                      mode === 'hybrid'
                        ? 'border-primary-500 bg-primary-500/10'
                        : 'border-white/10 hover:border-white/20'
                    }`}
                  >
                    <input type="radio" name="ai_mode" value={mode} className="hidden" />
                    <div className="text-center">
                      <div className="text-2xl mb-2">
                        {mode === 'local' && '🏠'}
                        {mode === 'hybrid' && '🌐'}
                        {mode === 'cloud' && '☁️'}
                      </div>
                      <div className="font-medium text-white">
                        {mode === 'local' && '纯本地'}
                        {mode === 'hybrid' && '混合模式'}
                        {mode === 'cloud' && '纯云端'}
                      </div>
                    </div>
                  </label>
                ))}
              </div>
            </div>

            <div className="bg-dark-tertiary rounded-xl p-4">
              <label className="block text-sm font-medium text-gray-300 mb-2">API 密钥</label>
              <input
                type="password"
                placeholder="sk-..."
                className="w-full px-3 py-2 bg-dark-elevated border border-white/10 rounded-lg text-white placeholder-gray-500"
              />
              <p className="mt-1 text-xs text-gray-500">用于云端模型调用</p>
            </div>
          </div>
        );

      case 'about':
        return (
          <div className="space-y-6">
            <h2 className="text-xl font-semibold text-white">关于</h2>

            <div className="bg-dark-tertiary rounded-xl p-6 text-center">
              <div className="w-20 h-20 mx-auto bg-gradient-to-br from-primary-500 to-primary-700 rounded-2xl flex items-center justify-center mb-4">
                <span className="text-3xl">🎬</span>
              </div>
              <h3 className="text-lg font-semibold text-white">NAS Movie Agent</h3>
              <p className="text-gray-400 mt-1">版本 1.0.0</p>
            </div>

            <div className="bg-dark-tertiary rounded-xl p-4">
              <h4 className="font-medium text-white mb-3">系统状态</h4>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-400">API 服务</span>
                  <span className="text-green-400">✓ 运行中</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-400">数据库</span>
                  <span className="text-green-400">✓ 已连接</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-400">Redis</span>
                  <span className="text-green-400">✓ 已连接</span>
                </div>
              </div>
            </div>
          </div>
        );

      default:
        return (
          <div className="flex items-center justify-center h-full text-gray-500">
            该设置页面正在开发中
          </div>
        );
    }
  };

  return (
    <div className="h-full flex">
      {/* Sidebar */}
      <div className="w-64 border-r border-white/5 bg-dark-secondary p-4">
        <h1 className="text-xl font-semibold text-white mb-6">设置</h1>
        <nav className="space-y-1">
          {sections.map((section) => (
            <button
              key={section.id}
              onClick={() => setActiveSection(section.id)}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-left transition-colors ${
                activeSection === section.id
                  ? 'bg-primary-600 text-white'
                  : 'text-gray-400 hover:bg-dark-tertiary hover:text-white'
              }`}
            >
              {section.icon}
              <span>{section.title}</span>
            </button>
          ))}
        </nav>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto p-6">
        {renderContent()}
      </div>
    </div>
  );
};
