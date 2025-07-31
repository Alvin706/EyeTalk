#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
摄像头模拟器
用于在没有摄像头的情况下测试视线检测功能
"""

import sys
import os
import numpy as np
import cv2
import time
import random
from typing import Optional, Tuple

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logger import get_logger

logger = get_logger(__name__)


class MockCamera:
    """摄像头模拟器"""
    
    def __init__(self, width: int = 640, height: int = 480):
        """
        初始化模拟摄像头
        
        Args:
            width: 图像宽度
            height: 图像高度
        """
        self.width = width
        self.height = height
        self.is_open = True
        self.frame_count = 0
        
        # 模拟的人脸位置（屏幕中心）
        self.face_center_x = width // 2
        self.face_center_y = height // 2
        
        # 模拟的注视点（会随时间变化）
        self.gaze_x = self.face_center_x
        self.gaze_y = self.face_center_y
        
        # 注视点移动参数
        self.gaze_speed = 2.0  # 像素/帧
        self.gaze_target_x = self.face_center_x
        self.gaze_target_y = self.face_center_y
        self.gaze_change_interval = 60  # 每60帧改变一次目标位置
        
        logger.info(f"模拟摄像头初始化完成，分辨率: {width}x{height}")
    
    def read(self) -> Tuple[bool, np.ndarray]:
        """
        读取一帧图像
        
        Returns:
            (success, frame): 成功标志和图像帧
        """
        if not self.is_open:
            return False, None
        
        try:
            # 创建空白图像
            frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
            frame.fill(128)  # 灰色背景
            
            # 更新注视点位置
            self._update_gaze_position()
            
            # 绘制模拟的人脸
            self._draw_mock_face(frame)
            
            # 绘制注视点
            self._draw_gaze_point(frame)
            
            # 添加一些随机噪声，模拟真实摄像头
            noise = np.random.normal(0, 5, frame.shape).astype(np.uint8)
            frame = cv2.add(frame, noise)
            
            self.frame_count += 1
            return True, frame
            
        except Exception as e:
            logger.error(f"模拟摄像头读取失败: {e}")
            return False, None
    
    def _update_gaze_position(self):
        """更新注视点位置"""
        # 每60帧改变一次目标位置
        if self.frame_count % self.gaze_change_interval == 0:
            # 随机选择新的目标位置
            self.gaze_target_x = random.randint(100, self.width - 100)
            self.gaze_target_y = random.randint(100, self.height - 100)
        
        # 平滑移动到目标位置
        dx = self.gaze_target_x - self.gaze_x
        dy = self.gaze_target_y - self.gaze_y
        
        if abs(dx) > 1:
            self.gaze_x += np.sign(dx) * min(self.gaze_speed, abs(dx))
        if abs(dy) > 1:
            self.gaze_y += np.sign(dy) * min(self.gaze_speed, abs(dy))
    
    def _draw_mock_face(self, frame: np.ndarray):
        """绘制模拟的人脸"""
        # 绘制人脸轮廓（椭圆形）
        cv2.ellipse(frame, 
                    (self.face_center_x, self.face_center_y),
                    (80, 100), 0, 0, 360, (255, 255, 255), 2)
        
        # 绘制左眼
        left_eye_x = self.face_center_x - 30
        left_eye_y = self.face_center_y - 20
        cv2.circle(frame, (left_eye_x, left_eye_y), 15, (255, 255, 255), 2)
        cv2.circle(frame, (left_eye_x, left_eye_y), 5, (0, 0, 0), -1)
        
        # 绘制右眼
        right_eye_x = self.face_center_x + 30
        right_eye_y = self.face_center_y - 20
        cv2.circle(frame, (right_eye_x, right_eye_y), 15, (255, 255, 255), 2)
        cv2.circle(frame, (right_eye_x, right_eye_y), 5, (0, 0, 0), -1)
        
        # 绘制鼻子
        nose_x = self.face_center_x
        nose_y = self.face_center_y + 10
        cv2.circle(frame, (nose_x, nose_y), 8, (255, 255, 255), 2)
        
        # 绘制嘴巴
        mouth_x = self.face_center_x
        mouth_y = self.face_center_y + 40
        cv2.ellipse(frame, 
                    (mouth_x, mouth_y),
                    (25, 10), 0, 0, 180, (255, 255, 255), 2)
    
    def _draw_gaze_point(self, frame: np.ndarray):
        """绘制注视点"""
        # 绘制注视点（红色圆圈）
        cv2.circle(frame, (int(self.gaze_x), int(self.gaze_y)), 10, (0, 0, 255), 2)
        cv2.circle(frame, (int(self.gaze_x), int(self.gaze_y)), 3, (0, 0, 255), -1)
        
        # 添加注视点标签
        cv2.putText(frame, f"Gaze: ({int(self.gaze_x)}, {int(self.gaze_y)})", 
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    
    def isOpened(self) -> bool:
        """检查摄像头是否打开"""
        return self.is_open
    
    def release(self):
        """释放摄像头资源"""
        self.is_open = False
        logger.info("模拟摄像头已释放")
    
    def set(self, prop_id: int, value: float) -> bool:
        """设置摄像头属性（模拟）"""
        return True
    
    def get(self, prop_id: int) -> float:
        """获取摄像头属性（模拟）"""
        if prop_id == cv2.CAP_PROP_FRAME_WIDTH:
            return self.width
        elif prop_id == cv2.CAP_PROP_FRAME_HEIGHT:
            return self.height
        elif prop_id == cv2.CAP_PROP_FPS:
            return 30.0
        else:
            return 0.0
    
    def get_gaze_point(self) -> Tuple[int, int]:
        """获取当前注视点坐标"""
        return (int(self.gaze_x), int(self.gaze_y))


class MockEyeTracker:
    """模拟眼动追踪器"""
    
    def __init__(self):
        """初始化模拟眼动追踪器"""
        self.mock_camera = MockCamera()
        self.is_initialized = True
        self.is_camera_open = True
        
        logger.info("模拟眼动追踪器初始化完成")
    
    def initialize_camera(self, camera_index: int = None) -> bool:
        """初始化摄像头（模拟）"""
        self.is_camera_open = True
        logger.info("模拟摄像头初始化成功")
        return True
    
    def capture_frame(self) -> Optional[np.ndarray]:
        """捕获一帧图像"""
        success, frame = self.mock_camera.read()
        if success:
            return frame
        return None
    
    def process_frame(self, frame: np.ndarray) -> dict:
        """处理图像帧（模拟）"""
        try:
            # 获取模拟的注视点
            gaze_point = self.mock_camera.get_gaze_point()
            
            # 模拟处理结果
            result = {
                "success": True,
                "landmarks": [],  # 模拟关键点
                "eye_info": {
                    "left_eye_center": (gaze_point[0] - 30, gaze_point[1] - 20),
                    "right_eye_center": (gaze_point[0] + 30, gaze_point[1] - 20),
                    "nose_tip": (gaze_point[0], gaze_point[1] + 10),
                    "left_eye_points": [],
                    "right_eye_points": []
                },
                "gaze_point": gaze_point,
                "debug_frame": frame
            }
            
            return result
            
        except Exception as e:
            logger.error(f"模拟帧处理失败: {e}")
            return {
                "success": False,
                "landmarks": None,
                "eye_info": None,
                "gaze_point": None,
                "debug_frame": frame
            }
    
    def release_camera(self):
        """释放摄像头资源"""
        self.mock_camera.release()
        self.is_camera_open = False
        logger.info("模拟眼动追踪器摄像头已释放")
    
    def stop(self):
        """停止模拟眼动追踪器"""
        try:
            self.release_camera()
            logger.info("模拟眼动追踪器已停止")
        except Exception as e:
            logger.error(f"停止模拟眼动追踪器失败: {e}")
    
    def __del__(self):
        """析构函数"""
        self.release_camera() 