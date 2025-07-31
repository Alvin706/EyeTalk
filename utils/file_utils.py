"""
文件操作工具模块
提供配置文件读写、数据持久化等功能
"""

import json
import os
from typing import Dict, Any, Optional
from utils.logger import get_logger

logger = get_logger(__name__)


def load_json(file_path: str) -> Optional[Dict[str, Any]]:
    """
    加载JSON文件
    
    Args:
        file_path: 文件路径
    
    Returns:
        JSON数据字典，失败时返回None
    """
    try:
        if not os.path.exists(file_path):
            logger.warning(f"JSON文件不存在: {file_path}")
            return None
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        logger.info(f"成功加载JSON文件: {file_path}")
        return data
    
    except json.JSONDecodeError as e:
        logger.error(f"JSON文件格式错误 {file_path}: {e}")
        return None
    except Exception as e:
        logger.error(f"加载JSON文件失败 {file_path}: {e}")
        return None


def save_json(data: Dict[str, Any], file_path: str) -> bool:
    """
    保存数据到JSON文件
    
    Args:
        data: 要保存的数据
        file_path: 文件路径
    
    Returns:
        是否保存成功
    """
    try:
        # 确保目录存在
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"成功保存JSON文件: {file_path}")
        return True
    
    except Exception as e:
        logger.error(f"保存JSON文件失败 {file_path}: {e}")
        return False


def load_calibration_data(file_path: str) -> Optional[Dict[str, Any]]:
    """
    加载校准数据
    
    Args:
        file_path: 校准数据文件路径
    
    Returns:
        校准数据字典
    """
    data = load_json(file_path)
    if data is None:
        logger.info("校准数据不存在，将使用默认设置")
        return {
            "is_calibrated": False,
            "calibration_points": [],
            "transform_matrix": None,
            "accuracy": 0.0,
            "timestamp": None
        }
    
    return data


def save_calibration_data(calibration_data: Dict[str, Any], file_path: str) -> bool:
    """
    保存校准数据
    
    Args:
        calibration_data: 校准数据
        file_path: 文件路径
    
    Returns:
        是否保存成功
    """
    import time
    calibration_data["timestamp"] = time.time()
    return save_json(calibration_data, file_path)


def load_dictionary(dict_type: str = "pinyin") -> Optional[Dict[str, Any]]:
    """
    加载词典数据
    
    Args:
        dict_type: 词典类型 ("pinyin" 或 "single_letter")
    
    Returns:
        词典数据
    """
    if dict_type == "pinyin":
        # 优先使用增强词库，如果不存在则使用原始词库
        enhanced_path = os.path.join("data", "enhanced_pinyin_dict.json")
        if os.path.exists(enhanced_path):
            file_path = enhanced_path
        else:
            file_path = os.path.join("data", "pinyin_dict.json")
    elif dict_type == "single_letter":
        file_path = os.path.join("data", "single_letter_predictions.json")
    else:
        logger.error(f"未知的词典类型: {dict_type}")
        return None
    
    return load_json(file_path)


def ensure_directory_exists(directory: str) -> bool:
    """
    确保目录存在，不存在则创建
    
    Args:
        directory: 目录路径
    
    Returns:
        是否成功
    """
    try:
        os.makedirs(directory, exist_ok=True)
        return True
    except Exception as e:
        logger.error(f"创建目录失败 {directory}: {e}")
        return False


def get_file_size(file_path: str) -> int:
    """
    获取文件大小
    
    Args:
        file_path: 文件路径
    
    Returns:
        文件大小（字节），文件不存在返回0
    """
    try:
        return os.path.getsize(file_path)
    except:
        return 0


def backup_file(file_path: str, backup_suffix: str = ".bak") -> bool:
    """
    备份文件
    
    Args:
        file_path: 原文件路径
        backup_suffix: 备份文件后缀
    
    Returns:
        是否备份成功
    """
    try:
        if not os.path.exists(file_path):
            return False
        
        backup_path = file_path + backup_suffix
        
        import shutil
        shutil.copy2(file_path, backup_path)
        
        logger.info(f"文件备份成功: {file_path} -> {backup_path}")
        return True
    
    except Exception as e:
        logger.error(f"文件备份失败 {file_path}: {e}")
        return False


def clean_temp_files(temp_dir: str = "temp") -> bool:
    """
    清理临时文件
    
    Args:
        temp_dir: 临时文件目录
    
    Returns:
        是否清理成功
    """
    try:
        if not os.path.exists(temp_dir):
            return True
        
        import shutil
        shutil.rmtree(temp_dir)
        os.makedirs(temp_dir, exist_ok=True)
        
        logger.info(f"临时文件清理完成: {temp_dir}")
        return True
    
    except Exception as e:
        logger.error(f"清理临时文件失败 {temp_dir}: {e}")
        return False


def read_text_file(file_path: str) -> Optional[str]:
    """
    读取文本文件
    
    Args:
        file_path: 文件路径
    
    Returns:
        文件内容，失败时返回None
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return content
    except Exception as e:
        logger.error(f"读取文本文件失败 {file_path}: {e}")
        return None


def write_text_file(content: str, file_path: str) -> bool:
    """
    写入文本文件
    
    Args:
        content: 文件内容
        file_path: 文件路径
    
    Returns:
        是否写入成功
    """
    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"文本文件写入成功: {file_path}")
        return True
    
    except Exception as e:
        logger.error(f"写入文本文件失败 {file_path}: {e}")
        return False
