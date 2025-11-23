"""
Build script to create standalone executable using PyInstaller
Run this to create a .exe file that can be distributed
"""

import subprocess
import sys
from pathlib import Path

def main():
    print("=" * 60)
    print("Building Smart Classroom Monitoring System Executable")
    print("=" * 60)
    print()
    
    # Check if PyInstaller is installed
    try:
        import PyInstaller
        print("✅ PyInstaller found")
    except ImportError:
        print("❌ PyInstaller not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✅ PyInstaller installed")
    
    print()
    print("Building executable...")
    print("This may take a few minutes...")
    print()
    
    # PyInstaller command
    cmd = [
        "pyinstaller",
        "--name=ClassroomMonitor",
        "--windowed",  # No console window
        "--onefile",   # Single executable
        "--icon=NONE",  # Add icon if you have one
        "--add-data=emotion_detection_model.h5;.",
        "--add-data=deploy.prototxt;.",
        "--add-data=res10_300x300_ssd_iter_140000.caffemodel;.",
        "--hidden-import=sklearn.utils._weight_vector",
        "--hidden-import=cv2",
        "--hidden-import=mediapipe",
        "--hidden-import=tensorflow",
        "--hidden-import=pandas",
        "--hidden-import=openpyxl",
        "--clean",
        "classroom_monitor_app.py"
    ]
    
    try:
        subprocess.check_call(cmd)
        print()
        print("=" * 60)
        print("✅ Build completed successfully!")
        print("=" * 60)
        print()
        print("Executable location: dist/ClassroomMonitor.exe")
        print()
        print("Note: The .exe file needs to be in the same folder as:")
        print("  - emotion_detection_model.h5")
        print("  - deploy.prototxt")
        print("  - res10_300x300_ssd_iter_140000.caffemodel")
        print("  - student image/ folder")
        print()
        
    except subprocess.CalledProcessError as e:
        print()
        print("=" * 60)
        print("❌ Build failed!")
        print("=" * 60)
        print(f"Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
