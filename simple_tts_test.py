#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最简单的TTS测试 - 每次重新初始化
"""

import pyttsx3

def test_simple_tts():
    """最简单的TTS测试"""
    print("=== 开始TTS测试 ===")
    
    # 测试朗读
    test_texts = ["你好", "世界", "测试"]
    
    for i, text in enumerate(test_texts, 1):
        print(f"\n{i}. 准备朗读: {text}")
        
        # 每次朗读都重新初始化引擎
        engine = pyttsx3.init()
        engine.setProperty('rate', 150)  # 语速
        engine.setProperty('volume', 0.8)  # 音量
        
        # 设置语音
        voices = engine.getProperty('voices')
        if voices:
            engine.setProperty('voice', voices[0].id)
            print(f"   设置语音: {voices[0].name}")
        
        # 朗读
        engine.say(text)
        engine.runAndWait()
        
        # 释放引擎
        try:
            engine.stop()
        except:
            pass
        
        print(f"   朗读完成: {text}")
    
    print("\n=== TTS测试完成 ===")

if __name__ == "__main__":
    test_simple_tts() 