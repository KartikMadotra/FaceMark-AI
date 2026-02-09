#!/usr/bin/env python3
"""
AI Attendance System - Setup Verification Script
Run this to check if everything is properly configured
"""

import os
import sys
import json

def print_status(message, status):
    """Print colored status message"""
    if status:
        print(f"✅ {message}")
    else:
        print(f"❌ {message}")
    return status

def check_files():
    """Check if all required files exist"""
    print("\n📁 Checking Required Files...")
    files = {
        'server.py': 'Flask server',
        'camera_engine.py': 'Camera recognition engine',
        'dashboard.html': 'Web dashboard',
        'script.js': 'Frontend JavaScript',
        'styles.css': 'Stylesheet',
        'student_data.json': 'Student database',
        'requirements.txt': 'Dependencies list'
    }
    
    all_good = True
    for file, description in files.items():
        exists = os.path.isfile(file)
        print_status(f"{description}: {file}", exists)
        all_good = all_good and exists
    
    return all_good

def check_directories():
    """Check if required directories exist"""
    print("\n📂 Checking Required Directories...")
    dirs = {
        'images_students': 'Student photos',
        'attendance_records': 'Attendance records'
    }
    
    all_good = True
    for dir_name, description in dirs.items():
        exists = os.path.isdir(dir_name)
        if not exists:
            print(f"⚠️  {description} directory missing, creating...")
            os.makedirs(dir_name, exist_ok=True)
            exists = True
        print_status(f"{description}: {dir_name}/", exists)
        all_good = all_good and exists
    
    return all_good

def check_dependencies():
    """Check if required Python packages are installed"""
    print("\n📦 Checking Python Dependencies...")
    packages = {
        'flask': 'Flask web framework',
        'flask_cors': 'Flask CORS support',
        'cv2': 'OpenCV',
        'face_recognition': 'Face recognition',
        'pandas': 'Data processing',
        'pyttsx3': 'Text to speech',
        'PIL': 'Image processing'
    }
    
    all_good = True
    for package, description in packages.items():
        try:
            __import__(package)
            print_status(f"{description} ({package})", True)
        except ImportError:
            print_status(f"{description} ({package}) - MISSING!", False)
            all_good = False
    
    return all_good

def check_student_data():
    """Check student database"""
    print("\n👥 Checking Student Database...")
    try:
        with open('student_data.json', 'r') as f:
            data = json.load(f)
            count = len(data)
            print_status(f"Student database readable", True)
            print(f"   📊 Registered students: {count}")
            
            # Check images
            if count > 0:
                print("\n   Checking student images...")
                for key in data.keys():
                    img_path = f"images_students/{key}.jpg"
                    exists = os.path.isfile(img_path)
                    name = data[key].get('name', key)
                    print_status(f"   {name}: {img_path}", exists)
            else:
                print("   ℹ️  No students registered yet")
            
            return True
    except Exception as e:
        print_status(f"Student database error: {e}", False)
        return False

def check_ports():
    """Check if required ports are available"""
    print("\n🌐 Checking Network Ports...")
    import socket
    
    def is_port_available(port):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('localhost', port))
        sock.close()
        return result != 0
    
    port_5000 = is_port_available(5000)
    if port_5000:
        print_status("Port 5000 available for server", True)
    else:
        print_status("Port 5000 in use (server might be running)", True)
        print("   ℹ️  This is OK if server is already running")
    
    return True

def print_instructions():
    """Print startup instructions"""
    print("\n" + "="*60)
    print("🚀 STARTUP INSTRUCTIONS")
    print("="*60)
    print("\n1️⃣  Start the Web Server:")
    print("   python server.py")
    print("\n2️⃣  Start the Camera Engine (in new terminal):")
    print("   python camera_engine.py")
    print("\n3️⃣  Open your browser:")
    print("   http://localhost:5000")
    print("\n" + "="*60)

def main():
    """Main verification function"""
    print("="*60)
    print("🎓 AI ATTENDANCE SYSTEM - SETUP VERIFICATION")
    print("="*60)
    
    results = []
    results.append(check_files())
    results.append(check_directories())
    results.append(check_dependencies())
    results.append(check_student_data())
    results.append(check_ports())
    
    print("\n" + "="*60)
    if all(results):
        print("✅ ALL CHECKS PASSED!")
        print("="*60)
        print_instructions()
        return 0
    else:
        print("❌ SOME CHECKS FAILED")
        print("="*60)
        print("\n⚠️  Please fix the issues above before starting the system.")
        print("\nTo install missing dependencies:")
        print("   pip install flask flask-cors opencv-python face-recognition pandas pyttsx3 pillow")
        return 1

if __name__ == "__main__":
    sys.exit(main())
