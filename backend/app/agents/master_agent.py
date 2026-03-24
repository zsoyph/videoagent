"""
AI Agent Service - Master Agent for orchestrating tasks
"""
from typing import Dict, Any, Optional, List
import logging

logger = logging.getLogger(__name__)


class MasterAgent:
    """
    Master Agent responsible for:
    - Intent classification
    - Task decomposition
    - Agent dispatching
    - Result aggregation
    """

    # Intent types
    INTENT_SEARCH = "search"
    INTENT_PLAY = "play"
    INTENT_DOWNLOAD = "download"
    INTENT_MANAGE = "manage"
    INTENT_CHAT = "chat"

    def __init__(self):
        self.agents = {}

    def register_agent(self, name: str, agent):
        """Register a sub-agent"""
        self.agents[name] = agent
        logger.info(f"Registered agent: {name}")

    async def process_message(
        self,
        message: str,
        user_id: Optional[int] = None,
        session_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process a user message and route to appropriate agent

        Returns:
            Dict with response type, content, and suggested actions
        """
        context = context or {}

        # Step 1: Intent Classification
        intent = await self._classify_intent(message)
        logger.info(f"Classified intent: {intent} for message: {message[:50]}...")

        # Step 2: Route to appropriate agent
        if intent == self.INTENT_SEARCH:
            return await self._handle_search(message, context)
        elif intent == self.INTENT_PLAY:
            return await self._handle_play(message, context)
        elif intent == self.INTENT_DOWNLOAD:
            return await self._handle_download(message, context)
        elif intent == self.INTENT_MANAGE:
            return await self._handle_manage(message, context)
        else:
            return await self._handle_chat(message, context)

    async def _classify_intent(self, message: str) -> str:
        """Classify user intent from message"""
        message_lower = message.lower()

        # Play intent keywords
        play_keywords = ["播放", "看", "打开", "play", "watch", "open"]
        if any(kw in message_lower for kw in play_keywords):
            return self.INTENT_PLAY

        # Download intent keywords
        download_keywords = ["下载", "下", "download", "get"]
        if any(kw in message_lower for kw in download_keywords):
            return self.INTENT_DOWNLOAD

        # Manage intent keywords
        manage_keywords = ["进度", "管理", "删除", "progress", "manage", "list"]
        if any(kw in message_lower for kw in manage_keywords):
            return self.INTENT_MANAGE

        # Search intent keywords
        search_keywords = ["找", "搜索", "推荐", "有没有", "search", "find", "recommend"]
        if any(kw in message_lower for kw in search_keywords):
            return self.INTENT_SEARCH

        # Default to chat
        return self.INTENT_CHAT

    async def _handle_search(self, message: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle search intent"""
        # Extract search query
        query = self._extract_search_query(message)

        return {
            "type": "search_result",
            "content": f"正在搜索: {query}",
            "query": query,
            "suggested_actions": [
                {"type": "search", "label": "搜索本地库", "params": {"query": query}},
                {"type": "search_streaming", "label": "搜索流媒体", "params": {"query": query}},
            ]
        }

    async def _handle_play(self, message: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle play intent"""
        # Extract movie title
        movie_title = self._extract_movie_title(message)

        return {
            "type": "play_options",
            "content": f"为您找到《{movie_title}》的播放选项：",
            "movie_title": movie_title,
            "suggested_actions": [
                {"type": "play_local", "label": "播放本地版本", "params": {"title": movie_title}},
                {"type": "play_streaming", "label": "播放流媒体版本", "params": {"title": movie_title}},
            ]
        }

    async def _handle_download(self, message: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle download intent"""
        # Extract download query
        query = self._extract_download_query(message)

        return {
            "type": "download_search",
            "content": f"正在搜索下载资源: {query}",
            "query": query,
            "suggested_actions": [
                {"type": "search_sources", "label": "搜索资源", "params": {"query": query}},
            ]
        }

    async def _handle_manage(self, message: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle management intent"""
        return {
            "type": "management",
            "content": "查看下载进度",
            "suggested_actions": [
                {"type": "view_downloads", "label": "查看下载", "params": {}},
            ]
        }

    async def _handle_chat(self, message: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle general chat"""
        return {
            "type": "text",
            "content": "您好！我是您的影视助手。今天想看什么？可以直接告诉我电影名、演员，或者描述一下心情，我帮您推荐。",
            "suggested_actions": [
                {"type": "quick_action", "label": "🎲 随机推荐", "params": {"action": "random"}},
                {"type": "quick_action", "label": "🔥 热门榜单", "params": {"action": "trending"}},
            ]
        }

    def _extract_search_query(self, message: str) -> str:
        """Extract search query from message"""
        # Remove common prefixes
        prefixes = ["搜索", "找", "找一下", "找一部", "推荐", "有没有", "search", "find"]
        query = message
        for prefix in prefixes:
            if query.startswith(prefix):
                query = query[len(prefix):].strip()
        return query

    def _extract_movie_title(self, message: str) -> str:
        """Extract movie title from message"""
        # Remove common prefixes
        prefixes = ["播放", "看", "打开", "play", "watch", "open"]
        title = message
        for prefix in prefixes:
            if title.startswith(prefix):
                title = title[len(prefix):].strip()
        # Remove punctuation
        title = title.strip("《》\"'").strip()
        return title

    def _extract_download_query(self, message: str) -> str:
        """Extract download query from message"""
        prefixes = ["下载", "下", "download", "get"]
        query = message
        for prefix in prefixes:
            if query.startswith(prefix):
                query = query[len(prefix):].strip()
        return query


# Global instance
master_agent = MasterAgent()
