#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
跨平台稳定的pyttsx3语音合成模块
使用队列机制和工作线程确保稳定性
"""

import pyttsx3
import threading
import queue
import time
import platform
from typing import List, Optional, Dict, Any
from enum import Enum
from utils.logger import get_logger

logger = get_logger(__name__)

class TTSStatus(Enum):
    """TTS状态枚举"""
    IDLE = "idle"
    SPEAKING = "speaking"
    PAUSED = "paused"
    ERROR = "error"

class TTSEngine:
    """TTS引擎单例类 - 跨平台稳定的语音合成"""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        """单例模式 - 确保全局只有一个TTS引擎实例"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """初始化TTS引擎（仅在首次创建时执行）"""
        if hasattr(self, '_initialized'):
            return
        
        self._initialized = True
        self.engine = None
        self.status = TTSStatus.IDLE
        self.is_initialized = False
        
        # 语音队列和工作线程
        self.speech_queue = queue.Queue()
        self.worker_thread = None
        self.is_running = False
        
        # 语音参数
        self.rate = 150
        self.volume = 0.8
        self.voice_index = 0
        
        # 统计信息
        self.total_speeches = 0
        self.successful_speeches = 0
        self.failed_speeches = 0
        
        # 初始化引擎
        self._initialize_engine()
        
        logger.info("TTS引擎初始化完成")
    
    def _initialize_engine(self):
        """初始化pyttsx3引擎"""
        try:
            # 在Windows上，不创建引擎实例，避免干扰
            if platform.system() == "Windows":
                logger.info(f"Windows平台，跳过引擎初始化以避免干扰")
                self.is_initialized = True
                return
            
            # 根据平台选择驱动
            if platform.system() == "Darwin":  # macOS
                driver = "nsss"
            else:  # Linux
                driver = "espeak"
            
            logger.info(f"初始化TTS引擎，平台: {platform.system()}, 驱动: {driver}")
            
            # 创建引擎实例
            self.engine = pyttsx3.init(driverName=driver)
            
            if self.engine:
                # 设置语音参数
                self.set_rate(self.rate)
                self.set_volume(self.volume)
                self.set_voice(self.voice_index)
                
                # 启动工作线程
                self.start_worker_thread()
                
                self.is_initialized = True
                logger.info("TTS引擎初始化成功")
            else:
                logger.error("TTS引擎初始化失败")
                
        except Exception as e:
            logger.error(f"TTS引擎初始化异常: {e}")
            self.engine = None
    
    def set_rate(self, rate: float):
        """设置语速"""
        try:
            self.engine.setProperty('rate', rate)
            logger.info(f"语速设置为: {rate}")
        except Exception as e:
            logger.error(f"设置语速失败: {e}")
    
    def set_volume(self, volume: float):
        """设置音量"""
        try:
            self.engine.setProperty('volume', volume)
            logger.info(f"音量设置为: {volume}")
        except Exception as e:
            logger.error(f"设置音量失败: {e}")
    
    def set_voice(self, voice_index: int):
        """设置语音"""
        if self.engine:
            try:
                voices = self.engine.getProperty('voices')
                if voices:
                    # 优先查找中文语音
                    chinese_voice = None
                    for i, voice in enumerate(voices):
                        voice_name = voice.name.lower()
                        chinese_keywords = [
                            'chinese', 'mandarin', 'zh', 'cn', 'ting', 'sin', 'mei',
                            '微软', 'xiaoxiao', 'huihui', 'ting-ting', 'meijia'
                        ]
                        if any(keyword in voice_name for keyword in chinese_keywords):
                            chinese_voice = voice
                            voice_index = i
                            break
                    
                    # 如果没找到中文语音，使用指定索引或第一个语音
                    if not chinese_voice and 0 <= voice_index < len(voices):
                        chinese_voice = voices[voice_index]
                    elif not chinese_voice and voices:
                        chinese_voice = voices[0]
                        voice_index = 0
                    
                    if chinese_voice:
                        self.engine.setProperty('voice', chinese_voice.id)
                        self.voice_index = voice_index
                        logger.info(f"设置语音: {chinese_voice.name} (索引: {voice_index})")
                    else:
                        logger.warning("未找到合适的语音")
            except Exception as e:
                logger.error(f"设置语音失败: {e}")
    
    def start_worker_thread(self):
        """启动语音合成工作线程"""
        if not self.worker_thread or not self.worker_thread.is_alive():
            self.is_running = True
            self.worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
            self.worker_thread.start()
            logger.info("语音合成工作线程已启动")
    
    def stop_worker_thread(self):
        """停止语音合成工作线程"""
        self.is_running = False
        if self.worker_thread and self.worker_thread.is_alive():
            self.worker_thread.join(timeout=1.0)
            logger.info("语音合成工作线程已停止")
    
    def _worker_loop(self):
        """工作线程主循环"""
        while self.is_running:
            try:
                # 从队列获取语音任务
                task = self.speech_queue.get(timeout=1.0)
                
                if task is None:  # 停止信号
                    break
                
                text, priority = task
                self._speak_text(text)
                
                self.speech_queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"语音合成工作线程错误: {e}")
    
    def speak_text(self, text: str) -> bool:
        """
        朗读单句文本（添加到队列）
        
        Args:
            text: 要朗读的文本
            
        Returns:
            bool: 朗读是否成功
        """
        if not text.strip():
            return False
        
        try:
            self.speech_queue.put((text, 0))
            logger.info(f"添加语音任务: {text}")
            return True
                
        except Exception as e:
            logger.error(f"朗读失败: {e}")
            return False
    
    def speak_immediately(self, text: str) -> bool:
        """
        立即朗读文本（清空队列）
        
        Args:
            text: 要朗读的文本
            
        Returns:
            bool: 朗读是否成功
        """
        if not text.strip():
            return False
        
        try:
            # 在Windows上，完全绕过单例模式，使用独立的pyttsx3实例
            if platform.system() == "Windows":
                logger.info(f"Windows直接朗读: {text}")
                try:
                    # 完全绕过单例模式，就像成功的test_bypass_singleton.py一样
                    engine = pyttsx3.init(driverName="sapi5")
                    engine.setProperty('rate', 150)
                    engine.setProperty('volume', 0.8)
                    voices = engine.getProperty('voices')
                    if voices:
                        engine.setProperty('voice', voices[0].id)
                    
                    logger.info(f"开始朗读: {text}")
                    engine.say(text)
                    engine.runAndWait()
                    logger.info(f"朗读完成: {text}")
                    return True
                except Exception as e:
                    logger.error(f"Windows直接朗读失败: {e}")
                    return False
            else:
                # 在非Windows系统上通过工作线程
                self.speech_queue.put((text, 0))
                logger.info(f"添加立即朗读任务: {text}")
                return True
                
        except Exception as e:
            logger.error(f"立即朗读失败: {e}")
            return False
    
    def _speak_text(self, text: str) -> bool:
        """
        实际执行语音合成
        
        Args:
            text: 要朗读的文本
            
        Returns:
            bool: 朗读是否成功
        """
        try:
            self.status = TTSStatus.SPEAKING
            self.total_speeches += 1
            
            logger.info(f"开始朗读: {text}")
            
            # 在Windows上，每次朗读都创建新引擎
            if platform.system() == "Windows":
                # 创建新引擎
                engine = pyttsx3.init(driverName="sapi5")
                
                # 设置参数
                engine.setProperty('rate', self.rate)
                engine.setProperty('volume', self.volume)
                
                # 设置语音
                voices = engine.getProperty('voices')
                if voices and self.voice_index < len(voices):
                    engine.setProperty('voice', voices[self.voice_index].id)
                
                # 执行语音合成
                engine.say(text)
                engine.runAndWait()
                
            else:
                # 在非Windows系统上使用原有方法
                if not self.engine:
                    return False
                self.engine.say(text)
                self.engine.runAndWait()
            
            self.status = TTSStatus.IDLE
            self.successful_speeches += 1
            
            logger.info(f"朗读完成: {text}")
            return True
            
        except Exception as e:
            logger.error(f"语音合成失败: {e}")
            self.status = TTSStatus.ERROR
            self.failed_speeches += 1
            return False
    
    def speak_multiple(self, texts: List[str]) -> bool:
        """
        连续朗读多句文本
        
        Args:
            texts: 要朗读的文本列表
            
        Returns:
            bool: 朗读是否成功
        """
        if not texts:
            return False
        
        try:
            logger.info(f"开始连续朗读: {texts}")
            
            # 清空队列并停止当前朗读
            self.clear_queue()
            self.stop_speaking()
            
            # 将所有文本添加到队列
            for text in texts:
                if text.strip():
                    self.speech_queue.put((text, 0))
            
            logger.info("连续朗读任务已添加到队列")
            return True
            
        except Exception as e:
            logger.error(f"连续朗读失败: {e}")
            return False
    
    def stop_speaking(self):
        """停止当前朗读"""
        if self.engine and self.status == TTSStatus.SPEAKING:
            try:
                self.engine.stop()
                self.status = TTSStatus.IDLE
                logger.info("停止语音朗读")
            except Exception as e:
                logger.error(f"停止朗读失败: {e}")
    
    def clear_queue(self):
        """清空语音队列"""
        try:
            while not self.speech_queue.empty():
                self.speech_queue.get_nowait()
                self.speech_queue.task_done()
            logger.info("语音队列已清空")
        except queue.Empty:
            pass
        except Exception as e:
            logger.error(f"清空语音队列失败: {e}")
    
    def is_speaking(self) -> bool:
        """检查是否正在朗读"""
        return self.status == TTSStatus.SPEAKING
    
    def is_available(self) -> bool:
        """检查TTS引擎是否可用"""
        return self.is_initialized and self.status != TTSStatus.ERROR
    

    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            "total_speeches": self.total_speeches,
            "successful_speeches": self.successful_speeches,
            "failed_speeches": self.failed_speeches,
            "success_rate": (self.successful_speeches / max(1, self.total_speeches)) * 100,
            "current_status": self.status.value,
            "queue_size": self.speech_queue.qsize()
        }
    
    def test_speech(self):
        """测试语音功能"""
        test_text = "语音合成测试成功"
        return self.speak_immediately(test_text)
    
    def __del__(self):
        """析构函数"""
        try:
            self.stop_worker_thread()
            if self.engine:
                self.engine.stop()
        except:
            pass


# 全局TTS引擎单例
_tts_engine = None
_tts_lock = threading.Lock()

def get_tts_engine() -> TTSEngine:
    """
    获取TTS引擎单例实例
    
    Returns:
        TTSEngine: TTS引擎实例
    """
    global _tts_engine
    if _tts_engine is None:
        with _tts_lock:
            if _tts_engine is None:
                _tts_engine = TTSEngine()
    return _tts_engine

def speak_text(text: str) -> bool:
    """
    便捷的朗读函数
    
    Args:
        text: 要朗读的文本
        
    Returns:
        bool: 朗读是否成功
    """
    engine = get_tts_engine()
    return engine.speak_text(text)

def speak_multiple(texts: List[str]) -> bool:
    """
    便捷的连续朗读函数
    
    Args:
        texts: 要朗读的文本列表
        
    Returns:
        bool: 朗读是否成功
    """
    engine = get_tts_engine()
    return engine.speak_multiple(texts)

def speak_immediately(text: str) -> bool:
    """
    立即朗读函数（清空队列）
    
    Args:
        text: 要朗读的文本
        
    Returns:
        bool: 朗读是否成功
    """
    engine = get_tts_engine()
    return engine.speak_immediately(text)

def switch_gender() -> bool:
    """
    切换语音性别
    
    Returns:
        bool: 切换是否成功
    """
    engine = get_tts_engine()
    try:
        # 获取当前语音索引
        current_voice = engine.voice_index
        voices = engine.engine.getProperty('voices')
        
        if voices and len(voices) > 1:
            # 切换到下一个语音
            new_voice = (current_voice + 1) % len(voices)
            engine.set_voice(new_voice)
            logger.info(f"语音切换成功: 索引 {current_voice} -> {new_voice}")
            return True
        else:
            logger.warning("没有可用的语音进行切换")
            return False
    except Exception as e:
        logger.error(f"切换语音失败: {e}")
        return False

def get_current_gender() -> str:
    """
    获取当前语音性别
    
    Returns:
        str: 当前性别设置
    """
    engine = get_tts_engine()
    try:
        voices = engine.engine.getProperty('voices')
        if voices and engine.voice_index < len(voices):
            voice = voices[engine.voice_index]
            # 尝试从语音名称判断性别
            voice_name = voice.name.lower()
            if any(keyword in voice_name for keyword in ['female', 'woman', 'girl', '女']):
                return "female"
            elif any(keyword in voice_name for keyword in ['male', 'man', 'boy', '男']):
                return "male"
            else:
                return "unknown"
        else:
            return "unknown"
    except Exception as e:
        logger.error(f"获取当前语音性别失败: {e}")
        return "unknown"

def test_tts():
    """测试TTS功能"""
    engine = get_tts_engine()
    return engine.test_speech()

