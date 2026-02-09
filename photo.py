#!/usr/bin/env python3
"""
Quick Fix Script - Add Sample Image for Testing
This creates a placeholder image for students who don't have photos
"""

import os
import json
from PIL import Image, ImageDraw, ImageFont

def create_placeholder_image(name, filename):
    """Create a placeholder image with student's initials"""
    
    # Create a 400x400 image with a nice gradient background
    img = Image.new('RGB', (400, 400), color=(52, 73, 94))
    draw = ImageDraw.Draw(img)
    
    # Draw a circle background
    draw.ellipse([50, 50, 350, 350], fill=(41, 128, 185))
    
    # Get initials
    initials = ''.join([word[0].upper() for word in name.split() if word])
    if len(initials) > 2:
        initials = initials[:2]
    
    # Draw initials (using default font)
    text = initials
    # Calculate text position to center it
    bbox = draw.textbbox((0, 0), text, font=None)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    # Draw text multiple times to make it bigger/bolder
    for offset_x in range(-2, 3):
        for offset_y in range(-2, 3):
            x = (400 - text_width) // 2 + offset_x * 10
            y = (400 - text_height) // 2 + offset_y * 10
            draw.text((x, y), text, fill=(255, 255, 255), font=None)
    
    # Add a border
    draw.rectangle([0, 0, 399, 399], outline=(255, 255, 255), width=5)
    
    # Save the image
    img.save(filename)
    print(f"✅ Created placeholder image: {filename}")

def fix_missing_images():
    """Create placeholder images for students without photos"""
    
    print("=" * 60)
    print("🔧 QUICK FIX - Create Placeholder Images")
    print("=" * 60)
    print()
    
    # Check if directories exist
    if not os.path.exists("images_students"):
        os.makedirs("images_students")
        print("✅ Created images_students/ folder")
    
    if not os.path.exists("student_data.json"):
        print("❌ student_data.json not found")
        print("💡 Add students through the dashboard first")
        return
    
    # Load student data
    try:
        with open("student_data.json", "r") as f:
            student_data = json.load(f)
    except Exception as e:
        print(f"❌ Error loading student_data.json: {e}")
        return
    
    print(f"📋 Found {len(student_data)} students in database")
    print()
    
    # Check each student
    fixed_count = 0
    for key, data in student_data.items():
        image_path = f"images_students/{key}.jpg"
        student_name = data.get('name', key)
        
        if not os.path.exists(image_path):
            print(f"🖼️  Creating placeholder for: {student_name}")
            create_placeholder_image(student_name, image_path)
            fixed_count += 1
        else:
            print(f"✅ {student_name}: Image already exists")
    
    print()
    print("=" * 60)
    
    if fixed_count > 0:
        print(f"✅ Created {fixed_count} placeholder image(s)")
        print()
        print("⚠️  NOTE: These are placeholder images!")
        print("   For actual face recognition, you need to:")
        print("   1. Open dashboard: streamlit run dashboard.py")
        print("   2. Go to: Student Management → Edit Student")
        print("   3. Upload a real photo of the student")
        print("   4. Click 'Save Changes'")
    else:
        print("✅ All students already have images!")
    
    print()
    print("🔍 To verify, run: python diagnose_images.py")
    print("=" * 60)

if __name__ == "__main__":
    try:
        fix_missing_images()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()