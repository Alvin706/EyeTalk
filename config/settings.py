"""
EyeTalk 系统配置文件
包含所有系统参数和配置选项
"""

import os

# 系统基础配置
SYSTEM_CONFIG = {
    "app_name": "EyeTalk",
    "version": "1.0.0",
    "debug": True,
    "log_level": "INFO"
}

# 摄像头配置
CAMERA_CONFIG = {
    "camera_index": 0,  # 默认摄像头索引
    "frame_width": 640,
    "frame_height": 480,
    "fps": 30
}

# 眼动追踪配置
EYE_TRACKING_CONFIG = {
    "confidence_threshold": 0.5,  # MediaPipe 检测置信度阈值
    "max_num_faces": 1,  # 最大检测人脸数
    "refine_landmarks": True,  # 是否精细化关键点
    "min_detection_confidence": 0.5,
    "min_tracking_confidence": 0.5
}

# 眨眼检测配置
BLINK_CONFIG = {
    "ear_threshold": 0.25,  # EAR 阈值，低于此值认为是眨眼
    "consecutive_frames": 3,  # 连续帧数阈值
    "blink_duration_min": 0.1,  # 最小眨眼持续时间（秒）
    "blink_duration_max": 0.5,  # 最大眨眼持续时间（秒）
    "command_blink_duration": 0.8  # 命令眨眼持续时间（秒）
}

# 注视停留配置
GAZE_CONFIG = {
    "dwell_time": 1.5,  # 注视停留时间（秒）
    "tolerance_radius": 50,  # 注视容忍半径（像素）
    "smoothing_factor": 0.7,  # 注视点平滑因子
    "calibration_points": 9  # 校准点数量（3x3网格）
}

# 校准配置
CALIBRATION_CONFIG = {
    "calibration_points": [
        (0.1, 0.1), (0.5, 0.1), (0.9, 0.1),  # 上排
        (0.1, 0.5), (0.5, 0.5), (0.9, 0.5),  # 中排
        (0.1, 0.9), (0.5, 0.9), (0.9, 0.9)   # 下排
    ],
    "calibration_duration": 3.0,  # 每个校准点注视时间（秒）
    "validation_threshold": 50,  # 校准验证阈值（像素）
    "min_samples": 30  # 每个校准点最小采样数
}

# UI界面配置
UI_CONFIG = {
    "window_width": 1400,
    "window_height": 900,
    "fullscreen": False,
    "background_color": "#f0f0f0",
    "font_family": "Microsoft YaHei",
    "font_size": 18,
    "button_width": 100,
    "button_height": 80
}

# 拼音键盘配置
PINYIN_KEYBOARD_CONFIG = {
    "layout": [
        ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
        ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L'],
        ['Z', 'X', 'C', 'V', 'B', 'N', 'M']
    ],
    "special_keys": {
        "backspace": "←",
        "clear": "清空",
        "space": "空格",
        "confirm": "确认"
    },
    "key_spacing": 5,
    "key_color": "#ffffff",
    "key_hover_color": "#e0e0e0",
    "key_selected_color": "#4CAF50"
}

# 候选词配置
CANDIDATE_CONFIG = {
    "max_candidates": 9,  # 最大候选词数量
    "candidate_font_size": 20,
    "candidate_width": 140,
    "candidate_height": 50,
    "candidates_per_row": 3
}

# 语音合成配置
TTS_CONFIG = {
    "engine": "pyttsx3",
    "rate": 150,  # 语速
    "volume": 0.8,  # 音量
    "voice_index": 167,  # 声音索引（使用Tingting中文语音）
    "default_gender": "female",  # 默认性别
    "male_voice_index": 0,  # 男性语音索引
    "female_voice_index": 167  # 女性语音索引
}

# 文件路径配置
PATHS = {
    "calibration_data": os.path.join("config", "calibration_data.json"),
    "pinyin_dict": os.path.join("data", "pinyin_dict.json"),
    "single_letter_predictions": os.path.join("data", "single_letter_predictions.json"),
    "logs": os.path.join("logs"),
    "temp": os.path.join("temp")
}

# 日志配置
LOGGING_CONFIG = {
    "log_file": os.path.join("logs", "eyetalk.log"),
    "max_file_size": 10 * 1024 * 1024,  # 10MB
    "backup_count": 5,
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
}

# 性能配置
PERFORMANCE_CONFIG = {
    "max_fps": 30,  # 最大帧率
    "processing_threads": 2,  # 处理线程数
    "buffer_size": 10,  # 缓冲区大小
    "memory_limit": 512  # 内存限制（MB）
}

# 调试配置
DEBUG_CONFIG = {
    "show_landmarks": True,  # 显示关键点
    "show_gaze_point": True,  # 显示注视点
    "show_fps": True,  # 显示帧率
    "save_debug_images": False  # 保存调试图像
}
