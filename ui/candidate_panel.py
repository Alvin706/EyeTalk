"""
候选词面板模块
显示中文候选词并支持眼神选择
"""

import tkinter as tk
from tkinter import ttk
from typing import List, Tuple, Callable, Optional, Dict
import time

from config.settings import CANDIDATE_CONFIG, UI_CONFIG, GAZE_CONFIG
from utils.logger import get_logger
from utils.math_utils import is_point_in_rectangle

logger = get_logger(__name__)


class CandidateButton:
    """候选词按钮类"""
    
    def __init__(self, word: str, index: int, x: int, y: int, width: int, height: int):
        self.word = word
        self.index = index
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.is_hovered = False
        self.hover_start_time = None
        self.is_selected = False
    
    def contains_point(self, point: Tuple[int, int]) -> bool:
        """检查点是否在按钮范围内"""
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
    
    def get_hover_progress(self) -> float:
        """获取悬停进度 (0.0-1.0)"""
        if not self.is_hovered or self.hover_start_time is None:
            return 0.0
        
        elapsed = time.time() - self.hover_start_time
        return min(1.0, elapsed / GAZE_CONFIG["dwell_time"])
    
    def is_ready_for_selection(self) -> bool:
        """是否准备好被选择"""
        return self.get_hover_progress() >= 1.0


class CandidatePanel:
    """候选词面板"""
    
    def __init__(self, parent: tk.Widget, on_candidate_select: Callable[[str, int], None] = None):
        """
        初始化候选词面板
        
        Args:
            parent: 父窗口
            on_candidate_select: 候选词选择回调函数
        """
        self.parent = parent
        self.on_candidate_select = on_candidate_select
        
        # 配置参数
        self.max_candidates = CANDIDATE_CONFIG["max_candidates"]
        self.candidate_width = CANDIDATE_CONFIG["candidate_width"]
        self.candidate_height = CANDIDATE_CONFIG["candidate_height"]
        self.candidates_per_row = CANDIDATE_CONFIG["candidates_per_row"]
        
        # 候选词数据
        self.candidates: List[str] = []
        self.candidate_buttons: Dict[int, CandidateButton] = {}
        self.button_widgets: Dict[int, tk.Button] = {}
        self.row_frames: List[tk.Frame] = []  # 跟踪行框架
        
        # 当前状态
        self.current_hovered_index = None
        self.is_visible = False
        
        # 创建界面
        self.create_panel()
        
        logger.info("候选词面板初始化完成")
    
    def create_panel(self):
        """创建候选词面板界面"""
        # 创建主框架
        self.panel_frame = ttk.Frame(self.parent)
        self.panel_frame.pack(pady=10, fill=tk.X)
        
        # 创建标题
        self.title_label = ttk.Label(
            self.panel_frame,
            text="候选词:",
            font=(UI_CONFIG["font_family"], UI_CONFIG["font_size"])
        )
        self.title_label.pack(anchor=tk.W, pady=(0, 5))
        
        # 创建候选词容器
        self.candidates_container = ttk.Frame(self.panel_frame)
        self.candidates_container.pack(fill=tk.X)
        
        # 初始隐藏面板
        self.hide_panel()
    
    def show_panel(self):
        """显示候选词面板"""
        self.panel_frame.pack(pady=10, fill=tk.X)
        self.is_visible = True
        logger.debug("候选词面板已显示")
    
    def hide_panel(self):
        """隐藏候选词面板"""
        self.panel_frame.pack_forget()
        self.is_visible = False
        logger.debug("候选词面板已隐藏")
    
    def update_candidates(self, candidates: List[str]):
        """
        更新候选词列表

        Args:
            candidates: 候选词列表
        """
        # 检查是否需要更新（避免重复更新）
        new_candidates = candidates[:self.max_candidates]
        if hasattr(self, 'candidates') and new_candidates == self.candidates:
            logger.debug("候选词未变化，跳过更新")
            return

        logger.debug(f"更新候选词: {new_candidates}")
        self.candidates = new_candidates

        # 清除旧的按钮
        self.clear_candidate_buttons()

        if not self.candidates:
            self.hide_panel()
            return

        # 创建新的候选词按钮
        self.create_candidate_buttons()

        # 显示面板
        self.show_panel()
    
    def clear_candidate_buttons(self):
        """清除所有候选词按钮"""
        for widget in self.button_widgets.values():
            widget.destroy()

        # 销毁所有行框架
        for frame in self.row_frames:
            frame.destroy()

        self.candidate_buttons.clear()
        self.button_widgets.clear()
        self.row_frames.clear()
        self.current_hovered_index = None
    
    def create_candidate_buttons(self):
        """创建候选词按钮"""
        # 计算行数
        rows = (len(self.candidates) + self.candidates_per_row - 1) // self.candidates_per_row
        
        for row in range(rows):
            # 创建行框架
            row_frame = ttk.Frame(self.candidates_container)
            row_frame.pack(pady=2, fill=tk.X)

            # 跟踪行框架
            self.row_frames.append(row_frame)
            
            # 在当前行创建按钮
            for col in range(self.candidates_per_row):
                index = row * self.candidates_per_row + col
                
                if index >= len(self.candidates):
                    break
                
                word = self.candidates[index]
                
                # 计算按钮位置
                x = col * (self.candidate_width + 10)
                y = row * (self.candidate_height + 5)
                
                # 创建候选词按钮对象
                candidate_button = CandidateButton(
                    word, index, x, y, 
                    self.candidate_width, self.candidate_height
                )
                self.candidate_buttons[index] = candidate_button
                
                # 创建UI按钮
                button_text = f"{index + 1}. {word}"
                button = tk.Button(
                    row_frame,
                    text=button_text,
                    width=10,
                    height=3,
                    font=(UI_CONFIG["font_family"], CANDIDATE_CONFIG["candidate_font_size"], "bold"),
                    bg="white",
                    relief="raised",
                    command=lambda idx=index, w=word: self.on_candidate_clicked(w, idx)
                )
                button.pack(side=tk.LEFT, padx=5)
                
                self.button_widgets[index] = button
    
    def on_candidate_clicked(self, word: str, index: int):
        """
        处理候选词点击
        
        Args:
            word: 选中的词
            index: 词的索引
        """
        logger.info(f"候选词被选择: {word} (索引: {index})")
        
        if self.on_candidate_select:
            self.on_candidate_select(word, index)
        
        # 隐藏面板
        self.hide_panel()
    
    def update_gaze_interaction(self, gaze_point: Tuple[int, int]) -> Optional[Tuple[str, int]]:
        """更新注视交互 - 适配新的布局结构"""
        if not self.is_visible or not self.candidates:
            return None
        
        try:
            # 转换坐标到面板坐标系
            panel_point = self.convert_to_panel_coordinates(gaze_point)
            
            # 检查是否在面板范围内
            panel_bounds = self.get_panel_bounds()
            if not is_point_in_rectangle(panel_point, panel_bounds[0], panel_bounds[1], 
                                       panel_bounds[2] - panel_bounds[0], panel_bounds[3] - panel_bounds[1]):
                # 清除之前的悬停状态
                if self.current_hovered_index is not None:
                    self.update_button_appearance(self.current_hovered_index, "normal")
                    self.candidate_buttons[self.current_hovered_index].stop_hover()
                    self.current_hovered_index = None
                return None
            
            # 检查每个候选词按钮
            for index, candidate_button in self.candidate_buttons.items():
                if candidate_button.contains_point(panel_point):
                    # 开始悬停
                    if self.current_hovered_index != index:
                        # 清除之前的悬停
                        if self.current_hovered_index is not None:
                            self.update_button_appearance(self.current_hovered_index, "normal")
                            self.candidate_buttons[self.current_hovered_index].stop_hover()
                        
                        # 开始新的悬停
                        self.current_hovered_index = index
                        candidate_button.start_hover()
                        self.update_button_appearance(index, "hover")
                    
                    # 检查是否达到选择时间
                    if candidate_button.is_ready_for_selection():
                        # 选择候选词
                        word = self.candidates[index]
                        self.on_candidate_clicked(word, index)
                        return word, index
                    
                    # 更新进度显示
                    progress = candidate_button.get_hover_progress()
                    self.update_button_progress(index, progress)
                    return None
                else:
                    # 清除悬停状态
                    if self.current_hovered_index == index:
                        self.update_button_appearance(index, "normal")
                        candidate_button.stop_hover()
                        self.current_hovered_index = None
            
            return None
            
        except Exception as e:
            logger.error(f"注视交互更新失败: {e}")
            return None
    
    def convert_to_panel_coordinates(self, screen_point: Tuple[int, int]) -> Tuple[int, int]:
        """
        将屏幕坐标转换为面板坐标
        
        Args:
            screen_point: 屏幕坐标
        
        Returns:
            面板坐标
        """
        try:
            panel_x = self.candidates_container.winfo_rootx()
            panel_y = self.candidates_container.winfo_rooty()
            
            # 转换坐标
            local_x = screen_point[0] - panel_x
            local_y = screen_point[1] - panel_y
            
            return (local_x, local_y)
        except:
            return screen_point
    
    def update_button_appearance(self, index: int, state: str):
        """
        更新按钮外观
        
        Args:
            index: 按钮索引
            state: 状态 ("normal", "hover", "selected", "gaze_locked")
        """
        if index not in self.button_widgets:
            return
        
        button = self.button_widgets[index]
        
        if state == "normal":
            button.config(bg="white", relief="raised")
        elif state == "hover":
            button.config(bg="#e0e0e0", relief="raised")
        elif state == "selected":
            button.config(bg="#4CAF50", relief="sunken")
        elif state == "gaze_locked":
            button.config(bg="#e6f3ff", relief="raised")  # 浅蓝色背景
    
    def update_button_progress(self, index: int, progress: float):
        """
        更新按钮选择进度显示
        
        Args:
            index: 按钮索引
            progress: 进度 (0.0-1.0)
        """
        if index not in self.button_widgets:
            return
        
        button = self.button_widgets[index]
        
        # 根据进度改变颜色深度
        if progress < 0.3:
            color = "#e0e0e0"  # 浅灰色
        elif progress < 0.7:
            color = "#c0c0c0"  # 中等灰色
        else:
            color = "#90EE90"  # 浅绿色
        
        button.config(bg=color)
    
    def select_candidate_by_gaze(self, index: int) -> bool:
        """
        通过注视选择候选词
        
        Args:
            index: 候选词索引
        
        Returns:
            是否成功选择
        """
        if index not in self.candidate_buttons or index >= len(self.candidates):
            return False
        
        word = self.candidates[index]
        
        # 更新按钮外观
        self.update_button_appearance(index, "selected")
        
        # 执行选择操作
        self.on_candidate_clicked(word, index)
        
        # 重置悬停状态
        self.candidate_buttons[index].stop_hover()
        self.current_hovered_index = None
        
        return True
    
    def get_candidate_count(self) -> int:
        """获取当前候选词数量"""
        return len(self.candidates)
    
    def get_candidate_by_index(self, index: int) -> Optional[str]:
        """
        根据索引获取候选词
        
        Args:
            index: 索引
        
        Returns:
            候选词，如果索引无效则返回None
        """
        if 0 <= index < len(self.candidates):
            return self.candidates[index]
        return None
    
    def highlight_candidate(self, index: int):
        """
        高亮显示指定候选词
        
        Args:
            index: 候选词索引
        """
        if index in self.button_widgets:
            self.update_button_appearance(index, "hover")
    
    def clear_highlight(self):
        """清除所有高亮"""
        for index in self.button_widgets:
            self.update_button_appearance(index, "normal")
    
    def get_panel_bounds(self) -> Tuple[int, int, int, int]:
        """
        获取面板边界
        
        Returns:
            (x, y, width, height)
        """
        try:
            x = self.panel_frame.winfo_rootx()
            y = self.panel_frame.winfo_rooty()
            width = self.panel_frame.winfo_width()
            height = self.panel_frame.winfo_height()
            return (x, y, width, height)
        except:
            return (0, 0, 600, 200)
    
    def is_panel_visible(self) -> bool:
        """检查面板是否可见"""
        return self.is_visible
