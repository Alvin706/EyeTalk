"""
校准界面模块
提供眼动追踪校准的用户界面
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Tuple, Callable, Optional, Dict, Any
import math

from config.settings import UI_CONFIG, CALIBRATION_CONFIG
from input_system.tts_engine import switch_gender, get_current_gender
from utils.logger import get_logger

logger = get_logger(__name__)


class CalibrationUI:
    """校准界面"""
    
    def __init__(self, parent: tk.Widget, on_calibration_complete: Callable[[bool], None] = None):
        """
        初始化校准界面
        
        Args:
            parent: 父窗口
            on_calibration_complete: 校准完成回调函数
        """
        self.parent = parent
        self.on_calibration_complete = on_calibration_complete
        
        # 界面状态
        self.is_visible = False
        self.current_point = None
        self.calibration_progress = 0.0
        self.point_progress = 0.0
        
        # 创建界面
        self.create_calibration_ui()
        
        logger.info("校准界面初始化完成")
    
    def create_calibration_ui(self):
        """创建校准界面"""
        # 创建全屏覆盖框架 - 使用Frame而不是Toplevel
        self.calibration_frame = tk.Frame(self.parent)
        self.calibration_frame.configure(bg='black')

        # 立即隐藏窗口，避免闪烁
        self.calibration_frame.pack_forget()

        # 创建画布用于绘制校准点
        self.canvas = tk.Canvas(
            self.calibration_frame,
            bg='black',
            highlightthickness=0
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # 创建信息显示区域
        self.create_info_panel()

        # 确保隐藏状态
        self.is_visible = False
    
    def create_info_panel(self):
        """创建信息显示面板"""
        # 信息面板框架
        self.info_frame = tk.Frame(
            self.calibration_frame,
            bg='black'
        )
        self.info_frame.place(relx=0.5, rely=0.1, anchor=tk.CENTER)
        
        # 标题
        self.title_label = tk.Label(
            self.info_frame,
            text="眼动追踪校准",
            font=('Arial', 24, "bold"),
            fg='white',
            bg='black'
        )
        self.title_label.pack(pady=10)
        
        # 说明文字
        self.instruction_label = tk.Label(
            self.info_frame,
            text="请注视屏幕上出现的红色圆点，直到它消失",
            font=('Arial', 16),
            fg='white',
            bg='black'
        )
        self.instruction_label.pack(pady=5)
        
        # 进度显示
        self.progress_label = tk.Label(
            self.info_frame,
            text="准备开始校准...",
            font=('Arial', 14),
            fg='yellow',
            bg='black'
        )
        self.progress_label.pack(pady=5)
        
        # 进度条
        self.progress_bar = ttk.Progressbar(
            self.info_frame,
            length=300,
            mode='determinate'
        )
        self.progress_bar.pack(pady=5)
        
        # 点进度条
        self.point_progress_bar = ttk.Progressbar(
            self.info_frame,
            length=300,
            mode='determinate'
        )
        self.point_progress_bar.pack(pady=5)
        
        # 创建控制按钮
        self.create_control_buttons()
    
    def create_control_buttons(self):
        """创建控制按钮"""
        button_frame = tk.Frame(self.info_frame, bg='black')
        button_frame.pack(pady=10)
        
        # 开始按钮
        self.start_button = tk.Button(
            button_frame,
            text="开始校准",
            font=('Arial', 14, 'bold'),
            bg='#4CAF50',
            fg='#0066CC',  # 蓝色文字
            relief='raised',
            bd=2,
            command=self.start_calibration
        )
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        # 重新开始按钮
        self.restart_button = tk.Button(
            button_frame,
            text="重新开始",
            font=('Arial', 14, 'bold'),
            bg='#FF9800',
            fg='#0066CC',  # 蓝色文字
            relief='raised',
            bd=2,
            command=self.restart_calibration
        )
        self.restart_button.pack(side=tk.LEFT, padx=5)
        
        # 性别切换按钮
        self.gender_button = tk.Button(
            button_frame,
            text="切换性别",  # 初始文本，稍后会更新
            font=('Arial', 14, 'bold'),
            bg='#9C27B0',  # 紫色背景
            fg='#0066CC',  # 蓝色文字
            relief='raised',
            bd=2,
            command=self.switch_gender
        )
        self.gender_button.pack(side=tk.LEFT, padx=5)
        
        # 退出按钮
        self.exit_button = tk.Button(
            button_frame,
            text="退出校准",
            font=('Arial', 14, 'bold'),
            bg='#F44336',
            fg='#0066CC',  # 蓝色文字
            relief='raised',
            bd=2,
            command=self.exit_calibration
        )
        self.exit_button.pack(side=tk.LEFT, padx=5)
    
    def show_calibration(self):
        """显示校准界面"""
        try:
            # 隐藏主界面的所有组件
            for widget in self.parent.winfo_children():
                widget.pack_forget()
            
            # 显示校准框架
            self.calibration_frame.pack(fill=tk.BOTH, expand=True)
            
            # 更新性别按钮文本
            self.update_gender_button_text()
            
            # 绑定ESC键退出
            self.calibration_frame.bind('<Escape>', self.exit_calibration)
            
            # 强制更新界面
            self.parent.update()
            
            self.is_visible = True
            logger.info("校准界面已显示")
        except Exception as e:
            logger.error(f"显示校准界面失败: {e}")
    
    def hide_calibration(self):
        """隐藏校准界面"""
        try:
            # 隐藏校准框架
            self.calibration_frame.pack_forget()
            
            # 使用更安全的恢复方式，而不是重新创建整个界面
            if hasattr(self.parent, 'restore_main_interface'):
                self.parent.restore_main_interface()
            else:
                # 如果restore_main_interface不存在，尝试简单的恢复
                try:
                    # 重新显示主界面的所有组件
                    for widget in self.parent.winfo_children():
                        if widget != self.calibration_frame:
                            widget.pack()
                except Exception as e:
                    logger.error(f"简单恢复主界面失败: {e}")
            
            self.is_visible = False
            logger.info("校准界面已隐藏")
        except Exception as e:
            logger.error(f"隐藏校准界面失败: {e}")
            # 如果隐藏失败，尝试强制退出
            try:
                self.calibration_frame.pack_forget()
                self.is_visible = False
                logger.info("强制隐藏校准界面")
            except Exception as e2:
                logger.error(f"强制隐藏也失败: {e2}")
    
    def start_calibration(self):
        """开始校准"""
        try:
            self.start_button.config(state=tk.DISABLED)
            self.restart_button.config(state=tk.DISABLED)
            
            # 隐藏信息面板
            self.info_frame.place_forget()
            
            logger.info("开始校准过程")
        except Exception as e:
            logger.error(f"开始校准失败: {e}")
    
    def restart_calibration(self):
        """重新开始校准"""
        try:
            self.start_calibration()
            logger.info("重新开始校准")
        except Exception as e:
            logger.error(f"重新开始校准失败: {e}")
    
    def exit_calibration(self, event=None):
        """退出校准"""
        try:
            logger.info("开始退出校准")
            
            # 隐藏校准界面
            self.hide_calibration()
            
            # 调用回调函数
            if self.on_calibration_complete:
                try:
                    self.on_calibration_complete(False)
                except Exception as e:
                    logger.error(f"校准完成回调失败: {e}")
            
            # 重启系统
            logger.info("准备重启系统")
            self._restart_system()
            
            logger.info("退出校准完成")
        except Exception as e:
            logger.error(f"退出校准失败: {e}")
            # 如果退出失败，尝试强制退出并重启
            try:
                self.calibration_frame.pack_forget()
                self.is_visible = False
                logger.info("强制退出校准并重启")
                self._restart_system()
            except Exception as e2:
                logger.error(f"强制退出也失败: {e2}")
    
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
                self.parent.root.quit()
            except:
                pass
    
    def update_calibration_progress(self, progress_info: Dict[str, Any]):
        """
        更新校准进度
        
        Args:
            progress_info: 校准进度信息
        """
        if not self.is_visible:
            return
        
        try:
            is_calibrating = progress_info.get("is_calibrating", False)
            
            if not is_calibrating:
                # 校准完成或未开始
                self.show_completion_info(progress_info)
                return
            
            # 更新当前校准点
            current_point = progress_info.get("current_point")
            if current_point != self.current_point:
                self.current_point = current_point
                self.draw_calibration_point(current_point)
            
            # 更新进度信息
            overall_progress = progress_info.get("progress", 0.0)
            point_progress = progress_info.get("point_progress", 0.0)
            current_index = progress_info.get("current_point_index", 0)
            total_points = progress_info.get("total_points", 9)
            remaining_time = progress_info.get("remaining_time", 0.0)
            
            # 更新进度条
            self.progress_bar['value'] = overall_progress * 100
            self.point_progress_bar['value'] = point_progress * 100
            
            # 更新文字信息
            progress_text = f"校准进度: {current_index + 1}/{total_points} - 剩余时间: {remaining_time:.1f}秒"
            
            # 在画布上显示进度信息
            self.canvas.delete("progress_text")
            self.canvas.create_text(
                self.canvas.winfo_width() // 2,
                50,
                text=progress_text,
                fill='white',
                font=('Arial', 16),
                tags="progress_text"
            )
        except Exception as e:
            logger.error(f"更新校准进度失败: {e}")
    
    def draw_calibration_point(self, point: Tuple[int, int]):
        """
        绘制校准点
        
        Args:
            point: 校准点坐标
        """
        if not point:
            return
        
        try:
            # 清除之前的校准点
            self.canvas.delete("calibration_point")
            
            x, y = point
            radius = 20
            
            # 绘制红色圆点
            self.canvas.create_oval(
                x - radius, y - radius,
                x + radius, y + radius,
                fill='red',
                outline='white',
                width=2,
                tags="calibration_point"
            )
            
            # 绘制中心十字线
            self.canvas.create_line(
                x - radius - 5, y,
                x + radius + 5, y,
                fill='white',
                width=2,
                tags="calibration_point"
            )
            self.canvas.create_line(
                x, y - radius - 5,
                x, y + radius + 5,
                fill='white',
                width=2,
                tags="calibration_point"
            )
        except Exception as e:
            logger.error(f"绘制校准点失败: {e}")
    
    def draw_progress_circle(self, point: Tuple[int, int], progress: float):
        """
        绘制进度圆圈
        
        Args:
            point: 校准点坐标
            progress: 进度 (0.0-1.0)
        """
        if not point:
            return
        
        try:
            # 清除之前的进度圆圈
            self.canvas.delete("progress_circle")
            
            x, y = point
            radius = 30
            
            # 绘制进度圆圈
            start_angle = -90  # 从顶部开始
            extent = progress * 360
            
            self.canvas.create_arc(
                x - radius, y - radius,
                x + radius, y + radius,
                start=start_angle,
                extent=extent,
                fill='yellow',
                outline='white',
                width=3,
                tags="progress_circle"
            )
        except Exception as e:
            logger.error(f"绘制进度圆圈失败: {e}")
    
    def show_completion_info(self, result_info: Dict[str, Any]):
        """
        显示完成信息
        
        Args:
            result_info: 结果信息
        """
        try:
            # 清除画布
            self.canvas.delete("all")
            
            # 显示完成信息
            accuracy = result_info.get("accuracy", 0.0)
            is_success = result_info.get("is_success", False)
            
            if is_success:
                title = "校准完成"
                message = f"校准成功！\n准确率: {accuracy:.1f}%"
                color = "green"
            else:
                title = "校准失败"
                message = f"校准失败\n准确率: {accuracy:.1f}%\n请重新校准"
                color = "red"
            
            # 在画布中央显示结果
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()
            
            self.canvas.create_text(
                canvas_width // 2,
                canvas_height // 2 - 50,
                text=title,
                fill=color,
                font=('Arial', 24, 'bold')
            )
            
            self.canvas.create_text(
                canvas_width // 2,
                canvas_height // 2 + 50,
                text=message,
                fill='white',
                font=('Arial', 16)
            )
            
            # 显示按钮
            self.start_button.config(state=tk.NORMAL)
            self.restart_button.config(state=tk.NORMAL)
            self.info_frame.place(relx=0.5, rely=0.8, anchor=tk.CENTER)
            
        except Exception as e:
            logger.error(f"显示完成信息失败: {e}")
    
    def complete_calibration_success(self):
        """校准成功完成"""
        try:
            if self.on_calibration_complete:
                self.on_calibration_complete(True)
            logger.info("校准成功完成")
        except Exception as e:
            logger.error(f"校准成功完成处理失败: {e}")
    
    def get_canvas_size(self) -> Tuple[int, int]:
        """获取画布尺寸"""
        try:
            return (self.canvas.winfo_width(), self.canvas.winfo_height())
        except Exception as e:
            logger.error(f"获取画布尺寸失败: {e}")
            return (800, 600)
    
    def is_calibration_visible(self) -> bool:
        """检查校准界面是否可见"""
        return self.is_visible
    
    def set_calibration_instructions(self, instructions: str):
        """设置校准说明"""
        try:
            self.instruction_label.config(text=instructions)
        except Exception as e:
            logger.error(f"设置校准说明失败: {e}")
    
    def show_error_message(self, error_message: str):
        """显示错误信息"""
        try:
            messagebox.showerror("校准错误", error_message)
        except Exception as e:
            logger.error(f"显示错误信息失败: {e}")
    
    def switch_gender(self):
        """切换性别"""
        try:
            # 切换性别
            success = switch_gender()
            if success:
                current_gender = get_current_gender()
                gender_text = "女性" if current_gender == "female" else "男性"
                
                # 更新按钮文本
                self.gender_button.config(text=f"当前: {gender_text}")
                
                # 显示提示信息
                messagebox.showinfo("性别切换", f"已切换到{gender_text}语音")
                
                logger.info(f"性别切换成功: {gender_text}")
            else:
                messagebox.showerror("性别切换", "性别切换失败")
                logger.error("性别切换失败")
                
        except Exception as e:
            logger.error(f"性别切换失败: {e}")
            messagebox.showerror("性别切换", f"性别切换失败: {e}")
    
    def update_gender_button_text(self):
        """更新性别按钮文本"""
        try:
            current_gender = get_current_gender()
            gender_text = "女性" if current_gender == "female" else "男性"
            self.gender_button.config(text=f"当前: {gender_text}")
        except Exception as e:
            logger.error(f"更新性别按钮文本失败: {e}")
