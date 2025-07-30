"""
校准系统模块
实现眼动追踪的校准功能，建立眼球-屏幕映射模型
"""

import time
import numpy as np
from typing import List, Tuple, Dict, Any, Optional
from collections import defaultdict

from config.settings import CALIBRATION_CONFIG, UI_CONFIG
from utils.logger import get_logger
from utils.math_utils import calculate_distance, calculate_calibration_accuracy
from utils.file_utils import save_calibration_data, load_calibration_data

logger = get_logger(__name__)


class CalibrationSystem:
    """校准系统"""
    
    def __init__(self):
        """初始化校准系统"""
        self.calibration_points = CALIBRATION_CONFIG["calibration_points"]
        self.calibration_duration = CALIBRATION_CONFIG["calibration_duration"]
        self.validation_threshold = CALIBRATION_CONFIG["validation_threshold"]
        self.min_samples = CALIBRATION_CONFIG["min_samples"]
        
        # 校准状态
        self.is_calibrating = False
        self.current_point_index = 0
        self.calibration_start_time = None
        self.point_start_time = None
        
        # 校准数据
        self.calibration_data = {
            "is_calibrated": False,
            "calibration_points": [],
            "gaze_samples": defaultdict(list),
            "transform_matrix": None,
            "accuracy": 0.0,
            "timestamp": None
        }
        
        # 屏幕尺寸
        self.screen_width = UI_CONFIG["window_width"]
        self.screen_height = UI_CONFIG["window_height"]
        
        logger.info("校准系统初始化完成")
    
    def start_calibration(self, screen_width: int = None, screen_height: int = None) -> bool:
        """
        开始校准过程
        
        Args:
            screen_width: 屏幕宽度
            screen_height: 屏幕高度
        
        Returns:
            是否成功开始校准
        """
        try:
            if screen_width:
                self.screen_width = screen_width
            if screen_height:
                self.screen_height = screen_height
            
            # 重置校准状态
            self.is_calibrating = True
            self.current_point_index = 0
            self.calibration_start_time = time.time()
            self.point_start_time = time.time()
            
            # 清空之前的数据
            self.calibration_data = {
                "is_calibrated": False,
                "calibration_points": [],
                "gaze_samples": defaultdict(list),
                "transform_matrix": None,
                "accuracy": 0.0,
                "timestamp": None
            }
            
            # 计算屏幕上的校准点坐标
            self._calculate_screen_points()
            
            logger.info(f"开始校准，共{len(self.calibration_points)}个校准点")
            return True
            
        except Exception as e:
            logger.error(f"开始校准失败: {e}")
            return False
    
    def _calculate_screen_points(self):
        """计算屏幕上的校准点坐标"""
        screen_points = []
        
        for rel_x, rel_y in self.calibration_points:
            screen_x = int(rel_x * self.screen_width)
            screen_y = int(rel_y * self.screen_height)
            screen_points.append((screen_x, screen_y))
        
        self.calibration_data["calibration_points"] = screen_points
        logger.debug(f"计算得到校准点坐标: {screen_points}")
    
    def get_current_calibration_point(self) -> Optional[Tuple[int, int]]:
        """
        获取当前校准点坐标
        
        Returns:
            当前校准点坐标，校准结束时返回None
        """
        if not self.is_calibrating or self.current_point_index >= len(self.calibration_data["calibration_points"]):
            return None
        
        return self.calibration_data["calibration_points"][self.current_point_index]
    
    def get_calibration_progress(self) -> Dict[str, Any]:
        """
        获取校准进度信息
        
        Returns:
            校准进度字典
        """
        if not self.is_calibrating:
            return {
                "is_calibrating": False,
                "current_point": None,
                "progress": 1.0,
                "point_progress": 1.0,
                "remaining_time": 0.0
            }
        
        current_point = self.get_current_calibration_point()
        overall_progress = self.current_point_index / len(self.calibration_data["calibration_points"])
        
        # 计算当前点的进度
        if self.point_start_time:
            elapsed_time = time.time() - self.point_start_time
            point_progress = min(1.0, elapsed_time / self.calibration_duration)
            remaining_time = max(0.0, self.calibration_duration - elapsed_time)
        else:
            point_progress = 0.0
            remaining_time = self.calibration_duration
        
        return {
            "is_calibrating": True,
            "current_point": current_point,
            "current_point_index": self.current_point_index,
            "total_points": len(self.calibration_data["calibration_points"]),
            "progress": overall_progress,
            "point_progress": point_progress,
            "remaining_time": remaining_time
        }
    
    def add_gaze_sample(self, gaze_point: Tuple[int, int]) -> bool:
        """
        添加注视样本数据
        
        Args:
            gaze_point: 注视点坐标
        
        Returns:
            是否成功添加
        """
        if not self.is_calibrating:
            return False
        
        current_point = self.get_current_calibration_point()
        if current_point is None:
            return False
        
        # 添加样本到当前校准点
        point_key = f"point_{self.current_point_index}"
        self.calibration_data["gaze_samples"][point_key].append(gaze_point)
        
        return True
    
    def update_calibration(self, gaze_point: Tuple[int, int]) -> Dict[str, Any]:
        """
        更新校准过程
        
        Args:
            gaze_point: 当前注视点
        
        Returns:
            更新结果字典
        """
        if not self.is_calibrating:
            return {"status": "not_calibrating"}
        
        current_time = time.time()
        
        # 添加注视样本
        self.add_gaze_sample(gaze_point)
        
        # 检查当前点是否完成
        if current_time - self.point_start_time >= self.calibration_duration:
            point_key = f"point_{self.current_point_index}"
            sample_count = len(self.calibration_data["gaze_samples"][point_key])
            
            if sample_count >= self.min_samples:
                logger.info(f"校准点 {self.current_point_index + 1} 完成，采集样本: {sample_count}")
                
                # 移动到下一个点
                self.current_point_index += 1
                self.point_start_time = current_time
                
                # 检查是否完成所有点
                if self.current_point_index >= len(self.calibration_data["calibration_points"]):
                    return self._finish_calibration()
                
                return {"status": "point_completed", "next_point": self.get_current_calibration_point()}
            else:
                logger.warning(f"校准点 {self.current_point_index + 1} 样本不足，重新开始")
                self.point_start_time = current_time
                return {"status": "insufficient_samples"}
        
        return {"status": "collecting"}
    
    def _finish_calibration(self) -> Dict[str, Any]:
        """
        完成校准过程
        
        Returns:
            校准结果字典
        """
        try:
            logger.info("开始计算校准变换矩阵")
            
            # 计算变换矩阵
            success = self._calculate_transform_matrix()
            
            if success:
                # 验证校准精度
                accuracy = self._validate_calibration()
                
                self.calibration_data.update({
                    "is_calibrated": True,
                    "accuracy": accuracy,
                    "timestamp": time.time()
                })
                
                self.is_calibrating = False
                
                logger.info(f"校准完成，精度: {accuracy:.2f} 像素")
                
                return {
                    "status": "completed",
                    "accuracy": accuracy,
                    "success": accuracy < self.validation_threshold
                }
            else:
                logger.error("校准失败：无法计算变换矩阵")
                return {"status": "failed", "error": "transform_calculation_failed"}
                
        except Exception as e:
            logger.error(f"完成校准时发生错误: {e}")
            return {"status": "failed", "error": str(e)}
    
    def _calculate_transform_matrix(self) -> bool:
        """
        计算注视点到屏幕坐标的变换矩阵
        
        Returns:
            是否计算成功
        """
        try:
            screen_points = []
            gaze_points = []
            
            # 收集所有有效的校准数据
            for i, screen_point in enumerate(self.calibration_data["calibration_points"]):
                point_key = f"point_{i}"
                samples = self.calibration_data["gaze_samples"][point_key]
                
                if len(samples) >= self.min_samples:
                    # 计算该点的平均注视位置
                    avg_gaze_x = sum(p[0] for p in samples) / len(samples)
                    avg_gaze_y = sum(p[1] for p in samples) / len(samples)
                    
                    screen_points.append(screen_point)
                    gaze_points.append((avg_gaze_x, avg_gaze_y))
            
            if len(screen_points) < 4:
                logger.error("有效校准点不足，至少需要4个点")
                return False
            
            # 使用最小二乘法计算仿射变换矩阵
            # 简化版本：使用线性变换
            gaze_array = np.array([[p[0], p[1], 1] for p in gaze_points])
            screen_array = np.array(screen_points)
            
            # 计算变换矩阵 (2x3)
            transform_matrix = np.linalg.lstsq(gaze_array, screen_array, rcond=None)[0]
            
            self.calibration_data["transform_matrix"] = transform_matrix.tolist()
            
            logger.info("变换矩阵计算完成")
            return True
            
        except Exception as e:
            logger.error(f"计算变换矩阵失败: {e}")
            return False
    
    def _validate_calibration(self) -> float:
        """
        验证校准精度
        
        Returns:
            平均误差距离（像素）
        """
        try:
            if self.calibration_data["transform_matrix"] is None:
                return float('inf')
            
            transform_matrix = np.array(self.calibration_data["transform_matrix"])
            total_error = 0.0
            valid_points = 0
            
            for i, screen_point in enumerate(self.calibration_data["calibration_points"]):
                point_key = f"point_{i}"
                samples = self.calibration_data["gaze_samples"][point_key]
                
                if len(samples) >= self.min_samples:
                    # 计算平均注视位置
                    avg_gaze_x = sum(p[0] for p in samples) / len(samples)
                    avg_gaze_y = sum(p[1] for p in samples) / len(samples)
                    
                    # 使用变换矩阵预测屏幕坐标
                    gaze_vector = np.array([avg_gaze_x, avg_gaze_y, 1])
                    predicted_point = transform_matrix.T @ gaze_vector
                    
                    # 计算误差
                    error = calculate_distance(screen_point, tuple(predicted_point))
                    total_error += error
                    valid_points += 1
            
            if valid_points == 0:
                return float('inf')
            
            return total_error / valid_points
            
        except Exception as e:
            logger.error(f"验证校准精度失败: {e}")
            return float('inf')
    
    def apply_calibration(self, gaze_point: Tuple[int, int]) -> Tuple[int, int]:
        """
        应用校准变换到注视点
        
        Args:
            gaze_point: 原始注视点
        
        Returns:
            校准后的屏幕坐标
        """
        if not self.calibration_data["is_calibrated"] or self.calibration_data["transform_matrix"] is None:
            return gaze_point
        
        try:
            transform_matrix = np.array(self.calibration_data["transform_matrix"])
            gaze_vector = np.array([gaze_point[0], gaze_point[1], 1])
            
            calibrated_point = transform_matrix.T @ gaze_vector
            
            # 确保坐标在屏幕范围内
            x = max(0, min(int(calibrated_point[0]), self.screen_width - 1))
            y = max(0, min(int(calibrated_point[1]), self.screen_height - 1))
            
            return (x, y)
            
        except Exception as e:
            logger.error(f"应用校准变换失败: {e}")
            return gaze_point
    
    def save_calibration(self, file_path: str) -> bool:
        """
        保存校准数据到文件
        
        Args:
            file_path: 文件路径
        
        Returns:
            是否保存成功
        """
        # 转换defaultdict为普通dict以便JSON序列化
        save_data = dict(self.calibration_data)
        save_data["gaze_samples"] = dict(save_data["gaze_samples"])
        
        return save_calibration_data(save_data, file_path)
    
    def load_calibration(self, file_path: str) -> bool:
        """
        从文件加载校准数据
        
        Args:
            file_path: 文件路径
        
        Returns:
            是否加载成功
        """
        try:
            data = load_calibration_data(file_path)
            if data and data.get("is_calibrated", False):
                self.calibration_data = data
                # 转换回defaultdict
                if "gaze_samples" in data:
                    self.calibration_data["gaze_samples"] = defaultdict(list, data["gaze_samples"])
                
                logger.info(f"校准数据加载成功，精度: {data.get('accuracy', 0):.2f} 像素")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"加载校准数据失败: {e}")
            return False
    
    def is_calibrated(self) -> bool:
        """检查是否已校准"""
        return self.calibration_data.get("is_calibrated", False)
    
    def get_calibration_info(self) -> Dict[str, Any]:
        """获取校准信息"""
        return {
            "is_calibrated": self.is_calibrated(),
            "accuracy": self.calibration_data.get("accuracy", 0.0),
            "timestamp": self.calibration_data.get("timestamp"),
            "points_count": len(self.calibration_data.get("calibration_points", []))
        }
