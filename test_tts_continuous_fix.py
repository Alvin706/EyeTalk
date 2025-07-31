#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试修复后的TTS连续朗读功能
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from input_system.tts_engine import speak_text, speak_all
from utils.logger import get_logger

logger = get_logger(__name__)

def test_continuous_single_speak():
    """测试连续单个朗读"""
    print("=== 测试连续单个朗读 ===")
    test_texts = ["你好", "世界", "测试", "连续朗读"]
    
    for i, text in enumerate(test_texts):
        print(f"第{i+1}次朗读: {text}")
        success = speak_text(text)
        print(f"第{i+1}次朗读结果: {success}")
        time.sleep(1)  # 等待1秒

def test_continuous_speak_all():
    """测试连续使用speak_all"""
    print("=== 测试连续使用speak_all ===")
    test_batches = [
        ["第一组", "测试"],
        ["第二组", "连续朗读"],
        ["第三组", "功能正常"]
    ]
    
    for i, batch in enumerate(test_batches):
        print(f"第{i+1}组朗读: {batch}")
        success = speak_all(batch)
        print(f"第{i+1}组朗读结果: {success}")
        time.sleep(1)  # 等待1秒

def test_mixed_usage():
    """测试混合使用"""
    print("=== 测试混合使用 ===")
    
    # 先使用speak_text
    print("使用speak_text朗读: 你好")
    success1 = speak_text("你好")
    print(f"speak_text结果: {success1}")
    time.sleep(1)
    
    # 再使用speak_all
    print("使用speak_all朗读: ['世界', '测试']")
    success2 = speak_all(["世界", "测试"])
    print(f"speak_all结果: {success2}")
    time.sleep(1)
    
    # 再使用speak_text
    print("再次使用speak_text朗读: 连续")
    success3 = speak_text("连续")
    print(f"第二次speak_text结果: {success3}")

if __name__ == "__main__":
    print("开始测试修复后的TTS连续朗读功能...")
    
    try:
        # 测试连续单个朗读
        test_continuous_single_speak()
        
        print("\n" + "="*50 + "\n")
        
        # 测试连续使用speak_all
        test_continuous_speak_all()
        
        print("\n" + "="*50 + "\n")
        
        # 测试混合使用
        test_mixed_usage()
        
        print("\n所有测试完成！")
        
    except Exception as e:
        print(f"测试过程中出现错误: {e}")
        logger.error(f"TTS测试失败: {e}") 