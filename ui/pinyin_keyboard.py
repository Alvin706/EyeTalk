"""
拼音键盘界面模块
创建虚拟拼音键盘，支持眼神选择和眨眼确认
"""

import tkinter as tk
from tkinter import ttk
from typing import Dict, List, Tuple, Callable, Optional
import time

from config.settings import PINYIN_KEYBOARD_CONFIG, UI_CONFIG, GAZE_CONFIG
from utils.logger import get_logger
from utils.math_utils import is_point_in_rectangle

logger = get_logger(__name__)


class PinyinKey:
    """拼音按键类"""
    
    def __init__(self, char: str, x: int, y: int, width: int, height: int):
        self.char = char
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.is_hovered = False
        self.hover_start_time = None
        self.is_selected = False
    
    def contains_point(self, point: Tuple[int, int]) -> bool:
        """检查点是否在按键范围内"""
        return is_point_in_rectangle(point, self.x, self.y, self.width, self.height)
    
    def start_hover(self):
        """开始悬停"""
        if not self.is_hovered:
            self.is_hovered = True
            self.hover_start_time = time.time()
    
    def stop_hover(self):
        """停止悬停"""
        self.is_hovered = False
        self.hover_start_time = None
        self.is_selected = False  # 重置选择状态
    
    def get_hover_progress(self) -> float:
        """获取悬停进度 (0.0-1.0)"""
        if not self.is_hovered or self.hover_start_time is None:
            return 0.0
        
        elapsed = time.time() - self.hover_start_time
        return min(1.0, elapsed / GAZE_CONFIG["dwell_time"])
    
    def is_ready_for_selection(self) -> bool:
        """是否准备好被选择"""
        return self.get_hover_progress() >= 1.0 and not self.is_selected


class PinyinKeyboard:
    """拼音键盘界面"""
    
    def __init__(self, parent: tk.Widget, on_key_press: Callable[[str], None] = None):
        """
        初始化拼音键盘
        
        Args:
            parent: 父窗口
            on_key_press: 按键回调函数
        """
        self.parent = parent
        self.on_key_press = on_key_press
        
        # 配置参数
        self.layout = PINYIN_KEYBOARD_CONFIG["layout"]
        self.special_keys = PINYIN_KEYBOARD_CONFIG["special_keys"]
        self.key_spacing = PINYIN_KEYBOARD_CONFIG["key_spacing"]
        self.key_width = UI_CONFIG["button_width"]
        self.key_height = UI_CONFIG["button_height"]
        
        # 按键对象
        self.keys: Dict[str, PinyinKey] = {}
        self.key_buttons: Dict[str, tk.Button] = {}
        
        # 当前状态
        self.current_hovered_key = None
        self.input_text = ""
        
        # 创建界面
        self.create_keyboard()
        
        logger.info("拼音键盘界面初始化完成")
    
    def create_keyboard(self):
        """创建键盘界面"""
        # 创建主框架
        self.keyboard_frame = ttk.Frame(self.parent)
        self.keyboard_frame.pack(pady=10)
        
        # 创建输入显示区域
        self.create_input_display()
        
        # 创建字母键盘
        self.create_letter_keys()
        
        # 创建特殊按键
        self.create_special_keys()
    
    def create_input_display(self):
        """创建输入显示区域"""
        # 输入显示框架
        input_frame = ttk.Frame(self.keyboard_frame)
        input_frame.pack(pady=(0, 20))
        
        # 输入标签
        input_label = ttk.Label(input_frame, text="拼音输入:", 
                               font=(UI_CONFIG["font_family"], UI_CONFIG["font_size"]))
        input_label.pack(side=tk.LEFT, padx=(0, 10))
        
        # 输入文本显示
        self.input_display = ttk.Label(input_frame, text="", 
                                      font=(UI_CONFIG["font_family"], UI_CONFIG["font_size"] + 2),
                                      foreground="blue", background="white",
                                      relief="sunken", width=30)
        self.input_display.pack(side=tk.LEFT)
    
    def create_letter_keys(self):
        """创建字母按键"""
        # 字母键盘框架
        letters_frame = ttk.Frame(self.keyboard_frame)
        letters_frame.pack(pady=(0, 10))
        
        start_y = 0
        
        for row_index, row in enumerate(self.layout):
            row_frame = ttk.Frame(letters_frame)
            row_frame.pack(pady=self.key_spacing)
            
            # 计算行的起始X位置（居中对齐）
            row_width = len(row) * (self.key_width + self.key_spacing) - self.key_spacing
            start_x = 0
            
            for col_index, char in enumerate(row):
                x = start_x + col_index * (self.key_width + self.key_spacing)
                y = start_y + row_index * (self.key_height + self.key_spacing)
                
                # 创建按键对象
                key = PinyinKey(char, x, y, self.key_width, self.key_height)
                self.keys[char] = key
                
                # 创建按钮
                button = tk.Button(
                    row_frame,
                    text=char,
                    width=6,
                    height=3,
                    font=(UI_CONFIG["font_family"], UI_CONFIG["font_size"] + 4, "bold"),
                    bg=PINYIN_KEYBOARD_CONFIG["key_color"],
                    command=lambda c=char: self.on_key_clicked(c)
                )
                button.pack(side=tk.LEFT, padx=self.key_spacing)
                
                self.key_buttons[char] = button
    
    def create_special_keys(self):
        """创建特殊按键"""
        # 特殊按键框架
        special_frame = ttk.Frame(self.keyboard_frame)
        special_frame.pack(pady=10)
        
        # 计算特殊按键位置
        special_keys_list = list(self.special_keys.items())
        start_x = 0
        y = 0
        
        for index, (key_name, display_text) in enumerate(special_keys_list):
            x = start_x + index * (self.key_width + 20 + self.key_spacing)
            
            # 创建按键对象
            key = PinyinKey(key_name, x, y, self.key_width + 20, self.key_height)
            self.keys[key_name] = key
            
            # 创建按钮
            button = tk.Button(
                special_frame,
                text=display_text,
                width=8,
                height=3,
                font=(UI_CONFIG["font_family"], UI_CONFIG["font_size"] + 2, "bold"),
                bg=PINYIN_KEYBOARD_CONFIG["key_color"],
                command=lambda k=key_name: self.on_special_key_clicked(k)
            )
            button.pack(side=tk.LEFT, padx=10)
            
            self.key_buttons[key_name] = button
    
    def on_key_clicked(self, char: str):
        """处理字母按键点击"""
        self.input_text += char.lower()
        self.update_input_display()
        
        if self.on_key_press:
            self.on_key_press(char.lower())
        
        logger.debug(f"按键点击: {char}")
    
    def on_special_key_clicked(self, key_name: str):
        """处理特殊按键点击"""
        if key_name == "backspace":
            if self.input_text:
                self.input_text = self.input_text[:-1]
                self.update_input_display()
        
        elif key_name == "clear":
            self.input_text = ""
            self.update_input_display()
        
        elif key_name == "space":
            self.input_text += " "
            self.update_input_display()
        
        elif key_name == "confirm":
            if self.input_text:
                logger.info(f"确认输入: {self.input_text}")
        
        if self.on_key_press:
            self.on_key_press(key_name)
        
        logger.debug(f"特殊按键点击: {key_name}")
    
    def update_input_display(self):
        """更新输入显示"""
        self.input_display.config(text=self.input_text)
    
    def update_gaze_interaction(self, gaze_point: Tuple[int, int]) -> Optional[str]:
        """
        更新注视交互
        
        Args:
            gaze_point: 注视点坐标
        
        Returns:
            准备选择的按键，如果没有则返回None
        """
        # 转换坐标到键盘坐标系
        keyboard_point = self.convert_to_keyboard_coordinates(gaze_point)
        
        # 检查哪个按键被注视
        hovered_key = None
        for key_name, key in self.keys.items():
            if key.contains_point(keyboard_point):
                hovered_key = key_name
                break
        
        # 更新悬停状态
        if hovered_key != self.current_hovered_key:
            # 停止之前的悬停
            if self.current_hovered_key:
                self.keys[self.current_hovered_key].stop_hover()
                self.update_key_appearance(self.current_hovered_key, "normal")
            
            # 开始新的悬停
            if hovered_key:
                self.keys[hovered_key].start_hover()
                self.update_key_appearance(hovered_key, "hover")
            
            self.current_hovered_key = hovered_key
        
        # 更新当前悬停按键的进度
        if self.current_hovered_key:
            key = self.keys[self.current_hovered_key]
            progress = key.get_hover_progress()
            
            # 更新按键外观以显示进度
            self.update_key_progress(self.current_hovered_key, progress)
            
            # 检查是否准备好选择
            if key.is_ready_for_selection():
                return self.current_hovered_key
        
        return None
    
    def convert_to_keyboard_coordinates(self, screen_point: Tuple[int, int]) -> Tuple[int, int]:
        """
        将屏幕坐标转换为键盘坐标
        
        Args:
            screen_point: 屏幕坐标
        
        Returns:
            键盘坐标
        """
        # 获取键盘框架的位置
        try:
            keyboard_x = self.keyboard_frame.winfo_rootx()
            keyboard_y = self.keyboard_frame.winfo_rooty()
            
            # 转换坐标
            local_x = screen_point[0] - keyboard_x
            local_y = screen_point[1] - keyboard_y
            
            return (local_x, local_y)
        except:
            return screen_point
    
    def update_key_appearance(self, key_name: str, state: str):
        """
        更新按键外观
        
        Args:
            key_name: 按键名称
            state: 状态 ("normal", "hover", "selected")
        """
        if key_name not in self.key_buttons:
            return
        
        button = self.key_buttons[key_name]
        
        if state == "normal":
            button.config(bg=PINYIN_KEYBOARD_CONFIG["key_color"])
        elif state == "hover":
            button.config(bg=PINYIN_KEYBOARD_CONFIG["key_hover_color"])
        elif state == "selected":
            button.config(bg=PINYIN_KEYBOARD_CONFIG["key_selected_color"])
    
    def update_key_progress(self, key_name: str, progress: float):
        """
        更新按键选择进度显示
        
        Args:
            key_name: 按键名称
            progress: 进度 (0.0-1.0)
        """
        if key_name not in self.key_buttons:
            return
        
        button = self.key_buttons[key_name]
        
        # 根据进度改变颜色深度
        if progress < 0.3:
            color = PINYIN_KEYBOARD_CONFIG["key_hover_color"]
        elif progress < 0.7:
            color = "#c0c0c0"  # 中等灰色
        else:
            color = "#a0a0a0"  # 深灰色
        
        button.config(bg=color)
    
    def select_key_by_gaze(self, key_name: str) -> bool:
        """
        通过注视选择按键

        Args:
            key_name: 按键名称

        Returns:
            是否成功选择
        """
        if key_name not in self.keys:
            return False

        # 标记按键为已选择，防止重复选择
        self.keys[key_name].is_selected = True

        # 更新按键外观
        self.update_key_appearance(key_name, "selected")

        # 执行按键操作
        if key_name in self.special_keys:
            self.on_special_key_clicked(key_name)
        else:
            self.on_key_clicked(key_name)
        
        # 重置悬停状态
        self.keys[key_name].stop_hover()
        self.current_hovered_key = None
        
        # 延迟恢复正常外观
        self.parent.after(200, lambda: self.update_key_appearance(key_name, "normal"))
        
        return True
    
    def get_input_text(self) -> str:
        """获取当前输入文本"""
        return self.input_text
    
    def set_input_text(self, text: str):
        """设置输入文本"""
        self.input_text = text
        self.update_input_display()
    
    def clear_input(self):
        """清空输入"""
        self.input_text = ""
        self.update_input_display()
    
    def get_keyboard_bounds(self) -> Tuple[int, int, int, int]:
        """
        获取键盘边界
        
        Returns:
            (x, y, width, height)
        """
        try:
            x = self.keyboard_frame.winfo_rootx()
            y = self.keyboard_frame.winfo_rooty()
            width = self.keyboard_frame.winfo_width()
            height = self.keyboard_frame.winfo_height()
            return (x, y, width, height)
        except:
            return (0, 0, 800, 300)
