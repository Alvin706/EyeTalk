"""
语音合成引擎模块
使用pyttsx3实现离线中文语音合成
"""

import pyttsx3
import threading
import queue
import time
from typing import Optional, Dict, Any, List
from enum import Enum

from config.settings import TTS_CONFIG
from utils.logger import get_logger

logger = get_logger(__name__)


class TTSStatus(Enum):
    """TTS状态枚举"""
    IDLE = "idle"
    SPEAKING = "speaking"
    PAUSED = "paused"
    ERROR = "error"


class TTSEngine:
    """语音合成引擎"""
    
    def __init__(self):
        """初始化语音合成引擎"""
        self.engine = None
        self.status = TTSStatus.IDLE
        self.is_initialized = False
        
        # 语音队列
        self.speech_queue = queue.Queue()
        self.worker_thread = None
        self.is_running = False
        
        # 配置参数
        self.rate = TTS_CONFIG["rate"]
        self.volume = TTS_CONFIG["volume"]
        self.voice_index = TTS_CONFIG["voice_index"]
        
        # 统计信息
        self.total_speeches = 0
        self.successful_speeches = 0
        self.failed_speeches = 0
        
        # 初始化引擎
        self.initialize_engine()
        
        logger.info("语音合成引擎初始化完成")
    
    def initialize_engine(self) -> bool:
        """
        初始化pyttsx3引擎
        
        Returns:
            是否初始化成功
        """
        try:
            self.engine = pyttsx3.init()
            
            if self.engine is None:
                logger.error("无法初始化pyttsx3引擎")
                return False
            
            # 设置语音参数
            self.set_rate(self.rate)
            self.set_volume(self.volume)
            self.set_voice(self.voice_index)
            
            # 启动工作线程
            self.start_worker_thread()
            
            self.is_initialized = True
            logger.info("pyttsx3引擎初始化成功")
            return True
            
        except Exception as e:
            logger.error(f"初始化语音引擎失败: {e}")
            self.status = TTSStatus.ERROR
            return False
    
    def start_worker_thread(self):
        """启动工作线程"""
        if self.worker_thread is None or not self.worker_thread.is_alive():
            self.is_running = True
            self.worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
            self.worker_thread.start()
            logger.debug("语音合成工作线程已启动")
    
    def stop_worker_thread(self):
        """停止工作线程"""
        self.is_running = False
        if self.worker_thread and self.worker_thread.is_alive():
            self.worker_thread.join(timeout=2.0)
            logger.debug("语音合成工作线程已停止")
    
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
    
    def speak(self, text: str, priority: int = 0) -> bool:
        """
        添加文本到语音队列
        
        Args:
            text: 要朗读的文本
            priority: 优先级（暂未使用）
        
        Returns:
            是否成功添加到队列
        """
        if not self.is_initialized or not text.strip():
            return False
        
        try:
            self.speech_queue.put((text, priority))
            logger.debug(f"添加语音任务: {text}")
            return True
            
        except Exception as e:
            logger.error(f"添加语音任务失败: {e}")
            return False
    
    def speak_immediately(self, text: str) -> bool:
        """
        立即朗读文本（清空队列）
        
        Args:
            text: 要朗读的文本
        
        Returns:
            是否成功
        """
        if not self.is_initialized or not text.strip():
            return False
        
        try:
            # 清空队列
            self.clear_queue()
            
            # 停止当前朗读
            self.stop_speaking()
            
            # 立即朗读
            return self._speak_text(text)
            
        except Exception as e:
            logger.error(f"立即朗读失败: {e}")
            return False
    
    def _speak_text(self, text: str) -> bool:
        """
        实际执行语音合成
        
        Args:
            text: 要朗读的文本
        
        Returns:
            是否成功
        """
        if not self.engine:
            return False
        
        try:
            self.status = TTSStatus.SPEAKING
            self.total_speeches += 1
            
            logger.info(f"开始朗读: {text}")
            
            # 设置文本并朗读
            self.engine.say(text)
            self.engine.runAndWait()
            
            self.status = TTSStatus.IDLE
            self.successful_speeches += 1
            
            logger.debug(f"朗读完成: {text}")
            return True
            
        except Exception as e:
            logger.error(f"语音合成失败: {e}")
            self.status = TTSStatus.ERROR
            self.failed_speeches += 1
            return False
    
    def stop_speaking(self):
        """停止当前朗读"""
        if self.engine and self.status == TTSStatus.SPEAKING:
            try:
                self.engine.stop()
                self.status = TTSStatus.IDLE
                logger.debug("停止语音朗读")
            except Exception as e:
                logger.error(f"停止朗读失败: {e}")
    
    def pause_speaking(self):
        """暂停朗读（如果支持）"""
        # pyttsx3不直接支持暂停，这里只是状态标记
        if self.status == TTSStatus.SPEAKING:
            self.status = TTSStatus.PAUSED
            logger.debug("暂停语音朗读")
    
    def resume_speaking(self):
        """恢复朗读（如果支持）"""
        if self.status == TTSStatus.PAUSED:
            self.status = TTSStatus.SPEAKING
            logger.debug("恢复语音朗读")
    
    def clear_queue(self):
        """清空语音队列"""
        try:
            while not self.speech_queue.empty():
                self.speech_queue.get_nowait()
                self.speech_queue.task_done()
            logger.debug("语音队列已清空")
        except queue.Empty:
            pass
        except Exception as e:
            logger.error(f"清空语音队列失败: {e}")
    
    def set_rate(self, rate: int):
        """
        设置语速
        
        Args:
            rate: 语速（每分钟词数）
        """
        if self.engine:
            try:
                self.engine.setProperty('rate', rate)
                self.rate = rate
                logger.debug(f"语速设置为: {rate}")
            except Exception as e:
                logger.error(f"设置语速失败: {e}")
    
    def set_volume(self, volume: float):
        """
        设置音量
        
        Args:
            volume: 音量 (0.0-1.0)
        """
        if self.engine:
            try:
                volume = max(0.0, min(1.0, volume))
                self.engine.setProperty('volume', volume)
                self.volume = volume
                logger.debug(f"音量设置为: {volume}")
            except Exception as e:
                logger.error(f"设置音量失败: {e}")
    
    def set_voice(self, voice_index: int):
        """
        设置语音
        
        Args:
            voice_index: 语音索引
        """
        if self.engine:
            try:
                voices = self.engine.getProperty('voices')
                if voices and 0 <= voice_index < len(voices):
                    self.engine.setProperty('voice', voices[voice_index].id)
                    self.voice_index = voice_index
                    logger.debug(f"语音设置为索引: {voice_index}")
                else:
                    logger.warning(f"无效的语音索引: {voice_index}")
            except Exception as e:
                logger.error(f"设置语音失败: {e}")
    
    def get_available_voices(self) -> List[Dict[str, Any]]:
        """
        获取可用的语音列表
        
        Returns:
            语音信息列表
        """
        voices_info = []
        
        if self.engine:
            try:
                voices = self.engine.getProperty('voices')
                for i, voice in enumerate(voices):
                    voice_info = {
                        "index": i,
                        "id": voice.id,
                        "name": voice.name,
                        "languages": getattr(voice, 'languages', []),
                        "gender": getattr(voice, 'gender', 'unknown'),
                        "age": getattr(voice, 'age', 'unknown')
                    }
                    voices_info.append(voice_info)
            except Exception as e:
                logger.error(f"获取语音列表失败: {e}")
        
        return voices_info
    
    def get_engine_info(self) -> Dict[str, Any]:
        """
        获取引擎信息
        
        Returns:
            引擎信息字典
        """
        info = {
            "is_initialized": self.is_initialized,
            "status": self.status.value,
            "rate": self.rate,
            "volume": self.volume,
            "voice_index": self.voice_index,
            "queue_size": self.speech_queue.qsize(),
            "available_voices": len(self.get_available_voices())
        }
        
        return info
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            统计信息字典
        """
        return {
            "total_speeches": self.total_speeches,
            "successful_speeches": self.successful_speeches,
            "failed_speeches": self.failed_speeches,
            "success_rate": (self.successful_speeches / max(1, self.total_speeches)) * 100,
            "current_status": self.status.value,
            "queue_size": self.speech_queue.qsize()
        }
    
    def test_speech(self) -> bool:
        """
        测试语音合成
        
        Returns:
            测试是否成功
        """
        test_text = "语音合成测试成功"
        return self.speak_immediately(test_text)
    
    def is_speaking(self) -> bool:
        """检查是否正在朗读"""
        return self.status == TTSStatus.SPEAKING
    
    def is_available(self) -> bool:
        """检查引擎是否可用"""
        return self.is_initialized and self.status != TTSStatus.ERROR
    
    def reset_engine(self) -> bool:
        """
        重置引擎
        
        Returns:
            是否重置成功
        """
        try:
            # 停止工作线程
            self.stop_worker_thread()
            
            # 清空队列
            self.clear_queue()
            
            # 重新初始化
            if self.engine:
                try:
                    self.engine.stop()
                except:
                    pass
            
            self.engine = None
            self.is_initialized = False
            self.status = TTSStatus.IDLE
            
            # 重新初始化
            return self.initialize_engine()
            
        except Exception as e:
            logger.error(f"重置语音引擎失败: {e}")
            return False
    
    def __del__(self):
        """析构函数"""
        try:
            self.stop_worker_thread()
            if self.engine:
                self.engine.stop()
        except:
            pass


# 全局TTS引擎实例
_tts_engine = None


def get_tts_engine() -> TTSEngine:
    """获取全局TTS引擎实例"""
    global _tts_engine
    if _tts_engine is None:
        _tts_engine = TTSEngine()
    return _tts_engine


def speak_text(text: str, immediate: bool = False) -> bool:
    """
    便捷的语音合成函数
    
    Args:
        text: 要朗读的文本
        immediate: 是否立即朗读
    
    Returns:
        是否成功
    """
    engine = get_tts_engine()
    if immediate:
        return engine.speak_immediately(text)
    else:
        return engine.speak(text)
