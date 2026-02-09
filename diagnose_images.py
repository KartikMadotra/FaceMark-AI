#!/usr/bin/env python3
"""
Diagnostic Script for AI Attendance System
Checks student data and images to identify issues
"""

import os
import json
from PIL import Image

def check_student_images():
    """Check all student data and images"""
    
    print("=" * 60)
    print("🔍 AI ATTENDANCE SYSTEM - IMAGE DIAGNOSTIC")
    print("=" * 60)
    print()
    
    # Check directories
    print("📁 Checking Directories...")
    
    if os.path.exists("images_students"):
        print("✅ images_students/ folder exists")
    else:
        print("❌ images_students/ folder NOT FOUND")
        return
    
    if os.path.exists("student_data.json"):
        print("✅ student_data.json file exists")
    else:
        print("❌ student_data.json file NOT FOUND")
        return
    
    print()
    
    # Load student data
    print("📋 Loading Student Data...")
    try:
        with open("student_data.json", "r") as f:
            student_data = json.load(f)
        print(f"✅ Successfully loaded data for {len(student_data)} students")
    except Exception as e:
        print(f"❌ Error loading student_data.json: {e}")
        return
    
    print()
    print("=" * 60)
    print("STUDENT DATA & IMAGE STATUS")
    print("=" * 60)
    print()
    
    # Check each student
    for key, data in student_data.items():
        print(f"Student Key: {key}")
        print(f"  Name: {data.get('name', 'N/A')}")
        print(f"  ID: {data.get('id', 'N/A')}")
        print(f"  Class: {data.get('class', 'N/A')}")
        
        # Check image
        expected_image = f"images_students/{key}.jpg"
        print(f"  Expected Image: {expected_image}")
        
        if os.path.exists(expected_image):
            print(f"  ✅ IMAGE FOUND")
            
            # Try to load image
            try:
                img = Image.open(expected_image)
                width, height = img.size
                print(f"     Size: {width}x{height}")
                print(f"     Format: {img.format}")
                print(f"     Mode: {img.mode}")
            except Exception as e:
                print(f"  ❌ ERROR LOADING IMAGE: {e}")
        else:
            print(f"  ❌ IMAGE NOT FOUND")
            
            # Check for other possible filenames
            possible_names = [
                f"images_students/{key}.jpg",
                f"images_students/{key}.jpeg",
                f"images_students/{key}.png",
                f"images_students/{key.lower()}.jpg",
                f"images_students/{data.get('name', '').upper()}.jpg",
                f"images_students/{data.get('name', '')}.jpg",
            ]
            
            found_alternative = False
            for alt in possible_names:
                if os.path.exists(alt):
                    print(f"     ⚠️  Found at: {alt}")
                    found_alternative = True
            
            if not found_alternative:
                print(f"     💡 Tip: Upload image through dashboard")
        
        print()
    
    # List all files in images_students
    print("=" * 60)
    print("📂 ALL FILES IN images_students/ FOLDER:")
    print("=" * 60)
    
    files = os.listdir("images_students")
    if files:
        for idx, file in enumerate(sorted(files), 1):
            filepath = os.path.join("images_students", file)
            size = os.path.getsize(filepath)
            print(f"{idx}. {file} ({size} bytes)")
    else:
        print("⚠️  Folder is empty!")
    
    print()
    print("=" * 60)
    print("RECOMMENDATIONS:")
    print("=" * 60)
    print()
    
    # Provide recommendations
    missing_images = []
    for key in student_data.keys():
        if not os.path.exists(f"images_students/{key}.jpg"):
            missing_images.append(key)
    
    if missing_images:
        print("⚠️  Missing Images:")
        for student in missing_images:
            print(f"   - {student}")
        print()
        print("💡 To fix:")
        print("   1. Open Streamlit dashboard: streamlit run dashboard.py")
        print("   2. Go to: Student Management → Edit Student")
        print("   3. Select the student")
        print("   4. Upload a new photo")
        print("   5. Click 'Save Changes'")
    else:
        print("✅ All students have images!")
    
    print()
    print("=" * 60)

if __name__ == "__main__":
    try:
        check_student_images()
    except Exception as e:
        print(f"❌ Error running diagnostic: {e}")
        import traceback
        traceback.print_exc()