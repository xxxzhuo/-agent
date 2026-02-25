"""
核心模块
包含代理、配置、工具函数、向量数据库、Memory、RAG和多Agent协作
"""

from chipagent.core.config import Config
from chipagent.core.agent import ChipAgent
from chipagent.core.vector_db import VectorDatabase
from chipagent.core.memory import MemoryManager, ConversationMemory, LongTermMemory
from chipagent.core.rag import RAGSystem
from chipagent.core.base_agent import BaseAgent, AgentCoordinator, Task, Plan
from chipagent.core.planner_agent import PlannerAgent
from chipagent.core.function_agents import (
    AnalyzerAgent, OptimizerAgent, VerifierAgent,
    EstimatorAgent, ProcessSelectorAgent, SpecCheckerAgent
)
from chipagent.core.utils import (
    format_tool_result,
    validate_tool_input,
    parse_message_content,
    truncate_message,
    format_error_message,
    format_chat_message,
    build_system_prompt,
    extract_tool_calls,
    get_token_count
)

__all__ = [
    "Config",
    "ChipAgent",
    "VectorDatabase",
    "MemoryManager",
    "ConversationMemory",
    "LongTermMemory",
    "RAGSystem",
    "BaseAgent",
    "AgentCoordinator",
    "Task",
    "Plan",
    "PlannerAgent",
    "AnalyzerAgent",
    "OptimizerAgent",
    "VerifierAgent",
    "EstimatorAgent",
    "ProcessSelectorAgent",
    "SpecCheckerAgent",
    "format_tool_result",
    "validate_tool_input",
    "parse_message_content",
    "truncate_message",
    "format_error_message",
    "format_chat_message",
    "build_system_prompt",
    "extract_tool_calls",
    "get_token_count"
]
