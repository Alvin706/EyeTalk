#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EyeTalk - 眼语中文眼动输入辅助系统
主程序入口文件

基于普通摄像头的中文眼动输入辅助系统，帮助失语及瘫痪患者
通过眼神控制实现拼音输入、中文候选词选择，并通过语音合成进行交流。

作者: EyeTalk开发团队
版本: 1.0.0
"""

import sys
import os
import traceback
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 导入必要的模块
try:
    import tkinter as tk
    from tkinter import messagebox
    
    from config.settings import SYSTEM_CONFIG, PATHS
    from utils.logger import get_logger
    from utils.file_utils import ensure_directory_exists
    from ui.main_window import ExactLayoutWindow
    
except ImportError as e:
    print(f"导入模块失败: {e}")
    print("请确保已安装所有必要的依赖包:")
    print("pip install -r requirements.txt")
    sys.exit(1)


def check_dependencies():
    """检查系统依赖"""
    missing_deps = []
    
    # 检查必要的Python包
    required_packages = [
        'cv2', 'mediapipe', 'numpy', 'pyttsx3', 'PIL', 'scipy'
    ]
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_deps.append(package)
    
    if missing_deps:
        error_msg = f"缺少必要的依赖包: {', '.join(missing_deps)}\n"
        error_msg += "请运行: pip install -r requirements.txt"
        print(error_msg)
        
        # 如果tkinter可用，显示图形化错误消息
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("依赖检查失败", error_msg)
            root.destroy()
        except:
            pass
        
        return False
    
    return True


def check_camera():
    """检查摄像头可用性"""
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            return False
        
        ret, frame = cap.read()
        cap.release()
        
        return ret and frame is not None
        
    except Exception:
        return False


def setup_directories():
    """设置必要的目录"""
    directories = [
        "logs",
        "temp",
        "config",
        os.path.dirname(PATHS["calibration_data"])
    ]
    
    for directory in directories:
        if not ensure_directory_exists(directory):
            print(f"无法创建目录: {directory}")
            return False
    
    return True


def show_startup_info():
    """显示启动信息"""
    print("=" * 60)
    print(f"  {SYSTEM_CONFIG['app_name']} v{SYSTEM_CONFIG['version']}")
    print("  眼语中文眼动输入辅助系统")
    print("=" * 60)
    print()
    print("系统检查中...")


def show_system_requirements():
    """显示系统要求"""
    requirements = """
系统要求:
- Python 3.8 或更高版本
- 摄像头设备
- 支持的操作系统: Windows, macOS, Linux

功能特性:
- 基于MediaPipe的眼动追踪
- 拼音输入和中文候选词选择
- 离线语音合成
- 用户校准系统
- 眨眼检测和确认

使用说明:
1. 首次使用建议进行校准
2. 通过注视选择拼音字母
3. 选择候选词完成输入
4. 系统自动语音播报
"""
    print(requirements)


def main():
    """主函数"""
    try:
        # 显示启动信息
        show_startup_info()
        
        # 检查依赖
        if not check_dependencies():
            return 1
        print("✓ 依赖检查通过")
        
        # 设置目录
        if not setup_directories():
            print("✗ 目录设置失败")
            return 1
        print("✓ 目录设置完成")
        
        # 初始化日志系统
        logger = get_logger("main")
        logger.info("EyeTalk 系统启动")
        
        # 检查摄像头
        camera_available = check_camera()
        if not camera_available:
            error_msg = "未检测到可用的摄像头设备"
            print(f"✗ {error_msg}")
            logger.warning(error_msg)
        else:
            print("✓ 摄像头检查通过")
        
        print("\n启动用户界面...")
        logger.info("启动主窗口界面")

        # 创建并运行主窗口
        app = ExactLayoutWindow(camera_available=camera_available)
        app.run()
        
        logger.info("EyeTalk 系统正常退出")
        return 0
        
    except KeyboardInterrupt:
        print("\n用户中断程序")
        return 0
        
    except Exception as e:
        error_msg = f"程序运行时发生错误: {e}"
        print(f"✗ {error_msg}")
        
        # 记录详细错误信息
        try:
            logger = get_logger("main")
            logger.error(f"程序异常退出: {e}")
            logger.error(f"错误详情:\n{traceback.format_exc()}")
        except:
            pass
        
        # 显示错误对话框
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("程序错误", f"{error_msg}\n\n请查看日志文件获取详细信息")
            root.destroy()
        except:
            pass
        
        return 1


def show_help():
    """显示帮助信息"""
    help_text = f"""
{SYSTEM_CONFIG['app_name']} v{SYSTEM_CONFIG['version']} - 使用帮助

用法:
    python main.py              启动程序
    python main.py --help       显示此帮助信息
    python main.py --version    显示版本信息
    python main.py --check      检查系统环境

选项:
    --help, -h      显示帮助信息
    --version, -v   显示版本信息
    --check, -c     检查系统环境和依赖
    --debug, -d     启用调试模式

示例:
    python main.py              # 正常启动
    python main.py --check      # 检查环境
    python main.py --debug      # 调试模式启动

更多信息请参考 README.md 文件。
"""
    print(help_text)


def show_version():
    """显示版本信息"""
    print(f"{SYSTEM_CONFIG['app_name']} v{SYSTEM_CONFIG['version']}")


def check_environment():
    """检查系统环境"""
    print("系统环境检查:")
    print("-" * 40)
    
    # Python版本
    print(f"Python版本: {sys.version}")
    
    # 依赖检查
    print("\n依赖包检查:")
    required_packages = [
        ('opencv-python', 'cv2'),
        ('mediapipe', 'mediapipe'),
        ('numpy', 'numpy'),
        ('pyttsx3', 'pyttsx3'),
        ('Pillow', 'PIL'),
        ('scipy', 'scipy')
    ]
    
    for package_name, import_name in required_packages:
        try:
            __import__(import_name)
            print(f"  ✓ {package_name}")
        except ImportError:
            print(f"  ✗ {package_name} (未安装)")
    
    # 摄像头检查
    print(f"\n摄像头检查: {'✓ 可用' if check_camera() else '✗ 不可用'}")
    
    # 目录检查
    print(f"\n目录权限: {'✓ 正常' if setup_directories() else '✗ 异常'}")
    
    print("\n环境检查完成")


if __name__ == "__main__":
    # 处理命令行参数
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        
        if arg in ['--help', '-h']:
            show_help()
            sys.exit(0)
        elif arg in ['--version', '-v']:
            show_version()
            sys.exit(0)
        elif arg in ['--check', '-c']:
            check_environment()
            sys.exit(0)
        elif arg in ['--debug', '-d']:
            # 启用调试模式
            os.environ['EYETALK_DEBUG'] = '1'
        elif arg in ['--requirements', '-r']:
            show_system_requirements()
            sys.exit(0)
        else:
            print(f"未知参数: {arg}")
            print("使用 --help 查看帮助信息")
            sys.exit(1)
    
    # 运行主程序
    exit_code = main()
    sys.exit(exit_code)
