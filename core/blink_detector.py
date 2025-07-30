"""
眨眼检测模块
基于EAR (Eye Aspect Ratio) 算法实现眨眼检测
区分自然眨眼与命令眨眼
"""

import time
from typing import List, Tuple, Optional, Dict, Any
from collections import deque

from config.settings import BLINK_CONFIG
from utils.logger import get_logger
from utils.math_utils import calculate_ear

logger = get_logger(__name__)


class BlinkDetector:
    """眨眼检测器"""
    
    def __init__(self):
        """初始化眨眼检测器"""
        self.ear_threshold = BLINK_CONFIG["ear_threshold"]
        self.consecutive_frames = BLINK_CONFIG["consecutive_frames"]
        self.blink_duration_min = BLINK_CONFIG["blink_duration_min"]
        self.blink_duration_max = BLINK_CONFIG["blink_duration_max"]
        self.command_blink_duration = BLINK_CONFIG["command_blink_duration"]
        
        # 状态变量
        self.ear_history = deque(maxlen=30)  # 保存最近30帧的EAR值
        self.blink_counter = 0  # 连续眨眼帧计数
        self.is_blinking = False  # 当前是否在眨眼
        self.blink_start_time = None  # 眨眼开始时间
        self.last_blink_time = 0  # 上次眨眼时间
        
        # 统计信息
        self.total_blinks = 0
        self.command_blinks = 0
        self.natural_blinks = 0
        
        logger.info("眨眼检测器初始化完成")
    
    def calculate_eyes_ear(self, left_eye_points: List[Tuple[int, int]], 
                          right_eye_points: List[Tuple[int, int]]) -> float:
        """
        计算双眼的平均EAR值
        
        Args:
            left_eye_points: 左眼关键点列表
            right_eye_points: 右眼关键点列表
        
        Returns:
            平均EAR值
        """
        try:
            # 计算左眼EAR
            left_ear = calculate_ear(left_eye_points)
            
            # 计算右眼EAR
            right_ear = calculate_ear(right_eye_points)
            
            # 返回平均值
            avg_ear = (left_ear + right_ear) / 2.0
            
            return avg_ear
            
        except Exception as e:
            logger.error(f"EAR计算失败: {e}")
            return 0.3  # 返回默认值
    
    def update_ear_history(self, ear_value: float):
        """
        更新EAR历史记录
        
        Args:
            ear_value: 当前EAR值
        """
        self.ear_history.append(ear_value)
    
    def get_ear_statistics(self) -> Dict[str, float]:
        """
        获取EAR统计信息
        
        Returns:
            EAR统计字典
        """
        if not self.ear_history:
            return {"mean": 0.3, "std": 0.0, "min": 0.0, "max": 0.0}
        
        ear_list = list(self.ear_history)
        mean_ear = sum(ear_list) / len(ear_list)
        
        # 计算标准差
        variance = sum((x - mean_ear) ** 2 for x in ear_list) / len(ear_list)
        std_ear = variance ** 0.5
        
        return {
            "mean": mean_ear,
            "std": std_ear,
            "min": min(ear_list),
            "max": max(ear_list)
        }
    
    def detect_blink(self, left_eye_points: List[Tuple[int, int]], 
                    right_eye_points: List[Tuple[int, int]]) -> Dict[str, Any]:
        """
        检测眨眼事件
        
        Args:
            left_eye_points: 左眼关键点列表
            right_eye_points: 右眼关键点列表
        
        Returns:
            眨眼检测结果字典
        """
        current_time = time.time()
        
        # 计算当前EAR值
        current_ear = self.calculate_eyes_ear(left_eye_points, right_eye_points)
        
        # 更新EAR历史
        self.update_ear_history(current_ear)
        
        # 初始化结果
        result = {
            "is_blinking": False,
            "blink_detected": False,
            "blink_type": None,  # "natural" 或 "command"
            "blink_duration": 0.0,
            "current_ear": current_ear,
            "ear_threshold": self.ear_threshold,
            "confidence": 0.0
        }
        
        # 检测眨眼状态
        if current_ear < self.ear_threshold:
            # EAR值低于阈值，可能在眨眼
            self.blink_counter += 1
            
            if not self.is_blinking and self.blink_counter >= self.consecutive_frames:
                # 开始眨眼
                self.is_blinking = True
                self.blink_start_time = current_time
                logger.debug("检测到眨眼开始")
            
            result["is_blinking"] = self.is_blinking
            
        else:
            # EAR值高于阈值，眼睛睁开
            if self.is_blinking:
                # 眨眼结束
                blink_duration = current_time - self.blink_start_time
                
                # 判断是否为有效眨眼
                if (self.blink_duration_min <= blink_duration <= self.blink_duration_max or
                    blink_duration >= self.command_blink_duration):
                    
                    # 有效眨眼
                    self.total_blinks += 1
                    self.last_blink_time = current_time
                    
                    # 判断眨眼类型
                    if blink_duration >= self.command_blink_duration:
                        blink_type = "command"
                        self.command_blinks += 1
                        logger.info(f"检测到命令眨眼，持续时间: {blink_duration:.2f}秒")
                    else:
                        blink_type = "natural"
                        self.natural_blinks += 1
                        logger.debug(f"检测到自然眨眼，持续时间: {blink_duration:.2f}秒")
                    
                    # 计算置信度
                    confidence = min(1.0, blink_duration / self.blink_duration_max)
                    
                    result.update({
                        "blink_detected": True,
                        "blink_type": blink_type,
                        "blink_duration": blink_duration,
                        "confidence": confidence
                    })
                
                # 重置状态
                self.is_blinking = False
                self.blink_start_time = None
            
            # 重置计数器
            self.blink_counter = 0
        
        return result
    
    def is_command_blink_ready(self) -> bool:
        """
        检查是否准备好接收命令眨眼
        避免连续误触发
        
        Returns:
            是否准备好
        """
        current_time = time.time()
        return current_time - self.last_blink_time > 1.0  # 1秒冷却时间
    
    def calibrate_threshold(self, calibration_samples: List[float]) -> bool:
        """
        根据校准样本自动调整EAR阈值
        
        Args:
            calibration_samples: 校准期间收集的EAR样本
        
        Returns:
            是否校准成功
        """
        try:
            if len(calibration_samples) < 30:
                logger.warning("校准样本不足，使用默认阈值")
                return False
            
            # 计算统计信息
            mean_ear = sum(calibration_samples) / len(calibration_samples)
            variance = sum((x - mean_ear) ** 2 for x in calibration_samples) / len(calibration_samples)
            std_ear = variance ** 0.5
            
            # 设置阈值为均值减去1.5倍标准差
            new_threshold = mean_ear - 1.5 * std_ear
            
            # 确保阈值在合理范围内
            new_threshold = max(0.15, min(0.35, new_threshold))
            
            self.ear_threshold = new_threshold
            
            logger.info(f"EAR阈值校准完成: {new_threshold:.3f} (均值: {mean_ear:.3f}, 标准差: {std_ear:.3f})")
            return True
            
        except Exception as e:
            logger.error(f"EAR阈值校准失败: {e}")
            return False
    
    def get_blink_statistics(self) -> Dict[str, Any]:
        """
        获取眨眼统计信息
        
        Returns:
            统计信息字典
        """
        return {
            "total_blinks": self.total_blinks,
            "command_blinks": self.command_blinks,
            "natural_blinks": self.natural_blinks,
            "current_threshold": self.ear_threshold,
            "ear_history_length": len(self.ear_history),
            "last_blink_time": self.last_blink_time
        }
    
    def reset_statistics(self):
        """重置统计信息"""
        self.total_blinks = 0
        self.command_blinks = 0
        self.natural_blinks = 0
        self.ear_history.clear()
        logger.info("眨眼统计信息已重置")
    
    def set_sensitivity(self, sensitivity: float):
        """
        设置检测灵敏度
        
        Args:
            sensitivity: 灵敏度 (0.0-1.0)，越高越敏感
        """
        # 根据灵敏度调整阈值
        base_threshold = 0.25
        threshold_range = 0.1
        
        self.ear_threshold = base_threshold - (sensitivity - 0.5) * threshold_range
        self.ear_threshold = max(0.15, min(0.35, self.ear_threshold))
        
        logger.info(f"眨眼检测灵敏度已设置为 {sensitivity:.2f}，阈值: {self.ear_threshold:.3f}")
    
    def get_debug_info(self) -> Dict[str, Any]:
        """
        获取调试信息
        
        Returns:
            调试信息字典
        """
        ear_stats = self.get_ear_statistics()
        blink_stats = self.get_blink_statistics()
        
        return {
            "current_state": {
                "is_blinking": self.is_blinking,
                "blink_counter": self.blink_counter,
                "blink_start_time": self.blink_start_time
            },
            "ear_statistics": ear_stats,
            "blink_statistics": blink_stats,
            "configuration": {
                "ear_threshold": self.ear_threshold,
                "consecutive_frames": self.consecutive_frames,
                "blink_duration_min": self.blink_duration_min,
                "blink_duration_max": self.blink_duration_max,
                "command_blink_duration": self.command_blink_duration
            }
        }
