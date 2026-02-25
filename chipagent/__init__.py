"""
芯片研发助手包
模块化的芯片设计研发助手系统，支持RAG和Memory管理
"""

__version__ = "2.1.0"
__author__ = "ChipAgent"

from chipagent.logging_config import LoggerManager
from chipagent.core.config import Config
from chipagent.core.agent import ChipAgent
from chipagent.core.vector_db import VectorDatabase
from chipagent.core.memory import MemoryManager, ConversationMemory, LongTermMemory
from chipagent.core.rag import RAGSystem
from chipagent.core.utils import (
    format_tool_result,
    validate_tool_input,
    format_error_message,
    build_system_prompt
)

__all__ = [
    "LoggerManager",
    "Config",
    "ChipAgent",
    "VectorDatabase",
    "MemoryManager",
    "ConversationMemory",
    "LongTermMemory",
    "RAGSystem",
    "format_tool_result",
    "validate_tool_input",
    "format_error_message",
    "build_system_prompt"
]
