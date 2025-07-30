"""
数学计算工具模块
提供眼动追踪相关的数学计算函数
"""

import numpy as np
import math
from typing import List, Tuple, Optional


def calculate_distance(point1: Tuple[float, float], point2: Tuple[float, float]) -> float:
    """计算两点之间的欧几里得距离"""
    return math.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)


def calculate_ear(eye_landmarks: List[Tuple[float, float]]) -> float:
    """
    计算眼部纵横比 (Eye Aspect Ratio)
    用于眨眼检测
    
    Args:
        eye_landmarks: 眼部6个关键点坐标 [(x1,y1), (x2,y2), ...]
    
    Returns:
        EAR值，通常在0.2-0.3之间表示眨眼
    """
    if len(eye_landmarks) != 6:
        return 0.0
    
    # 计算垂直距离
    vertical_1 = calculate_distance(eye_landmarks[1], eye_landmarks[5])
    vertical_2 = calculate_distance(eye_landmarks[2], eye_landmarks[4])
    
    # 计算水平距离
    horizontal = calculate_distance(eye_landmarks[0], eye_landmarks[3])
    
    # 避免除零错误
    if horizontal == 0:
        return 0.0
    
    # 计算EAR
    ear = (vertical_1 + vertical_2) / (2.0 * horizontal)
    return ear


def smooth_point(current_point: Tuple[float, float], 
                 previous_point: Optional[Tuple[float, float]], 
                 smoothing_factor: float = 0.7) -> Tuple[float, float]:
    """
    对点进行平滑处理，减少抖动
    
    Args:
        current_point: 当前点坐标
        previous_point: 前一个点坐标
        smoothing_factor: 平滑因子 (0-1)，越大越平滑
    
    Returns:
        平滑后的点坐标
    """
    if previous_point is None:
        return current_point
    
    smoothed_x = previous_point[0] * smoothing_factor + current_point[0] * (1 - smoothing_factor)
    smoothed_y = previous_point[1] * smoothing_factor + current_point[1] * (1 - smoothing_factor)
    
    return (smoothed_x, smoothed_y)


def calculate_gaze_direction(left_eye_center: Tuple[float, float],
                           right_eye_center: Tuple[float, float],
                           nose_tip: Tuple[float, float]) -> Tuple[float, float]:
    """
    基于眼部中心和鼻尖计算注视方向
    这是一个简化的方法，实际应用中可能需要更复杂的算法
    
    Args:
        left_eye_center: 左眼中心坐标
        right_eye_center: 右眼中心坐标
        nose_tip: 鼻尖坐标
    
    Returns:
        注视方向向量 (dx, dy)
    """
    # 计算双眼中心点
    eye_center_x = (left_eye_center[0] + right_eye_center[0]) / 2
    eye_center_y = (left_eye_center[1] + right_eye_center[1]) / 2
    
    # 计算从鼻尖到眼部中心的向量
    dx = eye_center_x - nose_tip[0]
    dy = eye_center_y - nose_tip[1]
    
    return (dx, dy)


def map_gaze_to_screen(gaze_direction: Tuple[float, float],
                      calibration_data: dict,
                      screen_width: int,
                      screen_height: int) -> Tuple[int, int]:
    """
    将注视方向映射到屏幕坐标
    
    Args:
        gaze_direction: 注视方向向量
        calibration_data: 校准数据
        screen_width: 屏幕宽度
        screen_height: 屏幕高度
    
    Returns:
        屏幕坐标 (x, y)
    """
    # 简化的线性映射，实际应用中需要更复杂的校准算法
    if not calibration_data or 'transform_matrix' not in calibration_data:
        # 默认映射
        x = int(screen_width / 2 + gaze_direction[0] * 100)
        y = int(screen_height / 2 + gaze_direction[1] * 100)
    else:
        # 使用校准数据进行映射
        matrix = np.array(calibration_data['transform_matrix'])
        gaze_vector = np.array([gaze_direction[0], gaze_direction[1], 1])
        screen_point = matrix @ gaze_vector
        x, y = int(screen_point[0]), int(screen_point[1])
    
    # 确保坐标在屏幕范围内
    x = max(0, min(x, screen_width - 1))
    y = max(0, min(y, screen_height - 1))
    
    return (x, y)


def calculate_calibration_accuracy(predicted_points: List[Tuple[float, float]],
                                 actual_points: List[Tuple[float, float]]) -> float:
    """
    计算校准精度
    
    Args:
        predicted_points: 预测的点坐标列表
        actual_points: 实际的点坐标列表
    
    Returns:
        平均误差距离（像素）
    """
    if len(predicted_points) != len(actual_points):
        return float('inf')
    
    total_error = 0.0
    for pred, actual in zip(predicted_points, actual_points):
        error = calculate_distance(pred, actual)
        total_error += error
    
    return total_error / len(predicted_points)


def is_point_in_rectangle(point: Tuple[float, float],
                         rect_x: float, rect_y: float,
                         rect_width: float, rect_height: float) -> bool:
    """
    判断点是否在矩形内
    
    Args:
        point: 点坐标
        rect_x, rect_y: 矩形左上角坐标
        rect_width, rect_height: 矩形宽高
    
    Returns:
        是否在矩形内
    """
    x, y = point
    return (rect_x <= x <= rect_x + rect_width and 
            rect_y <= y <= rect_y + rect_height)


def calculate_angle(point1: Tuple[float, float],
                   point2: Tuple[float, float],
                   point3: Tuple[float, float]) -> float:
    """
    计算三点构成的角度
    
    Args:
        point1, point2, point3: 三个点的坐标，point2为顶点
    
    Returns:
        角度值（弧度）
    """
    # 计算向量
    vec1 = (point1[0] - point2[0], point1[1] - point2[1])
    vec2 = (point3[0] - point2[0], point3[1] - point2[1])
    
    # 计算向量长度
    len1 = math.sqrt(vec1[0]**2 + vec1[1]**2)
    len2 = math.sqrt(vec2[0]**2 + vec2[1]**2)
    
    if len1 == 0 or len2 == 0:
        return 0.0
    
    # 计算夹角
    cos_angle = (vec1[0] * vec2[0] + vec1[1] * vec2[1]) / (len1 * len2)
    cos_angle = max(-1.0, min(1.0, cos_angle))  # 限制在[-1, 1]范围内
    
    return math.acos(cos_angle)


def moving_average(values: List[float], window_size: int = 5) -> List[float]:
    """
    计算移动平均值
    
    Args:
        values: 数值列表
        window_size: 窗口大小
    
    Returns:
        平滑后的数值列表
    """
    if len(values) < window_size:
        return values
    
    smoothed = []
    for i in range(len(values)):
        start_idx = max(0, i - window_size // 2)
        end_idx = min(len(values), i + window_size // 2 + 1)
        avg = sum(values[start_idx:end_idx]) / (end_idx - start_idx)
        smoothed.append(avg)
    
    return smoothed
