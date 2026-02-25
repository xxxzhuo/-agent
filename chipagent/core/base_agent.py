"""
多Agent协作系统 - Agent基类
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from chipagent.logging_config import LoggerManager

logger = LoggerManager.get_logger("core.base_agent")


@dataclass
class Task:
    """任务定义"""
    task_id: str
    name: str
    description: str
    task_type: str  # analyze, optimize, verify, etc.
    parameters: Dict[str, Any]
    status: str = "pending"  # pending, in_progress, completed, failed
    result: Optional[Dict[str, Any]] = None
    dependencies: List[str] = None
    
    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []


@dataclass
class Plan:
    """执行计划"""
    plan_id: str
    user_query: str
    tasks: List[Task]
    execution_order: List[str]
    status: str = "created"
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class BaseAgent(ABC):
    """Agent基类"""
    
    def __init__(self, name: str, description: str, agent_type: str):
        """初始化Agent
        
        Args:
            name: Agent名称
            description: Agent描述
            agent_type: Agent类型 (planner, analyzer, optimizer, verifier)
        """
        self.name = name
        self.description = description
        self.agent_type = agent_type
        logger.info(f"初始化 {agent_type} Agent: {name}")
    
    @abstractmethod
    def execute(self, task: Task) -> Dict[str, Any]:
        """执行任务
        
        Args:
            task: 任务对象
            
        Returns:
            执行结果
        """
        pass
    
    def get_info(self) -> Dict[str, Any]:
        """获取Agent信息"""
        return {
            "name": self.name,
            "type": self.agent_type,
            "description": self.description
        }


class AgentCoordinator:
    """Agent协调器 - 管理多个Agent的协作"""
    
    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.tasks: Dict[str, Task] = {}
        self.plans: Dict[str, Plan] = {}
        logger.info("初始化Agent协调器")
    
    def register_agent(self, agent: BaseAgent) -> None:
        """注册Agent"""
        self.agents[agent.agent_type] = agent
        logger.info(f"注册Agent: {agent.agent_type} ({agent.name})")
    
    def create_task(self, task: Task) -> None:
        """创建任务"""
        self.tasks[task.task_id] = task
        logger.debug(f"创建任务: {task.task_id}")
    
    def create_plan(self, plan: Plan) -> None:
        """创建执行计划"""
        self.plans[plan.plan_id] = plan
        logger.debug(f"创建计划: {plan.plan_id}")
    
    def execute_plan(self, plan: Plan) -> Dict[str, Any]:
        """执行计划
        
        Args:
            plan: 执行计划
            
        Returns:
            执行结果
        """
        logger.info(f"开始执行计划: {plan.plan_id}")
        results = {}
        
        try:
            # 按顺序执行任务
            for task_id in plan.execution_order:
                task = self.tasks[task_id]
                logger.info(f"执行任务: {task.name} ({task_id})")
                
                # 获取对应的Agent
                agent = self.agents.get(task.task_type)
                if not agent:
                    logger.error(f"找不到Agent类型: {task.task_type}")
                    task.status = "failed"
                    task.result = {"error": f"找不到Agent类型: {task.task_type}"}
                    continue
                
                # 执行任务
                task.status = "in_progress"
                try:
                    result = agent.execute(task)
                    task.status = "completed"
                    task.result = result
                    results[task_id] = result
                    logger.info(f"任务完成: {task.name}")
                except Exception as e:
                    logger.error(f"任务执行失败: {task.name}, 错误: {str(e)}")
                    task.status = "failed"
                    task.result = {"error": str(e)}
            
            plan.status = "completed"
            logger.info(f"计划执行完成: {plan.plan_id}")
            return {
                "plan_id": plan.plan_id,
                "status": "success",
                "results": results
            }
        except Exception as e:
            logger.error(f"计划执行异常: {str(e)}")
            plan.status = "failed"
            return {
                "plan_id": plan.plan_id,
                "status": "failed",
                "error": str(e)
            }
    
    def list_agents(self) -> List[Dict[str, Any]]:
        """列出所有Agent"""
        return [agent.get_info() for agent in self.agents.values()]
