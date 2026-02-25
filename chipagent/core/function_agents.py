"""
功能Agent - 具体的芯片设计分析和优化Agent
"""

import json
from typing import Dict, Any
from openai import OpenAI
from chipagent.logging_config import LoggerManager
from chipagent.core.base_agent import BaseAgent, Task
from chipagent.core.config import Config
from chipagent.tools.registry import BaseToolRegistry
from chipagent.tools.basic_tools import (
    CheckChipSpecifications, DesignOptimization, GenerateTestPlan, VerifyDesign
)
from chipagent.tools.advanced_tools import (
    AnalyzeChipArchitecture, SuggestManufacturingProcess,
    DesignMemorySubsystem, EstimateYieldAndCost
)

logger = LoggerManager.get_logger("core.function_agents")


class AnalyzerAgent(BaseAgent):
    """分析Agent - 分析芯片架构和设计特性"""
    
    def __init__(self):
        super().__init__(
            name="Analyzer",
            description="分析芯片架构、性能和设计特性",
            agent_type="analyze"
        )
        self.tool = AnalyzeChipArchitecture()
    
    def execute(self, task: Task) -> Dict[str, Any]:
        """执行分析任务"""
        logger.info(f"执行分析任务: {task.name}")
        
        try:
            params = task.parameters
            chip_name = params.get("chip_name", "Apple M1")
            analysis_type = params.get("analysis_type", "performance")
            
            result = self.tool.execute(
                chip_name=chip_name,
                analysis_type=analysis_type
            )
            
            logger.info(f"分析完成: {chip_name}")
            return result
        except Exception as e:
            logger.error(f"分析失败: {str(e)}")
            return {"status": "failed", "error": str(e)}


class OptimizerAgent(BaseAgent):
    """优化Agent - 提供设计优化建议"""
    
    def __init__(self):
        super().__init__(
            name="Optimizer",
            description="提供芯片设计优化建议",
            agent_type="optimize"
        )
        self.tool = DesignOptimization()
        self.client = OpenAI(
            api_key=Config.API_KEY,
            base_url=Config.API_BASE
        )
    
    def execute(self, task: Task) -> Dict[str, Any]:
        """执行优化任务"""
        logger.info(f"执行优化任务: {task.name}")
        
        try:
            params = task.parameters
            
            # 如果是查询而非具体优化参数
            if "query" in params and len(params) == 1:
                return self._ai_optimize(params["query"])
            
            optimization_type = params.get("optimization_type", "power")
            current_spec = params.get("current_spec", "未指定")
            
            result = self.tool.execute(
                optimization_type=optimization_type,
                current_spec=current_spec
            )
            
            logger.info(f"优化完成: {optimization_type}")
            return result
        except Exception as e:
            logger.error(f"优化失败: {str(e)}")
            return {"status": "failed", "error": str(e)}
    
    def _ai_optimize(self, query: str) -> Dict[str, Any]:
        """使用AI生成优化建议"""
        prompt = f"""作为芯片设计专家，请为以下设计问题提供优化建议：

{query}

请提供：
1. 问题分析
2. 优化策略（至少3条）
3. 预期效果
4. 实现难度评估"""
        
        response = self.client.chat.completions.create(
            model=Config.MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )
        
        return {
            "status": "success",
            "optimization_suggestions": response.choices[0].message.content
        }


class VerifierAgent(BaseAgent):
    """验证Agent - 设计验证和测试计划"""
    
    def __init__(self):
        super().__init__(
            name="Verifier",
            description="设计验证、测试计划和验证方案",
            agent_type="verify"
        )
        self.verify_tool = VerifyDesign()
        self.test_tool = GenerateTestPlan()
    
    def execute(self, task: Task) -> Dict[str, Any]:
        """执行验证任务"""
        logger.info(f"执行验证任务: {task.name}")
        
        try:
            params = task.parameters
            
            results = {}
            
            # 生成测试计划
            if "chip_type" in params:
                test_result = self.test_tool.execute(
                    chip_type=params.get("chip_type", "通用芯片"),
                    test_scope=params.get("test_scope", "all")
                )
                results["test_plan"] = test_result
            
            # 验证设计
            if "design_file" in params or "verification_method" in params:
                verify_result = self.verify_tool.execute(
                    design_file=params.get("design_file", "芯片设计文件"),
                    verification_method=params.get("verification_method", "simulation")
                )
                results["verification"] = verify_result
            
            if not results:
                # 默认验证
                results = {
                    "test_plan": self.test_tool.execute(chip_type="通用芯片", test_scope="all"),
                    "verification": self.verify_tool.execute(
                        design_file="芯片设计",
                        verification_method="simulation"
                    )
                }
            
            logger.info(f"验证完成")
            return {
                "status": "success",
                "verification_results": results
            }
        except Exception as e:
            logger.error(f"验证失败: {str(e)}")
            return {"status": "failed", "error": str(e)}


class EstimatorAgent(BaseAgent):
    """评估Agent - 成本和良率评估"""
    
    def __init__(self):
        super().__init__(
            name="Estimator",
            description="芯片成本和良率评估",
            agent_type="estimate"
        )
        self.tool = EstimateYieldAndCost()
    
    def execute(self, task: Task) -> Dict[str, Any]:
        """执行评估任务"""
        logger.info(f"执行评估任务: {task.name}")
        
        try:
            params = task.parameters
            
            result = self.tool.execute(
                die_size=params.get("die_size", "100mm²"),
                process_node=params.get("process_node", "5nm"),
                defect_density=params.get("defect_density", "中")
            )
            
            logger.info(f"评估完成")
            return result
        except Exception as e:
            logger.error(f"评估失败: {str(e)}")
            return {"status": "failed", "error": str(e)}


class ProcessSelectorAgent(BaseAgent):
    """工艺选择Agent - 工艺节点推荐"""
    
    def __init__(self):
        super().__init__(
            name="ProcessSelector",
            description="推荐合适的制造工艺",
            agent_type="select_process"
        )
        self.tool = SuggestManufacturingProcess()
    
    def execute(self, task: Task) -> Dict[str, Any]:
        """执行工艺选择任务"""
        logger.info(f"执行工艺选择任务: {task.name}")
        
        try:
            params = task.parameters
            
            result = self.tool.execute(
                target_power=params.get("target_power", "低"),
                target_performance=params.get("target_performance", "中"),
                volume=params.get("volume")
            )
            
            logger.info(f"工艺选择完成")
            return result
        except Exception as e:
            logger.error(f"工艺选择失败: {str(e)}")
            return {"status": "failed", "error": str(e)}


class SpecCheckerAgent(BaseAgent):
    """规格查询Agent - 查询芯片规格"""
    
    def __init__(self):
        super().__init__(
            name="SpecChecker",
            description="查询芯片规格参数",
            agent_type="check_specs"
        )
        self.tool = CheckChipSpecifications()
    
    def execute(self, task: Task) -> Dict[str, Any]:
        """执行规格查询任务"""
        logger.info(f"执行规格查询任务: {task.name}")
        
        try:
            params = task.parameters
            
            result = self.tool.execute(
                chip_name=params.get("chip_name", "Apple M1"),
                spec_type=params.get("spec_type", "all")
            )
            
            logger.info(f"规格查询完成: {params.get('chip_name')}")
            return result
        except Exception as e:
            logger.error(f"规格查询失败: {str(e)}")
            return {"status": "failed", "error": str(e)}
