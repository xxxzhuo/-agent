"""
任务规划器Agent - 分解用户需求为具体任务
"""

import json
import uuid
from typing import Dict, Any, List
from openai import OpenAI
from chipagent.logging_config import LoggerManager
from chipagent.core.base_agent import BaseAgent, Task, Plan
from chipagent.core.config import Config

logger = LoggerManager.get_logger("core.planner_agent")


class PlannerAgent(BaseAgent):
    """任务规划器Agent - 分解用户查询为任务计划"""
    
    def __init__(self):
        super().__init__(
            name="Planner",
            description="负责分析用户需求，制定执行计划",
            agent_type="planner"
        )
        
        self.client = OpenAI(
            api_key=Config.API_KEY,
            base_url=Config.API_BASE
        )
        
        self.task_templates = {
            "analyze": "分析芯片架构和设计特性",
            "optimize": "优化芯片设计参数",
            "verify": "验证设计方案",
            "estimate": "估算成本和良率",
            "select_process": "选择合适的制造工艺"
        }
    
    def execute(self, task: Task) -> Dict[str, Any]:
        """执行规划任务
        
        Args:
            task: 包含用户查询的任务
            
        Returns:
            生成的执行计划
        """
        user_query = task.parameters.get("query", "")
        logger.info(f"规划任务: {user_query}")
        
        # 构建规划提示词
        prompt = self._build_planning_prompt(user_query)
        
        try:
            response = self.client.chat.completions.create(
                model=Config.MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            
            plan_text = response.choices[0].message.content
            logger.debug(f"规划结果: {plan_text}")
            
            # 解析规划结果，生成任务列表
            tasks = self._parse_plan(plan_text, user_query)
            
            return {
                "status": "success",
                "plan_text": plan_text,
                "tasks": tasks
            }
        except Exception as e:
            logger.error(f"规划失败: {str(e)}")
            return {
                "status": "failed",
                "error": str(e)
            }
    
    def _build_planning_prompt(self, query: str) -> str:
        """构建规划提示词"""
        return f"""你是一个芯片设计的任务规划专家。用户提出了以下需求：

"{query}"

请分析这个需求，并将其分解为具体的执行任务。每个任务应该属于以下类型之一：
- analyze: 分析芯片架构和设计特性（调用 analyze_chip_architecture 工具）
- optimize: 优化芯片设计参数（调用 design_optimization 工具）
- verify: 验证设计方案（调用 verify_design 工具）
- estimate: 估算成本和良率（调用 estimate_yield_and_cost 工具）
- select_process: 选择合适的制造工艺（调用 suggest_manufacturing_process 工具）
- check_specs: 查询芯片规格（调用 check_chip_specifications 工具）

请以以下JSON格式返回任务计划：
{{
    "main_query": "用户的主要问题",
    "analysis": "对问题的分析",
    "tasks": [
        {{
            "id": "task_1",
            "name": "任务名称",
            "type": "analyze|optimize|verify|estimate|select_process|check_specs",
            "description": "任务描述",
            "parameters": {{"key": "value"}},
            "order": 1
        }}
    ],
    "reasoning": "为什么这样规划的原因"
}}

重要：参数中应该包含执行这个任务所需的所有信息。"""
    
    def _parse_plan(self, plan_text: str, query: str) -> List[Dict[str, Any]]:
        """解析规划结果生成任务列表"""
        try:
            # 尝试从文本中提取JSON
            start = plan_text.find('{')
            end = plan_text.rfind('}') + 1
            if start >= 0 and end > start:
                json_text = plan_text[start:end]
                plan_data = json.loads(json_text)
            else:
                # 如果无法解析，创建默认任务
                logger.warning("无法解析规划结果，使用默认任务")
                plan_data = {
                    "tasks": [{
                        "name": "综合分析",
                        "type": "analyze",
                        "description": query,
                        "parameters": {"query": query}
                    }]
                }
            
            # 转换为Task对象列表
            tasks = []
            for task_data in plan_data.get("tasks", []):
                task_id = task_data.get("id", f"task_{uuid.uuid4().hex[:8]}")
                task = Task(
                    task_id=task_id,
                    name=task_data.get("name", "未命名任务"),
                    description=task_data.get("description", ""),
                    task_type=task_data.get("type", "analyze"),
                    parameters=task_data.get("parameters", {"query": query})
                )
                tasks.append(task)
            
            return tasks
        except json.JSONDecodeError:
            logger.warning("JSON解析失败，返回单个默认任务")
            return [{
                "task_id": f"task_{uuid.uuid4().hex[:8]}",
                "name": "综合分析",
                "description": query,
                "type": "analyze",
                "parameters": {"query": query}
            }]
    
    def create_plan_from_query(self, query: str) -> Plan:
        """从用户查询创建执行计划"""
        logger.info(f"从查询创建计划: {query[:50]}...")
        
        # 创建规划任务
        planning_task = Task(
            task_id=f"planning_{uuid.uuid4().hex[:8]}",
            name="制定执行计划",
            description=f"为用户查询制定执行计划: {query}",
            task_type="planner",
            parameters={"query": query}
        )
        
        # 执行规划
        result = self.execute(planning_task)
        
        if result["status"] == "failed":
            logger.error(f"规划失败: {result.get('error')}")
            # 返回默认计划
            default_task = Task(
                task_id=f"task_{uuid.uuid4().hex[:8]}",
                name="综合分析",
                description=query,
                task_type="analyze",
                parameters={"query": query}
            )
            plan = Plan(
                plan_id=f"plan_{uuid.uuid4().hex[:8]}",
                user_query=query,
                tasks=[default_task],
                execution_order=[default_task.task_id]
            )
            return plan
        
        # 从结果中提取任务
        tasks = result.get("tasks", [])
        if isinstance(tasks, list) and len(tasks) > 0 and isinstance(tasks[0], dict):
            # 转换字典为Task对象
            task_objects = []
            for task_dict in tasks:
                if isinstance(task_dict, dict):
                    task = Task(
                        task_id=task_dict.get("task_id", f"task_{uuid.uuid4().hex[:8]}"),
                        name=task_dict.get("name", ""),
                        description=task_dict.get("description", ""),
                        task_type=task_dict.get("type", "analyze"),
                        parameters=task_dict.get("parameters", {})
                    )
                    task_objects.append(task)
            tasks = task_objects
        
        # 按顺序排列任务
        execution_order = [task.task_id if isinstance(task, Task) else task.get("task_id") 
                          for task in tasks]
        
        # 创建执行计划
        plan = Plan(
            plan_id=f"plan_{uuid.uuid4().hex[:8]}",
            user_query=query,
            tasks=tasks,
            execution_order=execution_order,
            metadata={
                "plan_text": result.get("plan_text", ""),
                "reasoning": result.get("reasoning", "")
            }
        )
        
        logger.info(f"创建执行计划: {plan.plan_id}, 包含 {len(tasks)} 个任务")
        return plan
