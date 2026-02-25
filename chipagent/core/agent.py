"""
芯片研发助手的核心代理模块
集成工具注册表、消息处理、RAG、Memory管理和多Agent协作
"""

import json
from typing import Dict, List, Any, Optional
from openai import OpenAI
from chipagent.logging_config import LoggerManager
from chipagent.core.config import Config
from chipagent.core.memory import MemoryManager
from chipagent.core.vector_db import VectorDatabase
from chipagent.core.rag import RAGSystem
from chipagent.core.base_agent import AgentCoordinator
from chipagent.core.planner_agent import PlannerAgent
from chipagent.core.function_agents import (
    AnalyzerAgent, OptimizerAgent, VerifierAgent, 
    EstimatorAgent, ProcessSelectorAgent, SpecCheckerAgent
)
from chipagent.tools.registry import ToolManager, BaseToolRegistry
from chipagent.tools.basic_tools import (
    CheckChipSpecifications, DesignOptimization, GenerateTestPlan, VerifyDesign
)
from chipagent.tools.advanced_tools import (
    AnalyzeChipArchitecture, SuggestManufacturingProcess, 
    DesignMemorySubsystem, EstimateYieldAndCost
)

logger = LoggerManager.get_logger("core.agent")


class ChipAgent:
    """芯片研发助手代理"""
    
    def __init__(self, config: Optional[Config] = None):
        """初始化代理
        
        Args:
            config: 配置对象，如果为None则使用默认配置
        """
        self.config = config or Config
        logger.info("初始化ChipAgent...")
        
        # 验证配置
        if not self.config.validate():
            logger.error("配置验证失败")
            raise ValueError("配置无效")
        
        # 初始化OpenAI客户端
        self.client = OpenAI(
            api_key=self.config.API_KEY,
            base_url=self.config.API_BASE
        )
        logger.info(f"OpenAI客户端已初始化，使用模型: {self.config.MODEL}")
        
        # 初始化工具注册表和管理器
        from chipagent.tools.registry import BaseToolRegistry
        self.registry = BaseToolRegistry()
        self.tool_manager = ToolManager(self.registry)
        self._register_tools()
        
        # 初始化Memory管理器
        self.memory = MemoryManager(max_conversation_messages=100)
        logger.info("Memory管理器初始化完成")
        
        # 初始化向量数据库和RAG系统
        try:
            self.vector_db = VectorDatabase()
            self.rag = RAGSystem(self.vector_db, self.memory)
            self.rag.add_chip_knowledge()  # 添加芯片知识库
            logger.info("RAG系统初始化完成")
        except Exception as e:
            logger.warning(f"RAG系统初始化失败，将在禁用模式下运行: {e}")
            self.vector_db = None
            self.rag = None
        
        # 初始化多Agent协作系统
        self.coordinator = AgentCoordinator()
        self._init_agents()
        
        # 初始化规划器
        self.planner = PlannerAgent()
        logger.info("多Agent协作系统初始化完成")
        
        # 会话状态
        self.messages: List[Dict[str, Any]] = []
        self.iteration_count = 0
        
        logger.info("ChipAgent初始化完成")
    
    def _register_tools(self) -> None:
        """注册所有可用的工具"""
        logger.info("注册工具...")
        
        tools = [
            # 基础工具
            CheckChipSpecifications(),
            DesignOptimization(),
            GenerateTestPlan(),
            VerifyDesign(),
            # 高级工具
            AnalyzeChipArchitecture(),
            SuggestManufacturingProcess(),
            DesignMemorySubsystem(),
            EstimateYieldAndCost()
        ]
        
        for tool in tools:
            self.registry.register(tool)
            logger.debug(f"工具已注册: {tool.name}")
        
        logger.info(f"已注册{len(tools)}个工具")
    
    def _init_agents(self) -> None:
        """初始化所有功能Agent"""
        logger.info("初始化功能Agent...")
        
        agents = [
            AnalyzerAgent(),
            OptimizerAgent(),
            VerifierAgent(),
            EstimatorAgent(),
            ProcessSelectorAgent(),
            SpecCheckerAgent()
        ]
        
        for agent in agents:
            self.coordinator.register_agent(agent)
        
        logger.info(f"已注册{len(agents)}个Agent")
    
    def chat_with_multi_agents(self, user_input: str) -> str:
        """使用多Agent协作模式进行对话
        
        Args:
            user_input: 用户输入
            
        Returns:
            最终响应
        """
        logger.info(f"启用多Agent协作模式: {user_input[:50]}...")
        
        self.memory.add_user_message(user_input)
        
        try:
            # 使用规划器制定执行计划
            plan = self.planner.create_plan_from_query(user_input)
            logger.info(f"创建执行计划: {plan.plan_id}, 包含 {len(plan.tasks)} 个任务")
            
            # 存储计划和任务
            self.coordinator.create_plan(plan)
            for task in plan.tasks:
                self.coordinator.create_task(task)
            
            # 执行计划
            result = self.coordinator.execute_plan(plan)
            
            if result.get("status") == "failed":
                response = f"执行失败: {result.get('error', '未知错误')}"
            else:
                # 收集所有任务的结果
                results = result.get("results", {})
                response_parts = ["根据多Agent协作分析的结果:\n"]
                
                for task_id, task_result in results.items():
                    task = plan.tasks[0]  # 简化处理
                    response_parts.append(f"\n【{task.name}】")
                    
                    if isinstance(task_result, dict):
                        if task_result.get("status") == "success":
                            response_parts.append(json.dumps(task_result, ensure_ascii=False, indent=2))
                        else:
                            response_parts.append(f"执行失败: {task_result.get('error', '未知错误')}")
                    else:
                        response_parts.append(str(task_result))
                
                response = "\n".join(response_parts)
            
            # 保存响应到Memory
            self.memory.add_assistant_message(response)
            
            return response
        except Exception as e:
            logger.error(f"多Agent模式执行失败: {str(e)}")
            return f"错误: {str(e)}"
    
    def get_tools_definition(self) -> List[Dict[str, Any]]:
        """获取工具定义，用于API调用"""
        logger.debug("获取工具定义...")
        return self.registry.get_definitions()
    
    def process_tool_call(self, tool_name: str, tool_input: Dict[str, Any]) -> str:
        """处理工具调用
        
        Args:
            tool_name: 工具名称
            tool_input: 工具输入参数
            
        Returns:
            工具执行结果的JSON字符串
        """
        logger.info(f"处理工具调用: {tool_name}")
        logger.debug(f"工具输入: {tool_input}")
        
        try:
            result = self.registry.execute_tool(tool_name, tool_input)
            result_json = json.dumps(result, ensure_ascii=False, indent=2)
            logger.debug(f"工具执行结果: {result_json}")
            return result_json
        except Exception as e:
            error_msg = f"工具执行失败: {str(e)}"
            logger.error(error_msg)
            return json.dumps({"status": "error", "message": error_msg}, ensure_ascii=False)
    
    def chat(self, user_input: str) -> str:
        """单轮对话
        
        Args:
            user_input: 用户输入
            
        Returns:
            助手响应
        """
        logger.info(f"用户输入: {user_input[:100]}...")
        
        # 添加用户消息到Memory
        self.memory.add_user_message(user_input)
        
        # 添加用户消息到会话（用于API）
        self.messages.append({
            "role": "user",
            "content": user_input
        })
        
        # 如果RAG系统可用，增强用户消息
        augmented_messages = self.messages
        if self.rag:
            logger.debug("使用RAG系统增强提示词")
            augmented_prompt = self.rag.build_augmented_prompt(user_input)
            augmented_messages = [
                {"role": "user", "content": augmented_prompt}
            ] + self.messages[:-1]
        
        # 主循环：处理消息直到得到最终响应
        while self.iteration_count < self.config.AGENT_MAX_ITERATIONS:
            self.iteration_count += 1
            logger.debug(f"迭代 {self.iteration_count}/{self.config.AGENT_MAX_ITERATIONS}")
            
            # 调用API
            try:
                response = self.client.chat.completions.create(
                    model=self.config.MODEL,
                    messages=augmented_messages,
                    tools=self.get_tools_definition(),
                    temperature=self.config.AGENT_TEMPERATURE,
                    tool_choice="auto"
                )
                logger.debug(f"API响应: {response}")
            except Exception as e:
                logger.error(f"API调用失败: {e}")
                return f"错误: API调用失败 - {str(e)}"
            
            # 检查完成原因
            finish_reason = response.choices[0].finish_reason
            logger.debug(f"完成原因: {finish_reason}")
            
            if finish_reason == "tool_calls":
                # 处理工具调用
                assistant_message = response.choices[0].message
                self.messages.append(assistant_message)
                augmented_messages.append(assistant_message)
                
                # 处理所有工具调用
                for tool_call in assistant_message.tool_calls:
                    logger.info(f"工具调用: {tool_call.function.name}")
                    
                    # 执行工具
                    tool_result = self.process_tool_call(
                        tool_call.function.name,
                        json.loads(tool_call.function.arguments)
                    )
                    
                    # 添加工具结果到消息
                    tool_message = {
                        "role": "tool",
                        "content": tool_result,
                        "tool_call_id": tool_call.id
                    }
                    self.messages.append(tool_message)
                    augmented_messages.append(tool_message)
            else:
                # 最终响应
                final_response = response.choices[0].message.content
                logger.info(f"最终响应: {final_response[:100]}...")
                
                # 添加助手消息到历史
                self.messages.append({
                    "role": "assistant",
                    "content": final_response
                })
                
                # 添加助手消息到Memory
                self.memory.add_assistant_message(final_response)
                
                # 重置迭代计数
                self.iteration_count = 0
                
                return final_response
        
        logger.warning("达到最大迭代次数")
        return "错误: 超过最大迭代次数"
    
    def reset_conversation(self) -> None:
        """重置对话"""
        logger.info("重置对话")
        self.messages = []
        self.iteration_count = 0
        self.memory.clear_conversation()
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """获取对话摘要"""
        return {
            "message_count": len(self.messages),
            "messages": self.messages,
            "memory_stats": self.memory.get_memory_stats(),
            "rag_status": self.rag.get_system_status() if self.rag else None,
            "available_tools": self.tool_manager.list_all_tools()
        }
