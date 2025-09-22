import numpy as np
import cv2
import pyautogui
import time
from datetime import datetime
import threading
import os
import keyboard  # For listening to keyboard events

class ScreenRecorder:
    def __init__(self, output_dir="recordings", fps=15.0, resolution=None):
        """
        Initialize the screen recorder
        
        Args:
            output_dir: Directory to save recorded videos
            fps: Recording frame rate
            resolution: Recording resolution (width, height), None for full screen
        """
        self.output_dir = output_dir
        self.fps = fps
        self.resolution = resolution or self.get_screen_resolution()
        self.running = False
        self.recording_thread = None
        self.output_file = None
        self.recording_started = False  # Track if recording has started
        
        # Create output directory if it doesn't exist
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def get_screen_resolution(self):
        """Get the screen resolution"""
        screen_size = pyautogui.size()
        return (screen_size[0], screen_size[1])
    
    def start_recording(self):
        """Start screen recording"""
        if self.running:
            print("Already recording...")
            return
        
        self.running = True
        self.recording_started = True
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.output_file = os.path.join(self.output_dir, f"screen_recording_{timestamp}.mp4")
        
        # Define video codec and create VideoWriter object
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(self.output_file, fourcc, self.fps, self.resolution)
        
        print(f"Starting screen recording...")
        print(f"Recording resolution: {self.resolution[0]}x{self.resolution[1]}")
        print(f"Frame rate: {self.fps} FPS")
        print(f"Press Ctrl+C to stop recording")
        
        start_time = time.time()
        
        try:
            while self.running:
                # Capture screen
                img = pyautogui.screenshot()
                
                # Convert to OpenCV format
                frame = np.array(img)
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Write frame to video
                out.write(frame)
                
                # Control recording speed to maintain stable frame rate
                elapsed = time.time() - start_time
                expected_frames = int(elapsed * self.fps)
                actual_frames = out.get(cv2.CAP_PROP_FRAME_COUNT)
                
                if actual_frames > expected_frames:
                    time.sleep(0.01)
        
        except KeyboardInterrupt:
            pass
        
        finally:
            # Release resources
            out.release()
            self.running = False
            self.recording_started = False
            elapsed_time = time.time() - start_time
            print(f"\nRecording stopped")
            print(f"Video saved to: {self.output_file}")
            print(f"Recording duration: {elapsed_time:.2f} seconds")
            print(f"Expected frames: {int(elapsed_time * self.fps)}")
            print(f"Actual frames: {int(out.get(cv2.CAP_PROP_FRAME_COUNT))}")
    
    def stop_recording(self):
        """Stop screen recording"""
        self.running = False
    
    def start_recording_in_background(self):
        """Start recording in a background thread"""
        if not self.recording_started:
            self.recording_thread = threading.Thread(target=self.start_recording)
            self.recording_thread.daemon = True
            self.recording_thread.start()

def main():
    # Create recorder instance
    recorder = ScreenRecorder(
        output_dir="screen_recordings",
        fps=15.0,  # You can adjust the frame rate as needed
        # resolution=(1920, 1080)  # You can specify resolution if needed
    )
    
    print("Screen recorder started")
    print("Press Ctrl+S to start recording")
    print("Press Ctrl+C to stop recording")
    
    # Register Ctrl+S hotkey event
    keyboard.add_hotkey('ctrl+s', recorder.start_recording_in_background)
    
    try:
        # Keep program running and wait for hotkeys
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        if recorder.running:
            recorder.stop_recording()
            # Wait for recording thread to finish
            if recorder.recording_thread:
                recorder.recording_thread.join()
        print("\nProgram exited")
    except Exception as e:
        print(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    main()
    