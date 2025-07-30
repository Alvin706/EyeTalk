"""
日志系统模块
提供统一的日志记录功能
"""

import logging
import os
from logging.handlers import RotatingFileHandler
from config.settings import LOGGING_CONFIG, PATHS


class Logger:
    """日志管理器"""
    
    def __init__(self, name="EyeTalk"):
        self.name = name
        self.logger = logging.getLogger(name)
        self._setup_logger()
    
    def _setup_logger(self):
        """设置日志配置"""
        # 避免重复设置
        if self.logger.handlers:
            return
        
        self.logger.setLevel(logging.INFO)
        
        # 创建日志目录
        log_dir = os.path.dirname(LOGGING_CONFIG["log_file"])
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # 文件处理器
        file_handler = RotatingFileHandler(
            LOGGING_CONFIG["log_file"],
            maxBytes=LOGGING_CONFIG["max_file_size"],
            backupCount=LOGGING_CONFIG["backup_count"],
            encoding='utf-8'
        )
        file_handler.setLevel(logging.INFO)
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.DEBUG)
        
        # 格式化器
        formatter = logging.Formatter(LOGGING_CONFIG["format"])
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # 添加处理器
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def debug(self, message):
        """调试信息"""
        self.logger.debug(message)
    
    def info(self, message):
        """一般信息"""
        self.logger.info(message)
    
    def warning(self, message):
        """警告信息"""
        self.logger.warning(message)
    
    def error(self, message):
        """错误信息"""
        self.logger.error(message)
    
    def critical(self, message):
        """严重错误"""
        self.logger.critical(message)


# 全局日志实例
logger = Logger()


def get_logger(name=None):
    """获取日志实例"""
    if name:
        return Logger(name)
    return logger
