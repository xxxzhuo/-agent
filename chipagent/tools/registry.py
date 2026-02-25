"""
工具注册表系统
管理所有工具的定义、注册和执行
"""

import json
from abc import ABC, abstractmethod
from typing import Dict, Any, Callable, List
from dataclasses import dataclass
from chipagent.logging_config import LoggerManager

logger = LoggerManager.get_logger("tools.registry")


@dataclass
class ToolDefinition:
    """工具定义"""
    name: str
    description: str
    parameters: Dict[str, Any]
    handler: Callable


class Tool(ABC):
    """工具基类"""
    
    name: str
    description: str
    parameters: Dict[str, Any]
    
    @abstractmethod
    def execute(self, **kwargs) -> Dict[str, Any]:
        """执行工具"""
        pass
    
    def get_definition(self) -> Dict[str, Any]:
        """获取工具定义"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters
            }
        }


class BaseToolRegistry:
    """工具注册表基类"""
    
    def __init__(self):
        self._tools: Dict[str, Tool] = {}
        self._handlers: Dict[str, Callable] = {}
        logger.info("初始化工具注册表")
    
    def register(self, tool: Tool) -> None:
        """注册工具"""
        self._tools[tool.name] = tool
        logger.info(f"注册工具: {tool.name}")
    
    def register_handler(self, name: str, handler: Callable) -> None:
        """注册工具处理器"""
        self._handlers[name] = handler
        logger.debug(f"注册处理器: {name}")
    
    def get_tool(self, name: str) -> Tool:
        """获取工具"""
        if name not in self._tools:
            logger.error(f"工具不存在: {name}")
            raise ValueError(f"工具 '{name}' 不存在")
        return self._tools[name]
    
    def get_all_tools(self) -> Dict[str, Tool]:
        """获取所有工具"""
        return self._tools.copy()
    
    def get_definitions(self) -> List[Dict[str, Any]]:
        """获取所有工具定义（用于API调用）"""
        return [tool.get_definition() for tool in self._tools.values()]
    
    def execute_tool(self, name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行工具"""
        try:
            tool = self.get_tool(name)
            logger.info(f"执行工具: {name}, 参数: {params}")
            result = tool.execute(**params)
            logger.debug(f"工具执行成功: {name}")
            return result
        except Exception as e:
            logger.error(f"工具执行失败: {name}, 错误: {str(e)}")
            return {"error": str(e), "status": "failed"}
    
    def list_tools(self) -> List[str]:
        """列出所有已注册的工具"""
        return list(self._tools.keys())


class ToolManager:
    """工具管理器"""
    
    def __init__(self, registry: BaseToolRegistry):
        self.registry = registry
        logger.info(f"初始化工具管理器，包含 {len(registry.list_tools())} 个工具")
    
    def call_tool(self, name: str, params: Dict[str, Any]) -> str:
        """调用工具并返回JSON结果"""
        try:
            result = self.registry.execute_tool(name, params)
            return json.dumps(result, ensure_ascii=False)
        except Exception as e:
            logger.error(f"工具调用异常: {name}, {str(e)}")
            return json.dumps({"error": str(e)}, ensure_ascii=False)
    
    def get_tool_info(self, name: str) -> Dict[str, Any]:
        """获取工具信息"""
        try:
            tool = self.registry.get_tool(name)
            return {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters
            }
        except ValueError as e:
            logger.warning(f"工具查询失败: {str(e)}")
            return {"error": str(e)}
    
    def list_all_tools(self) -> List[Dict[str, Any]]:
        """列出所有工具信息"""
        tools = []
        for name in self.registry.list_tools():
            try:
                tools.append(self.get_tool_info(name))
            except Exception as e:
                logger.warning(f"获取工具信息失败: {name}, {str(e)}")
        return tools
