import numpy as np
import cv2
import pyautogui
import time
from datetime import datetime
import threading
import os
import keyboard  # 用于监听键盘事件

class ScreenRecorder:
    def __init__(self, output_dir="recordings", fps=15.0, resolution=None):
        """
        初始化屏幕录制器
        
        Args:
            output_dir: 视频保存目录
            fps: 录制帧率
            resolution: 录制分辨率 (width, height)，None则使用全屏
        """
        self.output_dir = output_dir
        self.fps = fps
        self.resolution = resolution or self.get_screen_resolution()
        self.running = False
        self.recording_thread = None
        self.output_file = None
        self.recording_started = False  # 记录是否已开始录制
        
        # 创建输出目录
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def get_screen_resolution(self):
        """获取屏幕分辨率"""
        screen_size = pyautogui.size()
        return (screen_size[0], screen_size[1])
    
    def start_recording(self):
        """开始屏幕录制"""
        if self.running:
            print("已经在录制中...")
            return
        
        self.running = True
        self.recording_started = True
        
        # 生成带时间戳的文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.output_file = os.path.join(self.output_dir, f"screen_recording_{timestamp}.mp4")
        
        # 定义视频编码器和创建VideoWriter对象
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(self.output_file, fourcc, self.fps, self.resolution)
        
        print(f"开始录制屏幕...")
        print(f"录制分辨率: {self.resolution[0]}x{self.resolution[1]}")
        print(f"帧率: {self.fps} FPS")
        print(f"按 Ctrl+C 停止录制")
        
        start_time = time.time()
        
        try:
            while self.running:
                # 捕获屏幕
                img = pyautogui.screenshot()
                
                # 转换为OpenCV格式
                frame = np.array(img)
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # 写入视频
                out.write(frame)
                
                # 控制录制速度，确保帧率稳定
                elapsed = time.time() - start_time
                expected_frames = int(elapsed * self.fps)
                actual_frames = out.get(cv2.CAP_PROP_FRAME_COUNT)
                
                if actual_frames > expected_frames:
                    time.sleep(0.01)
        
        except KeyboardInterrupt:
            pass
        
        finally:
            # 释放资源
            out.release()
            self.running = False
            self.recording_started = False
            elapsed_time = time.time() - start_time
            print(f"\n录制已停止")
            print(f"视频已保存至: {self.output_file}")
            print(f"录制时长: {elapsed_time:.2f} 秒")
            print(f"预计帧数: {int(elapsed_time * self.fps)}")
            print(f"实际帧数: {int(out.get(cv2.CAP_PROP_FRAME_COUNT))}")
    
    def stop_recording(self):
        """停止屏幕录制"""
        self.running = False
    
    def start_recording_in_background(self):
        """在后台线程开始录制"""
        if not self.recording_started:
            self.recording_thread = threading.Thread(target=self.start_recording)
            self.recording_thread.daemon = True
            self.recording_thread.start()

def main():
    # 创建录制器实例
    recorder = ScreenRecorder(
        output_dir="screen_recordings",
        fps=15.0,  # 可以根据需要调整帧率
        # resolution=(1920, 1080)  # 可以指定分辨率
    )
    
    print("屏幕录制程序已启动")
    print("按 Ctrl+S 开始录制")
    print("按 Ctrl+C 停止录制")
    
    # 注册Ctrl+S快捷键事件
    keyboard.add_hotkey('ctrl+s', recorder.start_recording_in_background)
    
    try:
        # 保持程序运行，等待快捷键
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        if recorder.running:
            recorder.stop_recording()
            # 等待录制线程结束
            if recorder.recording_thread:
                recorder.recording_thread.join()
        print("\n程序已退出")
    except Exception as e:
        print(f"发生错误: {str(e)}")

if __name__ == "__main__":
    main()
    