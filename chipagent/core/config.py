"""
配置管理模块
处理API密钥、日志级别、模型设置等
"""

import os
from typing import Optional
from chipagent.logging_config import LoggerManager

logger = LoggerManager.get_logger("core.config")


class Config:
    """应用配置类"""
    
    # API配置
    API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
    API_BASE = "https://api.deepseek.com"
    MODEL = "deepseek-chat"
    API_TIMEOUT = 30
    MAX_RETRIES = 3
    
    # 日志配置
    LOG_LEVEL = "INFO"
    LOG_DIR = "logs"
    LOG_FILE_MAX_BYTES = 10 * 1024 * 1024  # 10MB
    LOG_FILE_BACKUP_COUNT = 5
    
    # 代理配置
    AGENT_MAX_ITERATIONS = 10
    AGENT_TEMPERATURE = 0.7
    
    # 工具配置
    TOOLS_ENABLED = True
    AUTO_REGISTER_TOOLS = True
    
    # 响应配置
    RESPONSE_TOKEN_LIMIT = 2000
    CONTEXT_WINDOW_SIZE = 4096
    
    @classmethod
    def validate(cls) -> bool:
        """验证配置"""
        logger.info("验证配置...")
        
        if not cls.API_KEY:
            logger.error("未设置DEEPSEEK_API_KEY环境变量")
            return False
        
        if not cls.MODEL:
            logger.error("未指定模型")
            return False
        
        logger.info("配置验证成功")
        return True
    
    @classmethod
    def get_api_config(cls) -> dict:
        """获取API配置"""
        return {
            "api_key": cls.API_KEY,
            "api_base": cls.API_BASE,
            "model": cls.MODEL,
            "timeout": cls.API_TIMEOUT,
            "max_retries": cls.MAX_RETRIES
        }
    
    @classmethod
    def get_logging_config(cls) -> dict:
        """获取日志配置"""
        return {
            "log_level": cls.LOG_LEVEL,
            "log_dir": cls.LOG_DIR,
            "max_bytes": cls.LOG_FILE_MAX_BYTES,
            "backup_count": cls.LOG_FILE_BACKUP_COUNT
        }
    
    @classmethod
    def get_agent_config(cls) -> dict:
        """获取代理配置"""
        return {
            "max_iterations": cls.AGENT_MAX_ITERATIONS,
            "temperature": cls.AGENT_TEMPERATURE,
            "token_limit": cls.RESPONSE_TOKEN_LIMIT
        }
    
    @classmethod
    def set_log_level(cls, level: str) -> None:
        """设置日志级别"""
        cls.LOG_LEVEL = level.upper()
        LoggerManager.set_level(level.upper())
        logger.info(f"日志级别已设置为: {cls.LOG_LEVEL}")
    
    @classmethod
    def set_api_key(cls, api_key: str) -> None:
        """设置API密钥"""
        cls.API_KEY = api_key
        logger.info("API密钥已更新")
    
    @classmethod
    def summary(cls) -> str:
        """配置摘要"""
        return f"""
=== 配置摘要 ===
API配置:
  - 模型: {cls.MODEL}
  - 基础URL: {cls.API_BASE}
  - API密钥: {'已设置' if cls.API_KEY else '未设置'}

日志配置:
  - 日志级别: {cls.LOG_LEVEL}
  - 日志目录: {cls.LOG_DIR}

代理配置:
  - 最大迭代次数: {cls.AGENT_MAX_ITERATIONS}
  - 温度参数: {cls.AGENT_TEMPERATURE}
        """
