#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试TTS修复
"""

import sys
import os
import time

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from input_system.tts_engine import speak_immediately

def main():
    print("开始TTS修复测试...")
    
    # 测试连续朗读
    texts = [
        "第一次朗读测试",
        "第二次朗读测试", 
        "第三次朗读测试"
    ]
    
    for i, text in enumerate(texts, 1):
        print(f"\n第{i}次朗读: {text}")
        result = speak_immediately(text)
        print(f"结果: {'成功' if result else '失败'}")
        
        # 等待朗读完成
        time.sleep(2)
    
    print("\nTTS修复测试完成")

if __name__ == "__main__":
    main() 