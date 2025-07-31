#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完全按照图片比例的主窗口界面
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
from typing import Optional, Dict, Any, Tuple
import time # Added for gaze interaction timing

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import UI_CONFIG, EYE_TRACKING_CONFIG, GAZE_CONFIG, PATHS
from core.eye_tracker import EyeTracker
from core.blink_detector import BlinkDetector
from core.calibration import CalibrationSystem
from core.mock_camera import MockEyeTracker
from input_system.pinyin_input import PinyinInputProcessor
from input_system.word_predictor import WordPredictor
from input_system.tts_engine import TTSEngine
from ui.calibration_ui import CalibrationUI
from utils.logger import get_logger

logger = get_logger(__name__)


class ExactLayoutWindow:
    """完全按照图片比例的主窗口 - 适配1920*1080分辨率"""
    
    def __init__(self, camera_available=True):
        """初始化主窗口"""
        # 创建主窗口
        self.root = tk.Tk()
        self.root.title("EyeTalk - 眼语中文眼动输入辅助系统")
        self.root.configure(bg='#f0f0f0')
        self.root.resizable(True, True)  # 允许调整大小以支持全屏

        # 设置目标分辨率
        self.target_width = 1920
        self.target_height = 1080
        
        # 最大化状态变量 - 启动时直接最大化
        self.is_maximized = True

        # 记录原始组件尺寸 - 适配1920*1080
        self.original_sizes = {
            'keyboard_height': 720,    # 增加键盘高度
            'input_height': 200,       # 增加输入区域高度
            'candidate_height': 120,   # 增加候选词高度
            'button_width': 16,        # 增加按钮宽度
            'button_height': 6         # 增加按钮高度
        }
        
        # 统一字体大小设置 - 适配1920*1080分辨率，加大字体
        self.font_sizes = {
            'letter_button': 26,       # 字母按钮字体 - 加大
            'function_button': 28,     # 功能按钮字体 - 加大
            'speak_clear_button': 19,  # 朗读和清空按钮专用字体 - 较小
            'candidate_button': 32,    # 候选词按钮字体 - 加大
            'navigation_button': 30,   # 翻页按钮字体 - 加大
            'output_text': 24,         # 输出文本字体 - 加大
            'input_text': 18,          # 输入文本字体 - 加大
            'label_text': 22           # 标签字体 - 加大
        }
        
        # 摄像头可用性
        self.camera_available = camera_available
        
        # 状态变量
        self.is_running = False
        self.is_calibrated = False
        self.current_gaze_point = (0, 0)
        self.selected_text = ""
        self.current_input = ""
        self.candidate_page = 0
        self.candidates_per_page = 5  # 每页显示5个候选词
        self.all_candidates = []
        
        # 初始化核心组件
        self.init_core_components()
        
        # 创建界面 - 按照图片精确比例
        self.create_exact_layout()
        
        # 绑定事件
        self.bind_events()
        
        # 启动时直接进入最大化模式
        self.root.after(50, self.start_maximized)
        # self.root.after(50, self.start_fullscreen)
        logger.info("1920*1080分辨率适配主窗口初始化完成")
    
    def create_global_tts_engine(self):
        """创建全局TTS引擎"""
        try:
            import pyttsx3
            self.global_tts_engine = pyttsx3.init()
            if self.global_tts_engine:
                # 设置语音参数
                self.global_tts_engine.setProperty('rate', 150)  # 语速
                self.global_tts_engine.setProperty('volume', 0.8)  # 音量
                logger.info("全局TTS引擎创建成功")
            else:
                logger.error("无法创建全局TTS引擎")
                self.global_tts_engine = None
        except Exception as e:
            logger.error(f"创建全局TTS引擎失败: {e}")
            self.global_tts_engine = None
    
    def on_calibration_complete(self, success: bool):
        """校准完成回调函数"""
        try:
            if success:
                logger.info("校准完成")
                # 移除消息框，避免干扰界面恢复
                # messagebox.showinfo("校准完成", "眼动追踪校准已完成！")
            else:
                logger.warning("校准失败")
                # 移除消息框，避免干扰界面恢复
                # messagebox.showwarning("校准失败", "眼动追踪校准失败，请重试。")
                
            # 重启系统以确保界面状态正确
            logger.info("校准完成，准备重启系统")
            self._restart_system()
            
        except Exception as e:
            logger.error(f"校准完成回调处理失败: {e}")
            # 即使出错也要尝试重启
            try:
                self._restart_system()
            except Exception as e2:
                logger.error(f"重启系统也失败: {e2}")
    
    def _restart_system(self):
        """重启系统"""
        try:
            import subprocess
            import sys
            import os
            
            logger.info("正在重启系统...")
            
            # 获取当前Python解释器路径
            python_executable = sys.executable
            
            # 获取当前脚本路径
            script_path = os.path.abspath(sys.argv[0])
            
            # 构建重启命令
            if os.name == 'nt':  # Windows
                restart_cmd = [python_executable, script_path]
            else:  # macOS/Linux
                restart_cmd = [python_executable, script_path]
            
            # 启动新进程
            subprocess.Popen(restart_cmd)
            
            # 退出当前进程
            os._exit(0)
            
        except Exception as e:
            logger.error(f"重启系统失败: {e}")
            # 如果重启失败，至少退出当前窗口
            try:
                self.root.quit()
            except:
                pass
    
    def init_core_components(self):
        """初始化核心组件"""
        try:
            # 眼动追踪相关
            if self.camera_available:
                self.eye_tracker = EyeTracker()
                # 初始化摄像头
                camera_success = self.eye_tracker.initialize_camera()
                if not camera_success:
                    logger.warning("摄像头初始化失败，使用模拟眼动追踪器")
                    self.eye_tracker = MockEyeTracker()
                    self.camera_available = False
            else:
                logger.info("使用模拟眼动追踪器")
                self.eye_tracker = MockEyeTracker()
            
            self.blink_detector = BlinkDetector()
            self.calibration_system = CalibrationSystem()
            
            # 输入系统
            self.pinyin_processor = PinyinInputProcessor()
            self.word_predictor = WordPredictor()
            self.tts_engine = TTSEngine()
            
            # 校准界面
            self.calibration_ui = CalibrationUI(self.root, self.on_calibration_complete)
            
            logger.info("核心组件初始化完成")
        except Exception as e:
            logger.error(f"核心组件初始化失败: {e}")
            messagebox.showerror("初始化错误", f"系统初始化失败: {e}")
    
    def create_exact_layout(self):
        """创建完全按照图片比例的布局 - 重新构建正确界面"""
        # 主容器 - 使用全部可用空间
        main_container = tk.Frame(self.root, bg='#f0f0f0')
        main_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 配置主容器的行权重，实现更合理的比例布局
        main_container.rowconfigure(0, weight=60)  # 键盘区域占60%
        main_container.rowconfigure(1, weight=35)  # 候选词区域占35%
        main_container.rowconfigure(2, weight=5)   # 输出区域占5%
        main_container.columnconfigure(0, weight=1)
        
        # 1. 键盘区域 (占75%)
        self.create_keyboard_section(main_container)

        # 2. 拼音输入和候选词区域 (占20%)
        self.create_input_candidate_section(main_container)

        # 3. 输出文本区域 (占5%)
        self.create_output_section(main_container)
    
    def create_keyboard_section(self, parent):
        """创建键盘区域 - 使用比例布局自动适应屏幕"""
        # 键盘容器 - 使用网格布局实现比例
        keyboard_container = tk.Frame(parent, bg='#f0f0f0')
        keyboard_container.grid(row=0, column=0, sticky='nsew', padx=5, pady=(5, 2))

        # 保存容器引用用于后续缩放
        self.keyboard_container = keyboard_container
        
        # 键盘网格框架
        keyboard_frame = tk.Frame(keyboard_container, bg='white', relief='solid', bd=2)
        keyboard_frame.pack(fill=tk.BOTH, expand=True)
        
        # 按照图片的8列4行布局 (包括右侧功能列)
        keyboard_layout = [
            ['E', 'I', 'O', 'A', 'U', 'Y', 'W', '吃饭'],
            ['D', 'F', 'G', 'T', 'N', 'M', 'L', '喝水'],
            ['S', 'R', 'H', 'J', 'K', 'C', 'V', '散步'],
            ['P', 'B', 'Q', 'X', 'Z', '退格', '清空', '厕所']
        ]
        
        self.keyboard_buttons = {}
        
        # 配置网格权重 - 固定尺寸
        for i in range(8):
            keyboard_frame.columnconfigure(i, weight=1)
        for i in range(4):
            keyboard_frame.rowconfigure(i, weight=1)
        
        # 创建按键
        for row_idx, row in enumerate(keyboard_layout):
            for col_idx, key in enumerate(row):
                # 根据按键类型设置样式
                if col_idx == 7:  # 右侧功能列
                    bg_color = '#e6f3ff'  # 浅蓝色
                    font_size = self.font_sizes['function_button']
                elif key in ['退格', '清空']:  # 特殊功能键
                    bg_color = '#ffe6e6'  # 浅红色
                    font_size = self.font_sizes['function_button']
                else:  # 普通字母键
                    bg_color = 'white'
                    font_size = self.font_sizes['letter_button']
                
                btn = tk.Button(
                    keyboard_frame,
                    text=key,
                    font=('Arial', font_size, 'bold'),
                    bg=bg_color,
                    relief='solid',
                    bd=1,
                    command=lambda k=key: self.on_key_click(k)
                )
                btn.grid(row=row_idx, column=col_idx, sticky='nsew', padx=2, pady=2)
                
                # 强制设置按钮尺寸 - 适配1920*1080分辨率
                btn.configure(width=10, height=3)  # 适中的按钮尺寸
                self.keyboard_buttons[key] = btn
    
    def create_input_candidate_section(self, parent):
        """创建拼音输入和候选词区域 - 重新构建正确界面"""
        # 输入候选词容器 - 使用网格布局实现比例
        input_container = tk.Frame(parent, bg='#f0f0f0')
        input_container.grid(row=1, column=0, sticky='nsew', padx=5, pady=2)

        # 保存容器引用用于后续缩放
        self.input_container = input_container

        # 拼音输入行
        input_row = tk.Frame(input_container, bg='#f0f0f0', height=40)
        input_row.pack(fill=tk.X, pady=(0, 5))
        input_row.pack_propagate(False)

        # 拼音输入框架
        input_frame = tk.Frame(input_row, bg='white', relief='solid', bd=1)
        input_frame.pack(fill=tk.BOTH, expand=True)

        # 配置网格布局
        input_frame.columnconfigure(0, weight=0)  # 标签列，固定宽度
        input_frame.columnconfigure(1, weight=1)  # 输入框列，可扩展
        input_frame.rowconfigure(0, weight=1)

        # 拼音输入标签
        input_label = tk.Label(
            input_frame,
            text="拼音输入:",
            font=('Arial', self.font_sizes['label_text'], 'bold'),
            bg='white',
            fg='#333333'
        )
        input_label.grid(row=0, column=0, sticky='nsw', padx=(10, 5), pady=5)

        # 拼音输入文本框
        self.input_text = tk.Text(
            input_frame,
            height=1,
            font=('Arial', self.font_sizes['input_text']),
            bg='white',
            fg='#333333',
            relief='flat',
            wrap=tk.WORD,
            state='disabled'
        )
        self.input_text.grid(row=0, column=1, sticky='nsew', padx=(0, 10), pady=5)

        # 候选词区域
        candidate_row = tk.Frame(input_container, bg='#f0f0f0')
        candidate_row.pack(fill=tk.BOTH, expand=True, pady=(5, 0))

        # 候选词框架
        candidate_frame = tk.Frame(candidate_row, bg='white', relief='solid', bd=1)
        candidate_frame.pack(fill=tk.BOTH, expand=True)

        # 候选词标签行
        candidate_label_row = tk.Frame(candidate_frame, bg='white')
        candidate_label_row.pack(fill=tk.X, pady=(5, 0))

        # 候选词标签
        candidate_label = tk.Label(
            candidate_label_row,
            text="候选词:",
            font=('Arial', self.font_sizes['label_text'], 'bold'),
            bg='white',
            fg='#333333'
        )
        candidate_label.pack(side=tk.LEFT, padx=(10, 0))

        # 候选词按钮容器
        self.candidate_panel = tk.Frame(candidate_frame, bg='white')
        self.candidate_panel.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # 候选词按钮网格 - 7列1行布局（5个候选词 + 2个翻页按钮）
        for i in range(7):
            self.candidate_panel.columnconfigure(i, weight=1)
        self.candidate_panel.rowconfigure(0, weight=1)

        # 创建候选词按钮 - 一行5个候选词 + 2个翻页按钮
        self.candidate_buttons = []
        row_buttons = []
        for col in range(5):  # 前5列是候选词按钮
            btn = tk.Button(
                self.candidate_panel,
                text="",
                font=('Arial', self.font_sizes['candidate_button'], 'bold'),
                bg='#f8f9fa',
                fg='#333333',
                relief='solid',
                bd=1,
                command=lambda idx=col: self.on_candidate_click(idx)
            )
            btn.grid(row=0, column=col, sticky='nsew', padx=1, pady=1)
            btn.configure(width=4, height=2)  # 增加高度
            row_buttons.append(btn)
        self.candidate_buttons.append(row_buttons)

        # 上一页按钮 - 第6列
        self.prev_button = tk.Button(
            self.candidate_panel,
            text="◀ 上一页",
            font=('Arial', self.font_sizes['navigation_button'], 'bold'),
            bg='#e6f3ff',
            fg='#333333',
            relief='solid',
            bd=1,
            command=self.prev_candidates
        )
        self.prev_button.grid(row=0, column=5, sticky='nsew', padx=1, pady=1)
        self.prev_button.configure(width=4, height=2)
        self.prev_button.config(state='disabled')  # 初始状态为禁用

        # 下一页按钮 - 第7列
        self.next_button = tk.Button(
            self.candidate_panel,
            text="下一页 ▶",
            font=('Arial', self.font_sizes['navigation_button'], 'bold'),
            bg='#e6f3ff',
            fg='#333333',
            relief='solid',
            bd=1,
            command=self.next_candidates
        )
        self.next_button.grid(row=0, column=6, sticky='nsew', padx=1, pady=1)
        self.next_button.configure(width=4, height=2)
        self.next_button.config(state='disabled')  # 初始状态为禁用
    
    def create_output_section(self, parent):
        """创建输出文本区域 - 采用和候选词容器一样的样式"""
        # 输出容器 - 使用网格布局实现比例
        output_container = tk.Frame(parent, bg='#f0f0f0')
        output_container.grid(row=2, column=0, sticky='nsew', padx=5, pady=(2, 5))

        # 保存容器引用用于后续缩放
        self.output_container = output_container

        # 输出框架
        output_frame = tk.Frame(output_container, bg='white', relief='solid', bd=1)
        output_frame.pack(fill=tk.BOTH, expand=True)

        # 输出按钮容器 - 直接使用，不创建标签行
        self.output_panel = tk.Frame(output_frame, bg='white', height=60)
        self.output_panel.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)  # 使用fill=tk.BOTH, expand=True
        self.output_panel.pack_propagate(False)

        # 输出按钮网格 - 3列1行布局（文本框 + 朗读按钮 + 清空按钮）
        for i in range(3):
            self.output_panel.columnconfigure(i, weight=1)
        self.output_panel.rowconfigure(0, weight=1)

        # 输出文本框 - 第1列
        self.output_text = tk.Text(
            self.output_panel,
            height=2,
            font=('Arial', self.font_sizes['output_text']),
            bg='white',
            fg='#333333',
            relief='flat',
            wrap=tk.WORD,
            state='normal'  # 改为normal状态，允许显示文字
        )
        self.output_text.grid(row=0, column=0, sticky='nsew', padx=(0, 5), pady=1)

        # 朗读按钮 - 第2列
        self.speak_button = tk.Button(
            self.output_panel,
            text="🔊 朗读",
            font=('Arial', self.font_sizes['speak_clear_button'], 'bold'),
            bg='#e6f3ff',
            fg='#333333',
            relief='solid',
            bd=1,
            command=self.speak_text
        )
        self.speak_button.grid(row=0, column=1, sticky='nsew', padx=1, pady=1)
        self.speak_button.configure(width=24, height=2)  # 增加一倍宽度

        # 清空按钮 - 第3列
        self.clear_button = tk.Button(
            self.output_panel,
            text="🗑️ 清空",
            font=('Arial', self.font_sizes['speak_clear_button'], 'bold'),
            bg='#ffe6e6',
            fg='#333333',
            relief='solid',
            bd=1,
            command=self.clear_output
        )
        self.clear_button.grid(row=0, column=2, sticky='nsew', padx=1, pady=1)
        self.clear_button.configure(width=24, height=2)  # 增加一倍宽度
    
    def bind_events(self):
        """绑定事件"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.bind('<Key>', self.on_key_press)
        # 绑定F1键到校准功能
        self.root.bind('<F1>', self.on_calibration_shortcut)
        # 绑定Escape退出最大化
        self.root.bind('<Escape>', self.exit_maximized)
        

    
    def on_key_click(self, key):
        """处理按键点击"""
        try:
            if key == '喝水':
                # 喝水功能 - 输出"我想喝水"
                output_text = "我想喝水"
                self.output_text.insert(tk.END, output_text)
                logger.info(f"功能按键点击: {key}")
                # 使用改进的TTS功能
                from input_system.tts_engine import speak_immediately as tts_speak
                try:
                    success = tts_speak(output_text)
                    logger.info(f"TTS speak结果: {success}")
                except Exception as tts_error:
                    logger.error(f"功能按键TTS朗读失败: {tts_error}")
            elif key == '吃饭':
                # 吃饭功能 - 输出"我想吃饭"
                output_text = "我想吃饭"
                self.output_text.insert(tk.END, output_text)
                logger.info(f"功能按键点击: {key}")
                # 使用改进的TTS功能
                from input_system.tts_engine import speak_immediately as tts_speak
                try:
                    success = tts_speak(output_text)
                    logger.info(f"TTS speak结果: {success}")
                except Exception as tts_error:
                    logger.error(f"功能按键TTS朗读失败: {tts_error}")
            elif key == '散步':
                # 散步功能 - 输出"我想散步"
                output_text = "我想散步"
                self.output_text.insert(tk.END, output_text)
                logger.info(f"功能按键点击: {key}")
                # 使用改进的TTS功能
                from input_system.tts_engine import speak_immediately as tts_speak
                try:
                    success = tts_speak(output_text)
                    logger.info(f"TTS speak结果: {success}")
                except Exception as tts_error:
                    logger.error(f"功能按键TTS朗读失败: {tts_error}")
            elif key == '厕所':
                # 厕所功能 - 输出"我想上厕所"
                output_text = "我想上厕所"
                self.output_text.insert(tk.END, output_text)
                logger.info(f"厕所功能点击: {key}")
                # 使用改进的TTS功能
                from input_system.tts_engine import speak_immediately as tts_speak
                try:
                    success = tts_speak(output_text)
                    logger.info(f"TTS speak结果: {success}")
                except Exception as tts_error:
                    logger.error(f"厕所功能TTS朗读失败: {tts_error}")
            elif key == '退格':
                # 修改退格功能：删除整个单词而不是只删除一个字母
                if self.current_input:
                    # 如果当前输入不为空，清空整个输入
                    self.current_input = ""
                    self.pinyin_processor.clear_input()
                else:
                    # 如果当前输入为空，删除输出文本的最后一个单词
                    current_output = self.output_text.get(1.0, tk.END).strip()
                    if current_output:
                        # 按空格分割，删除最后一个单词
                        words = current_output.split()
                        if len(words) > 1:
                            new_output = ' '.join(words[:-1])
                            self.output_text.delete(1.0, tk.END)
                            self.output_text.insert(1.0, new_output)
                        else:
                            # 只有一个单词，清空输出
                            self.output_text.delete(1.0, tk.END)
                
                self.update_input_display()
                self.update_candidates()
            elif key == '清空':
                self.pinyin_processor.clear_input()
                self.current_input = ""
                self.update_input_display()
                self.clear_candidates()
            else:
                # 普通字母键 - 累积输入
                if not self.current_input:
                    # 第一次输入，直接添加字符
                    self.current_input = key.lower()
                else:
                    # 后续输入，累积到当前输入
                    self.current_input += key.lower()
                
                # 验证输入是否有效
                result = self.pinyin_processor.validate_pinyin_input(self.current_input)
                if result.get("is_valid") or result.get("is_partial"):
                    self.update_input_display()
                    self.update_candidates()
                else:
                    # 输入无效，回退
                    self.current_input = self.current_input[:-1]
                    if not self.current_input:
                        self.clear_candidates()
        except Exception as e:
            logger.error(f"按键处理失败: {e}")
    
    def update_input_display(self):
        """更新输入显示"""
        self.input_text.config(state='normal')
        self.input_text.delete(1.0, tk.END)
        if self.current_input:
            self.input_text.insert(1.0, self.current_input)
        self.input_text.config(state='disabled')
    
    def update_candidates(self):
        """更新候选词"""
        if self.current_input:
            # 获取所有候选词 - 增加到40个候选词
            candidates = self.word_predictor.predict_words(self.current_input, max_candidates=40)
            self.all_candidates = [word for word, confidence in candidates]
            
            self.candidate_page = 0
            self.display_current_page()
        else:
            self.clear_candidates()
    
    def display_current_page(self):
        """显示当前页的候选词"""
        start_idx = self.candidate_page * self.candidates_per_page
        end_idx = start_idx + self.candidates_per_page
        current_candidates = self.all_candidates[start_idx:end_idx]

        
        # 更新候选词按钮
        for i, row_buttons in enumerate(self.candidate_buttons):
            for j, btn in enumerate(row_buttons):
                candidate_index = j  # 直接使用列索引
                if candidate_index < len(current_candidates):
                    btn.config(text=current_candidates[candidate_index], state='normal')
                else:
                    btn.config(text="", state='disabled')
        
        # 更新翻页按钮状态
        self.prev_button.config(state='normal' if self.candidate_page > 0 else 'disabled')
        # 修复下一页按钮状态：只有当还有更多候选词时才启用
        has_more_candidates = end_idx < len(self.all_candidates)
        self.next_button.config(state='normal' if has_more_candidates else 'disabled')
        

    
    def clear_candidates(self):
        """清空候选词"""
        for row_buttons in self.candidate_buttons:
            for btn in row_buttons:
                btn.config(text="", state='disabled')
        self.prev_button.config(state='disabled')
        self.next_button.config(state='disabled')
        self.all_candidates = []
        self.candidate_page = 0
    
    def on_candidate_click(self, index):
        """处理候选词点击"""
        try:
            # 计算在完整候选词列表中的正确索引
            start_idx = self.candidate_page * self.candidates_per_page
            actual_index = start_idx + index
            word = self.all_candidates[actual_index]
            
            if word:
                # 添加到输出文本
                self.selected_text += word
                self.update_output_display()
                
                # 正确重置拼音处理器状态
                self.pinyin_processor.clear_input()
                self.current_input = ""
                self.update_input_display()
                
                # 清空候选词
                self.clear_candidates()
                
                # 异步朗读当前选择的词，避免阻塞UI
                def async_speak():
                    from input_system.tts_engine import speak_immediately as tts_speak
                    try:
                        success = tts_speak(word)
                        logger.info(f"候选词TTS结果: {success}")
                    except Exception as tts_error:
                        logger.error(f"候选词TTS朗读失败: {tts_error}")
                        success = False
                
                # 使用after方法异步执行TTS，不阻塞UI
                self.root.after(10, async_speak)
                
                logger.info(f"选择候选词: {word}")
        except Exception as e:
            logger.error(f"候选词点击处理失败: {e}")
    
    def prev_candidates(self):
        """上一页候选词"""
        if self.candidate_page > 0:
            self.candidate_page -= 1
            self.display_current_page()
    
    def next_candidates(self):
        """下一页候选词"""
        max_page = (len(self.all_candidates) - 1) // self.candidates_per_page
        if self.candidate_page < max_page:
            self.candidate_page += 1
            self.display_current_page()
    
    def speak_text(self):
        """朗读输出文本"""
        try:
            text = self.output_text.get(1.0, tk.END).strip()
            if text:
                # 异步朗读，避免阻塞UI
                def async_speak():
                    # 使用改进的TTS功能，支持长文本朗读
                    from input_system.tts_engine import speak_immediately as tts_speak, speak_multiple
                    
                    # 如果文本较长，尝试分段朗读
                    if len(text) > 50:  # 如果文本超过50个字符，分段处理
                        # 按句号、问号、感叹号分割
                        sentences = []
                        current_sentence = ""
                        for char in text:
                            current_sentence += char
                            if char in ['。', '！', '？', '.', '!', '?']:
                                sentences.append(current_sentence.strip())
                                current_sentence = ""
                        
                        # 添加最后一段（如果没有标点符号结尾）
                        if current_sentence.strip():
                            sentences.append(current_sentence.strip())
                        
                        # 使用连续朗读功能
                        if sentences:
                            success = speak_multiple(sentences)
                            logger.info(f"连续朗读TTS结果: {success}")
                            logger.info(f"朗读按钮点击，分段文本: {sentences}")
                        else:
                            # 如果分割失败，使用原来的方法
                            success = tts_speak(text)
                            logger.info(f"朗读按钮TTS结果: {success}")
                            logger.info(f"朗读按钮点击，文本: {text}")
                    else:
                        # 短文本直接朗读
                        success = tts_speak(text)
                        logger.info(f"朗读按钮TTS结果: {success}")
                        logger.info(f"朗读按钮点击，文本: {text}")
                
                # 使用after方法异步执行TTS，不阻塞UI
                self.root.after(10, async_speak)
                
        except Exception as e:
            logger.error(f"朗读失败: {e}")
    

    def clear_output(self):
        """清空输出文本"""
        self.selected_text = ""
        self.output_text.delete(1.0, tk.END)
    
    def update_output_display(self):
        """更新输出显示"""
        self.output_text.delete(1.0, tk.END)
        if self.selected_text:
            self.output_text.insert(1.0, self.selected_text)
    
    def on_key_press(self, event):
        """处理键盘按键事件"""
        # 忽略F1键，避免与校准快捷键冲突
        if event.keysym == 'F1':
            return
        
        key = event.char.upper()
        if key in self.keyboard_buttons:
            self.on_key_click(key)

    def on_calibration_shortcut(self, event):
        """处理F1校准快捷键"""
        try:
            # 检查校准界面是否已经显示，避免重复启动
            if not self.calibration_ui.is_calibration_visible():
                self.start_calibration()
                logger.info("通过F1快捷键启动校准")
            else:
                logger.info("校准界面已显示，忽略重复启动")
        except Exception as e:
            logger.error(f"快捷键校准启动失败: {e}")
            messagebox.showerror("校准错误", f"校准启动失败: {e}")

    def start_calibration(self):
        """启动校准功能"""
        try:
            # 检查校准界面是否已经显示
            if self.calibration_ui.is_calibration_visible():
                logger.info("校准界面已显示，忽略重复启动")
                return
            
            # 启动校准系统
            screen_width = self.root.winfo_screenwidth()
            screen_height = self.root.winfo_screenheight()
            
            calibration_started = self.calibration_system.start_calibration(screen_width, screen_height)
            
            if not calibration_started:
                logger.error("校准系统启动失败")
                messagebox.showerror("校准错误", "校准系统启动失败")
                return
            
            # 显示校准界面
            self.calibration_ui.show_calibration()
            
            # 确保注视交互正在运行
            if not self.is_running:
                self.is_running = True
                self.schedule_gaze_update()
            
            logger.info("校准功能已启动")
            
        except Exception as e:
            logger.error(f"校准启动失败: {e}")
            messagebox.showerror("校准错误", f"校准启动失败: {e}")

    def exit_maximized(self, event=None):
        """退出最大化模式"""
        try:
            if self.is_maximized:
                self.is_maximized = False
                self.root.state('normal')
                logger.info("通过Escape键退出最大化模式")
        except Exception as e:
            logger.error(f"退出最大化失败: {e}")
    
    def start_maximized(self):
        """启动时直接进入最大化模式"""
        try:
            # 立即设置窗口为最大化
            self.root.state('zoomed')  # Windows使用'zoomed'
            self.root.update()  # 强制更新界面
            
            logger.info("启动最大化模式")
            
        except Exception as e:
            logger.error(f"启动最大化失败: {e}")
    
    def restore_main_interface(self):
        """恢复主界面"""
        try:
            logger.info("开始恢复主界面")
            
            # 停止注视交互
            self.is_running = False
            
            # 检查是否有现有的主界面组件
            existing_widgets = []
            for widget in self.root.winfo_children():
                if widget != self.calibration_ui.calibration_frame:
                    existing_widgets.append(widget)
            
            if existing_widgets:
                # 如果有现有组件，尝试重新显示它们
                logger.info("重新显示现有界面组件")
                for widget in existing_widgets:
                    try:
                        widget.pack()
                    except Exception as e:
                        logger.warning(f"重新显示组件失败: {e}")
                        widget.destroy()
                
                # 重新绑定事件
                self.bind_events()
                
                # 重新启动注视交互
                self.is_running = True
                self.schedule_gaze_update()
                
                # 确保最大化模式
                self.root.state('zoomed')
                
                # 强制更新界面
                self.root.update()
                
                # 恢复输入状态
                self.update_input_display()
                self.update_candidates()
                self.update_output_display()
                
                logger.info("主界面已恢复（使用现有组件）")
            else:
                # 如果没有现有组件，重新创建
                logger.info("重新创建主界面")
                self.recreate_main_interface()
                
        except Exception as e:
            logger.error(f"恢复主界面失败: {e}")
            # 如果恢复失败，尝试重新创建
            try:
                self.recreate_main_interface()
            except Exception as e2:
                logger.error(f"重新创建主界面也失败: {e2}")
    
    def recreate_main_interface(self):
        """重新创建主界面"""
        try:
            # 停止注视交互
            self.is_running = False
            
            # 清除所有现有组件（除了校准界面）
            for widget in self.root.winfo_children():
                if widget != self.calibration_ui.calibration_frame:
                    widget.destroy()
            
            # 重新创建主界面布局
            self.create_exact_layout()
            
            # 重新绑定事件
            self.bind_events()
            
            # 重新启动注视交互
            self.is_running = True
            self.schedule_gaze_update()
            
            # 重新进入最大化模式
            self.root.state('zoomed')
            
            # 强制更新界面
            self.root.update()
            
            # 恢复输入状态
            self.update_input_display()
            self.update_candidates()
            self.update_output_display()
            
            logger.info("主界面已重新创建")
        except Exception as e:
            logger.error(f"重新创建主界面失败: {e}")
            # 如果重新创建失败，尝试简单的恢复
            try:
                self.create_exact_layout()
                self.bind_events()
                logger.info("使用简单恢复方法")
            except Exception as e2:
                logger.error(f"简单恢复也失败: {e2}")
    
    def update_gaze_interaction(self):
        """更新注视交互"""
        try:
            if not self.is_running:
                return
            
            # 检查摄像头是否可用
            if not self.camera_available or not self.eye_tracker.is_camera_open:
                return
            
            # 获取摄像头帧
            frame = self.eye_tracker.capture_frame()
            if frame is None:
                return
            
            # 处理帧并获取注视点
            result = self.eye_tracker.process_frame(frame)
            if not result["success"] or result["gaze_point"] is None:
                return
            
            gaze_point = result["gaze_point"]
            self.current_gaze_point = gaze_point
            
            # 如果正在校准，更新校准进度
            if self.calibration_ui.is_calibration_visible():
                calibration_result = self.calibration_system.update_calibration(gaze_point)
                self.calibration_ui.update_calibration_progress(calibration_result)
                return
            
            # 应用校准变换（如果已校准）
            if self.calibration_system.is_calibrated():
                calibrated_gaze = self.calibration_system.apply_calibration(gaze_point)
            else:
                calibrated_gaze = gaze_point
            
            # 更新键盘注视交互
            self.update_keyboard_gaze_interaction(calibrated_gaze)
            
        except Exception as e:
            logger.error(f"注视交互更新失败: {e}")
            # 如果出错，暂时禁用注视交互
            self.is_running = False
    
    def update_keyboard_gaze_interaction(self, gaze_point: Tuple[int, int]):
        """更新键盘按钮的注视交互"""
        try:
            if not hasattr(self, 'keyboard_buttons'):
                return
            
            # 检查注视点是否在某个按钮上
            for key, button in self.keyboard_buttons.items():
                if self.is_point_in_button(gaze_point, button):
                    # 如果注视点在这个按钮上
                    if not hasattr(button, '_gaze_locked') or not button._gaze_locked:
                        # 开始注视计时
                        button._gaze_start_time = time.time()
                        button._gaze_locked = True
                        self.set_keyboard_button_gaze_locked(key)
                    
                    # 检查是否达到注视时间阈值
                    dwell_time = GAZE_CONFIG["dwell_time"]
                    if time.time() - button._gaze_start_time >= dwell_time:
                        # 触发按钮点击
                        self.on_key_click(key)
                        # 重置注视状态
                        button._gaze_locked = False
                        self.reset_keyboard_button_appearance(key)
                else:
                    # 如果注视点不在这个按钮上，重置状态
                    if hasattr(button, '_gaze_locked') and button._gaze_locked:
                        button._gaze_locked = False
                        self.reset_keyboard_button_appearance(key)
                        
        except Exception as e:
            logger.error(f"键盘注视交互更新失败: {e}")
    
    def is_point_in_button(self, point: Tuple[int, int], button: tk.Button) -> bool:
        """检查点是否在按钮内"""
        try:
            button_x = button.winfo_rootx()
            button_y = button.winfo_rooty()
            button_width = button.winfo_width()
            button_height = button.winfo_height()
            
            return (button_x <= point[0] <= button_x + button_width and
                    button_y <= point[1] <= button_y + button_height)
        except:
            return False
    
    def reset_keyboard_button_appearance(self, key: str):
        """重置键盘按钮外观"""
        if key not in self.keyboard_buttons:
            return
        
        button = self.keyboard_buttons[key]
        
        # 根据按键类型设置默认颜色
        if key in ['吃饭', '喝水', '散步', '厕所']:  # 右侧功能列
            bg_color = '#e6f3ff'  # 浅蓝色
        elif key in ['退格', '清空']:  # 特殊功能键
            bg_color = '#ffe6e6'  # 浅红色
        else:  # 普通字母键
            bg_color = 'white'
        
        button.config(bg=bg_color)
    
    def set_keyboard_button_gaze_locked(self, key: str):
        """设置键盘按钮为注视锁定状态"""
        if key not in self.keyboard_buttons:
            return
        
        button = self.keyboard_buttons[key]
        button.config(bg='#e6f3ff')  # 浅蓝色背景
    
    def on_closing(self):
        """处理窗口关闭事件"""
        try:
            if self.is_running:
                self.is_running = False
                
                # 停止眼动追踪器
                if hasattr(self.eye_tracker, 'release_camera'):
                    self.eye_tracker.release_camera()
                elif hasattr(self.eye_tracker, 'stop'):
                    self.eye_tracker.stop()
                
                # 停止TTS引擎
                if hasattr(self, 'tts_engine'):
                    self.tts_engine.stop_speaking()
                
                # 停止眨眼检测器
                if hasattr(self, 'blink_detector'):
                    self.blink_detector.reset_statistics()
                
            self.root.destroy()
        except Exception as e:
            logger.error(f"关闭窗口时出错: {e}")
            try:
                self.root.destroy()
            except:
                pass
    
    def run(self):
        """运行主程序"""
        try:
            if not self.camera_available:
                result = messagebox.askyesno(
                    "摄像头检查",
                    "未检测到可用的摄像头设备\n\n是否仍要启动程序？\n（某些功能可能无法正常使用）"
                )
                if not result:
                    self.root.destroy()
                    return
            
            # 设置注视交互更新定时器
            self.is_running = True
            self.schedule_gaze_update()
            
            self.root.mainloop()
        except Exception as e:
            logger.error(f"运行主程序时出错: {e}")
            messagebox.showerror("运行错误", f"程序运行出错: {e}")
    
    def schedule_gaze_update(self):
        """安排注视交互更新"""
        try:
            if self.is_running:
                self.update_gaze_interaction()
                # 每100毫秒更新一次注视交互
                self.root.after(100, self.schedule_gaze_update)
        except Exception as e:
            logger.error(f"注视交互更新调度失败: {e}")


def main():
    """主函数"""
    app = ExactLayoutWindow()
    app.run()


if __name__ == "__main__":
    main()
