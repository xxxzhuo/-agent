"""
Memory管理模块
管理对话历史、上下文和长期记忆
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from chipagent.logging_config import LoggerManager

logger = LoggerManager.get_logger("core.memory")


@dataclass
class Message:
    """消息数据类"""
    role: str  # user, assistant, system
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ConversationMemory:
    """对话记忆"""
    messages: List[Message] = field(default_factory=list)
    max_messages: int = 100  # 最大保留消息数
    
    def add_message(self, role: str, content: str, metadata: Optional[Dict[str, Any]] = None):
        """添加消息"""
        msg = Message(role=role, content=content, metadata=metadata or {})
        self.messages.append(msg)
        
        # 超过限制时删除最早的消息
        if len(self.messages) > self.max_messages:
            removed = self.messages.pop(0)
            logger.debug(f"消息超限，删除: {removed.role}: {removed.content[:30]}...")
    
    def get_messages(self) -> List[Dict[str, str]]:
        """获取消息列表（用于API调用）"""
        return [{"role": msg.role, "content": msg.content} for msg in self.messages]
    
    def clear(self):
        """清空消息"""
        self.messages.clear()
    
    def get_last_n_messages(self, n: int) -> List[Message]:
        """获取最后n条消息"""
        return self.messages[-n:] if len(self.messages) >= n else self.messages
    
    def get_context(self, window_size: int = 5) -> str:
        """获取上下文（最后n条消息的内容）"""
        recent = self.get_last_n_messages(window_size)
        context_parts = []
        for msg in recent:
            context_parts.append(f"{msg.role}: {msg.content}")
        return "\n".join(context_parts)


@dataclass
class LongTermMemory:
    """长期记忆"""
    facts: Dict[str, Any] = field(default_factory=dict)  # 存储关键事实
    summaries: List[str] = field(default_factory=list)  # 对话摘要
    max_summaries: int = 10
    
    def add_fact(self, key: str, value: Any):
        """添加事实"""
        self.facts[key] = value
        logger.debug(f"添加事实: {key} = {value}")
    
    def get_fact(self, key: str) -> Optional[Any]:
        """获取事实"""
        return self.facts.get(key)
    
    def add_summary(self, summary: str):
        """添加对话摘要"""
        self.summaries.append(summary)
        
        # 超过限制时删除最早的摘要
        if len(self.summaries) > self.max_summaries:
            self.summaries.pop(0)
            logger.debug(f"摘要超限，删除最早的摘要")
    
    def clear(self):
        """清空长期记忆"""
        self.facts.clear()
        self.summaries.clear()
    
    def get_summaries(self) -> List[str]:
        """获取所有摘要"""
        return self.summaries.copy()


class MemoryManager:
    """Memory管理器"""
    
    def __init__(self, max_conversation_messages: int = 100):
        """初始化Memory管理器
        
        Args:
            max_conversation_messages: 对话记忆的最大消息数
        """
        logger.info("初始化Memory管理器")
        
        self.conversation = ConversationMemory(max_messages=max_conversation_messages)
        self.long_term = LongTermMemory()
        self.session_start = datetime.now()
    
    def add_user_message(self, content: str, metadata: Optional[Dict[str, Any]] = None):
        """添加用户消息"""
        self.conversation.add_message("user", content, metadata)
        logger.debug(f"添加用户消息: {content[:50]}...")
    
    def add_assistant_message(self, content: str, metadata: Optional[Dict[str, Any]] = None):
        """添加助手消息"""
        self.conversation.add_message("assistant", content, metadata)
        logger.debug(f"添加助手消息: {content[:50]}...")
    
    def add_system_message(self, content: str, metadata: Optional[Dict[str, Any]] = None):
        """添加系统消息"""
        self.conversation.add_message("system", content, metadata)
    
    def get_conversation_context(self, window_size: int = 5) -> str:
        """获取对话上下文"""
        return self.conversation.get_context(window_size)
    
    def get_conversation_messages(self) -> List[Dict[str, str]]:
        """获取对话消息（用于API调用）"""
        return self.conversation.get_messages()
    
    def remember_fact(self, key: str, value: Any):
        """记忆事实"""
        self.long_term.add_fact(key, value)
    
    def recall_fact(self, key: str) -> Optional[Any]:
        """回忆事实"""
        return self.long_term.get_fact(key)
    
    def summarize_conversation(self, summary: str):
        """添加对话摘要"""
        self.long_term.add_summary(summary)
    
    def clear_conversation(self):
        """清空对话记忆"""
        logger.info("清空对话记忆")
        self.conversation.clear()
    
    def clear_all_memory(self):
        """清空所有记忆"""
        logger.info("清空所有记忆")
        self.conversation.clear()
        self.long_term.clear()
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """获取记忆统计信息"""
        return {
            "conversation_messages": len(self.conversation.messages),
            "long_term_facts": len(self.long_term.facts),
            "summaries": len(self.long_term.summaries),
            "session_duration": (datetime.now() - self.session_start).total_seconds()
        }
