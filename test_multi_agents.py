#!/usr/bin/env python3
"""
多Agent协作测试脚本
演示任务规划和多Agent执行功能
"""

import sys
sys.path.insert(0, '/root/chip_agent')

from chipagent import ChipAgent
from chipagent.logging_config import LoggerManager

logger = LoggerManager.get_logger("test_multi_agents")


def test_multi_agents():
    """测试多Agent协作功能"""
    logger.info("开始多Agent协作测试")
    
    # 初始化Agent
    agent = ChipAgent()
    
    # 测试查询
    test_queries = [
        "详细介绍Apple M1芯片的性能和功耗特点",
        "为一个5nm工艺的高性能芯片设计提供完整的优化和验证方案",
        "比较Apple M1和NVIDIA H100的设计特性"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{'='*60}")
        print(f"测试 {i}: {query}")
        print(f"{'='*60}\n")
        
        try:
            response = agent.chat_with_multi_agents(query)
            print(f"结果:\n{response}\n")
        except Exception as e:
            logger.error(f"测试失败: {str(e)}")
            print(f"错误: {str(e)}\n")


if __name__ == "__main__":
    test_multi_agents()
