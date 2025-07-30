#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最基础的语音合成引擎
"""

import pyttsx3
from utils.logger import get_logger

logger = get_logger(__name__)


class SimpleTTSEngine:
    """最简单的语音合成引擎"""
    
    def __init__(self):
        """初始化"""
        self.engine = None
        self.initialize_engine()
    
    def initialize_engine(self):
        """初始化引擎"""
        try:
            self.engine = pyttsx3.init()
            logger.info("TTS引擎初始化成功")
            
            # 设置基本参数
            self.engine.setProperty('rate', 150)  # 语速
            self.engine.setProperty('volume', 0.8)  # 音量
            
            # 设置中文语音
            voices = self.engine.getProperty('voices')
            if voices:
                self.engine.setProperty('voice', voices[0].id)
                logger.info(f"设置语音: {voices[0].name}")
            
        except Exception as e:
            logger.error(f"TTS引擎初始化失败: {e}")
    
    def speak(self, text: str) -> bool:
        """朗读文本"""
        if not text.strip():
            return False
        
        try:
            logger.info(f"开始朗读: {text}")
            
            # 每次朗读都重新初始化引擎
            engine = pyttsx3.init()
            engine.setProperty('rate', 150)  # 语速
            engine.setProperty('volume', 0.8)  # 音量
            
            # 设置中文语音
            voices = engine.getProperty('voices')
            if voices:
                engine.setProperty('voice', voices[0].id)
                logger.info(f"设置语音: {voices[0].name}")
            
            # 朗读
            engine.say(text)
            engine.runAndWait()
            
            # 释放引擎
            try:
                engine.stop()
            except:
                pass
            
            logger.info(f"朗读完成: {text}")
            return True
        except Exception as e:
            logger.error(f"朗读失败: {e}")
            return False
    
    def test_speech(self):
        """测试语音"""
        test_texts = ["你好", "世界", "测试"]
        for text in test_texts:
            logger.info(f"测试朗读: {text}")
            self.speak(text)


# 全局实例
_tts_engine = None


def get_tts_engine():
    """获取TTS引擎实例"""
    global _tts_engine
    if _tts_engine is None:
        _tts_engine = SimpleTTSEngine()
    return _tts_engine


def speak_text(text: str) -> bool:
    """便捷的朗读函数"""
    engine = get_tts_engine()
    return engine.speak(text)


def test_tts():
    """测试TTS功能"""
    engine = get_tts_engine()
    engine.test_speech()
