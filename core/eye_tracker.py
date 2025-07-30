"""
眼动追踪核心模块
基于MediaPipe实现眼部关键点检测和视线方向估算
"""

import cv2
import mediapipe as mp
import numpy as np
from typing import Optional, Tuple, List, Dict, Any
import time

from config.settings import EYE_TRACKING_CONFIG, CAMERA_CONFIG, DEBUG_CONFIG
from utils.logger import get_logger
from utils.math_utils import calculate_ear, smooth_point, calculate_gaze_direction

logger = get_logger(__name__)


class EyeTracker:
    """眼动追踪器"""
    
    def __init__(self):
        """初始化眼动追踪器"""
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # 初始化Face Mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=EYE_TRACKING_CONFIG["max_num_faces"],
            refine_landmarks=EYE_TRACKING_CONFIG["refine_landmarks"],
            min_detection_confidence=EYE_TRACKING_CONFIG["min_detection_confidence"],
            min_tracking_confidence=EYE_TRACKING_CONFIG["min_tracking_confidence"]
        )
        
        # 摄像头
        self.cap = None
        self.is_camera_open = False
        
        # 关键点索引 (MediaPipe Face Mesh 468个关键点)
        self.LEFT_EYE_INDICES = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
        self.RIGHT_EYE_INDICES = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
        
        # 眼部轮廓关键点（用于EAR计算）
        self.LEFT_EYE_EAR_INDICES = [33, 160, 158, 133, 153, 144]  # 左眼6个关键点
        self.RIGHT_EYE_EAR_INDICES = [362, 385, 387, 263, 373, 380]  # 右眼6个关键点
        
        # 其他重要关键点
        self.NOSE_TIP_INDEX = 1
        self.LEFT_EYE_CENTER_INDEX = 468  # 虚拟索引，需要计算
        self.RIGHT_EYE_CENTER_INDEX = 469  # 虚拟索引，需要计算
        
        # 状态变量
        self.previous_gaze_point = None
        self.frame_count = 0
        self.fps = 0
        self.last_fps_time = time.time()
        
        logger.info("眼动追踪器初始化完成")
    
    def initialize_camera(self, camera_index: int = None) -> bool:
        """
        初始化摄像头
        
        Args:
            camera_index: 摄像头索引
        
        Returns:
            是否初始化成功
        """
        try:
            if camera_index is None:
                camera_index = CAMERA_CONFIG["camera_index"]
            
            self.cap = cv2.VideoCapture(camera_index)
            
            if not self.cap.isOpened():
                logger.error(f"无法打开摄像头 {camera_index}")
                return False
            
            # 设置摄像头参数
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_CONFIG["frame_width"])
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_CONFIG["frame_height"])
            self.cap.set(cv2.CAP_PROP_FPS, CAMERA_CONFIG["fps"])
            
            self.is_camera_open = True
            logger.info(f"摄像头初始化成功，索引: {camera_index}")
            return True
            
        except Exception as e:
            logger.error(f"摄像头初始化失败: {e}")
            return False
    
    def release_camera(self):
        """释放摄像头资源"""
        if self.cap is not None:
            self.cap.release()
            self.is_camera_open = False
            logger.info("摄像头资源已释放")
    
    def capture_frame(self) -> Optional[np.ndarray]:
        """
        捕获一帧图像
        
        Returns:
            图像帧，失败时返回None
        """
        if not self.is_camera_open or self.cap is None:
            return None
        
        ret, frame = self.cap.read()
        if not ret:
            logger.warning("无法读取摄像头帧")
            return None
        
        # 水平翻转图像（镜像效果）
        frame = cv2.flip(frame, 1)
        
        return frame
    
    def detect_face_landmarks(self, frame: np.ndarray) -> Optional[List]:
        """
        检测面部关键点
        
        Args:
            frame: 输入图像帧
        
        Returns:
            关键点列表，失败时返回None
        """
        try:
            # 转换颜色空间
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # 检测面部关键点
            results = self.face_mesh.process(rgb_frame)
            
            if results.multi_face_landmarks:
                return results.multi_face_landmarks[0].landmark
            
            return None
            
        except Exception as e:
            logger.error(f"面部关键点检测失败: {e}")
            return None
    
    def extract_eye_landmarks(self, landmarks: List, frame_shape: Tuple[int, int]) -> Dict[str, Any]:
        """
        提取眼部关键点信息
        
        Args:
            landmarks: 面部关键点列表
            frame_shape: 图像尺寸 (height, width)
        
        Returns:
            眼部信息字典
        """
        height, width = frame_shape[:2]
        
        # 提取左眼关键点
        left_eye_points = []
        for idx in self.LEFT_EYE_EAR_INDICES:
            x = int(landmarks[idx].x * width)
            y = int(landmarks[idx].y * height)
            left_eye_points.append((x, y))
        
        # 提取右眼关键点
        right_eye_points = []
        for idx in self.RIGHT_EYE_EAR_INDICES:
            x = int(landmarks[idx].x * width)
            y = int(landmarks[idx].y * height)
            right_eye_points.append((x, y))
        
        # 计算眼部中心点
        left_eye_center = self._calculate_eye_center(left_eye_points)
        right_eye_center = self._calculate_eye_center(right_eye_points)
        
        # 提取鼻尖坐标
        nose_tip = (
            int(landmarks[self.NOSE_TIP_INDEX].x * width),
            int(landmarks[self.NOSE_TIP_INDEX].y * height)
        )
        
        return {
            "left_eye_points": left_eye_points,
            "right_eye_points": right_eye_points,
            "left_eye_center": left_eye_center,
            "right_eye_center": right_eye_center,
            "nose_tip": nose_tip
        }
    
    def _calculate_eye_center(self, eye_points: List[Tuple[int, int]]) -> Tuple[int, int]:
        """计算眼部中心点"""
        if not eye_points:
            return (0, 0)
        
        center_x = sum(point[0] for point in eye_points) // len(eye_points)
        center_y = sum(point[1] for point in eye_points) // len(eye_points)
        
        return (center_x, center_y)
    
    def calculate_gaze_point(self, eye_info: Dict[str, Any]) -> Tuple[int, int]:
        """
        计算注视点坐标
        
        Args:
            eye_info: 眼部信息字典
        
        Returns:
            注视点坐标
        """
        # 使用简化的注视方向计算
        gaze_direction = calculate_gaze_direction(
            eye_info["left_eye_center"],
            eye_info["right_eye_center"],
            eye_info["nose_tip"]
        )
        
        # 简单的屏幕映射（后续会通过校准改进）
        screen_x = int(eye_info["left_eye_center"][0] + gaze_direction[0] * 2)
        screen_y = int(eye_info["left_eye_center"][1] + gaze_direction[1] * 2)
        
        # 应用平滑处理
        if self.previous_gaze_point is not None:
            screen_x, screen_y = smooth_point(
                (screen_x, screen_y),
                self.previous_gaze_point,
                0.7
            )
        
        self.previous_gaze_point = (screen_x, screen_y)
        
        return (int(screen_x), int(screen_y))
    
    def draw_debug_info(self, frame: np.ndarray, eye_info: Dict[str, Any], 
                       gaze_point: Tuple[int, int]) -> np.ndarray:
        """
        绘制调试信息
        
        Args:
            frame: 输入图像帧
            eye_info: 眼部信息
            gaze_point: 注视点
        
        Returns:
            绘制了调试信息的图像帧
        """
        debug_frame = frame.copy()
        
        if DEBUG_CONFIG["show_landmarks"]:
            # 绘制眼部关键点
            for point in eye_info["left_eye_points"]:
                cv2.circle(debug_frame, point, 2, (0, 255, 0), -1)
            for point in eye_info["right_eye_points"]:
                cv2.circle(debug_frame, point, 2, (0, 255, 0), -1)
            
            # 绘制眼部中心点
            cv2.circle(debug_frame, eye_info["left_eye_center"], 3, (255, 0, 0), -1)
            cv2.circle(debug_frame, eye_info["right_eye_center"], 3, (255, 0, 0), -1)
            
            # 绘制鼻尖
            cv2.circle(debug_frame, eye_info["nose_tip"], 3, (0, 0, 255), -1)
        
        if DEBUG_CONFIG["show_gaze_point"]:
            # 绘制注视点
            cv2.circle(debug_frame, gaze_point, 5, (255, 255, 0), -1)
            cv2.putText(debug_frame, f"Gaze: {gaze_point}", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        
        if DEBUG_CONFIG["show_fps"]:
            # 显示FPS
            cv2.putText(debug_frame, f"FPS: {self.fps:.1f}", 
                       (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        return debug_frame
    
    def update_fps(self):
        """更新FPS计算"""
        self.frame_count += 1
        current_time = time.time()
        
        if current_time - self.last_fps_time >= 1.0:
            self.fps = self.frame_count / (current_time - self.last_fps_time)
            self.frame_count = 0
            self.last_fps_time = current_time
    
    def process_frame(self, frame: np.ndarray) -> Dict[str, Any]:
        """
        处理单帧图像，返回眼动追踪结果
        
        Args:
            frame: 输入图像帧
        
        Returns:
            处理结果字典
        """
        result = {
            "success": False,
            "landmarks": None,
            "eye_info": None,
            "gaze_point": None,
            "debug_frame": frame
        }
        
        try:
            # 检测面部关键点
            landmarks = self.detect_face_landmarks(frame)
            
            if landmarks is None:
                return result
            
            # 提取眼部信息
            eye_info = self.extract_eye_landmarks(landmarks, frame.shape)
            
            # 计算注视点
            gaze_point = self.calculate_gaze_point(eye_info)
            
            # 绘制调试信息
            debug_frame = self.draw_debug_info(frame, eye_info, gaze_point)
            
            # 更新FPS
            self.update_fps()
            
            result.update({
                "success": True,
                "landmarks": landmarks,
                "eye_info": eye_info,
                "gaze_point": gaze_point,
                "debug_frame": debug_frame
            })
            
        except Exception as e:
            logger.error(f"帧处理失败: {e}")
        
        return result
    
    def __del__(self):
        """析构函数，确保资源释放"""
        self.release_camera()
