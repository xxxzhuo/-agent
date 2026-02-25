"""
日志系统配置
支持文件和控制台输出，可配置级别和格式
"""

import logging
import logging.handlers
import os
from pathlib import Path
from datetime import datetime


class LoggerManager:
    """日志管理器"""
    
    _instance = None
    _logger = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._logger is None:
            self._logger = self._setup_logger()
    
    @staticmethod
    def _setup_logger():
        """设置日志记录器"""
        logger = logging.getLogger("chipagent")
        logger.setLevel(logging.DEBUG)
        
        # 创建日志目录
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        # 日志格式
        formatter = logging.Formatter(
            '[%(asctime)s] [%(levelname)-8s] [%(name)s] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # 文件处理器（DEBUG级别）
        log_file = log_dir / f"chipagent_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
        # 控制台处理器（INFO级别）
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            '[%(levelname)-8s] %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
        
        return logger
    
    @classmethod
    def get_logger(cls, name=None):
        """获取日志记录器"""
        manager = cls()
        if name:
            return logging.getLogger(f"chipagent.{name}")
        return manager._logger
    
    @classmethod
    def set_level(cls, level):
        """设置日志级别"""
        manager = cls()
        manager._logger.setLevel(level)
    
    @classmethod
    def set_console_level(cls, level):
        """设置控制台输出级别"""
        manager = cls()
        for handler in manager._logger.handlers:
            if isinstance(handler, logging.StreamHandler) and not isinstance(handler, logging.FileHandler):
                handler.setLevel(level)


# 全局日志记录器
logger = LoggerManager.get_logger()
