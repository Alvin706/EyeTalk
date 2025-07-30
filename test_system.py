#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EyeTalk 系统测试脚本
测试各个模块的基本功能
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_imports():
    """测试模块导入"""
    print("测试模块导入...")
    
    try:
        # 测试核心模块
        from core.eye_tracker import EyeTracker
        from core.blink_detector import BlinkDetector
        from core.calibration import CalibrationSystem
        print("  ✓ 核心模块导入成功")
        
        # 测试输入系统
        from input_system.pinyin_input import PinyinInputProcessor
        from input_system.word_predictor import WordPredictor
        from input_system.tts_engine import TTSEngine
        print("  ✓ 输入系统模块导入成功")
        
        # 测试UI模块
        from ui.main_window import MainWindow
        from ui.pinyin_keyboard import PinyinKeyboard
        from ui.candidate_panel import CandidatePanel
        print("  ✓ UI模块导入成功")
        
        # 测试工具模块
        from utils.logger import get_logger
        from utils.math_utils import calculate_distance
        from utils.file_utils import load_json
        print("  ✓ 工具模块导入成功")
        
        return True
        
    except ImportError as e:
        print(f"  ✗ 模块导入失败: {e}")
        return False


def test_data_loading():
    """测试数据加载"""
    print("\n测试数据加载...")
    
    try:
        from utils.file_utils import load_dictionary
        
        # 测试拼音词典
        pinyin_dict = load_dictionary("pinyin")
        if pinyin_dict:
            print(f"  ✓ 拼音词典加载成功，包含 {len(pinyin_dict)} 个拼音")
        else:
            print("  ✗ 拼音词典加载失败")
            return False
        
        # 测试单字母预测词典
        single_letter_dict = load_dictionary("single_letter")
        if single_letter_dict:
            print(f"  ✓ 单字母预测词典加载成功，包含 {len(single_letter_dict)} 个字母")
        else:
            print("  ✗ 单字母预测词典加载失败")
            return False
        
        return True
        
    except Exception as e:
        print(f"  ✗ 数据加载失败: {e}")
        return False


def test_pinyin_input():
    """测试拼音输入处理"""
    print("\n测试拼音输入处理...")
    
    try:
        from input_system.pinyin_input import PinyinInputProcessor
        
        processor = PinyinInputProcessor()
        
        # 测试字符添加
        result = processor.add_character('n')
        if result["success"]:
            print("  ✓ 字符添加功能正常")
        else:
            print("  ✗ 字符添加功能异常")
            return False
        
        # 测试拼音验证
        result = processor.add_character('i')
        if result["success"]:
            print("  ✓ 拼音验证功能正常")
        else:
            print("  ✗ 拼音验证功能异常")
            return False
        
        # 测试字符删除
        result = processor.remove_character()
        if result["success"]:
            print("  ✓ 字符删除功能正常")
        else:
            print("  ✗ 字符删除功能异常")
            return False
        
        return True
        
    except Exception as e:
        print(f"  ✗ 拼音输入测试失败: {e}")
        return False


def test_word_prediction():
    """测试词汇预测"""
    print("\n测试词汇预测...")
    
    try:
        from input_system.word_predictor import WordPredictor
        
        predictor = WordPredictor()
        
        # 测试词汇预测
        candidates = predictor.predict_words("ni")
        if candidates:
            print(f"  ✓ 词汇预测功能正常，找到 {len(candidates)} 个候选词")
            print(f"    前3个候选词: {[word for word, conf in candidates[:3]]}")
        else:
            print("  ✗ 词汇预测功能异常")
            return False
        
        return True
        
    except Exception as e:
        print(f"  ✗ 词汇预测测试失败: {e}")
        return False


def test_tts_engine():
    """测试语音合成引擎"""
    print("\n测试语音合成引擎...")
    
    try:
        from input_system.tts_engine import TTSEngine
        
        engine = TTSEngine()
        
        if engine.is_available():
            print("  ✓ 语音合成引擎初始化成功")
            
            # 获取引擎信息
            info = engine.get_engine_info()
            print(f"    语速: {info['rate']}, 音量: {info['volume']}")
            print(f"    可用语音数: {info['available_voices']}")
            
            return True
        else:
            print("  ✗ 语音合成引擎不可用")
            return False
        
    except Exception as e:
        print(f"  ✗ 语音合成测试失败: {e}")
        return False


def test_math_utils():
    """测试数学工具"""
    print("\n测试数学工具...")
    
    try:
        from utils.math_utils import calculate_distance, calculate_ear
        
        # 测试距离计算
        distance = calculate_distance((0, 0), (3, 4))
        if abs(distance - 5.0) < 0.001:
            print("  ✓ 距离计算功能正常")
        else:
            print("  ✗ 距离计算功能异常")
            return False
        
        # 测试EAR计算
        eye_points = [(0, 0), (1, 1), (2, 0), (3, 0), (2, -1), (1, -1)]
        ear = calculate_ear(eye_points)
        if 0 <= ear <= 1:
            print("  ✓ EAR计算功能正常")
        else:
            print("  ✗ EAR计算功能异常")
            return False
        
        return True
        
    except Exception as e:
        print(f"  ✗ 数学工具测试失败: {e}")
        return False


def test_camera_access():
    """测试摄像头访问"""
    print("\n测试摄像头访问...")
    
    try:
        import cv2
        
        cap = cv2.VideoCapture(0)
        
        if cap.isOpened():
            ret, frame = cap.read()
            cap.release()
            
            if ret and frame is not None:
                print(f"  ✓ 摄像头访问正常，分辨率: {frame.shape[1]}x{frame.shape[0]}")
                return True
            else:
                print("  ✗ 摄像头无法读取帧")
                return False
        else:
            print("  ✗ 无法打开摄像头")
            return False
        
    except Exception as e:
        print(f"  ✗ 摄像头测试失败: {e}")
        return False


def run_all_tests():
    """运行所有测试"""
    print("EyeTalk 系统测试")
    print("=" * 50)
    
    tests = [
        ("模块导入", test_imports),
        ("数据加载", test_data_loading),
        ("拼音输入", test_pinyin_input),
        ("词汇预测", test_word_prediction),
        ("语音合成", test_tts_engine),
        ("数学工具", test_math_utils),
        ("摄像头访问", test_camera_access)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"  ✗ {test_name}测试异常: {e}")
    
    print("\n" + "=" * 50)
    print(f"测试完成: {passed}/{total} 通过")
    
    if passed == total:
        print("✓ 所有测试通过，系统准备就绪！")
        return True
    else:
        print("✗ 部分测试失败，请检查系统配置")
        return False


def main():
    """主函数"""
    try:
        success = run_all_tests()
        return 0 if success else 1
        
    except KeyboardInterrupt:
        print("\n测试被用户中断")
        return 0
        
    except Exception as e:
        print(f"\n测试过程中发生错误: {e}")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
