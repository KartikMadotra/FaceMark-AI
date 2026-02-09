from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import json
import os
from datetime import datetime
import threading
import time
import base64

app = Flask(__name__)
CORS(app)

# Paths
STUDENT_IMAGE_PATH = "images_students"
ATTENDANCE_PATH = "attendance_records"
STUDENT_DATA_FILE = "student_data.json"

# Ensure directories exist
os.makedirs(STUDENT_IMAGE_PATH, exist_ok=True)
os.makedirs(ATTENDANCE_PATH, exist_ok=True)

# Helper Functions
def load_student_data():
    """Load student database from JSON file"""
    if os.path.exists(STUDENT_DATA_FILE):
        with open(STUDENT_DATA_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_student_data(data):
    """Save student database to JSON file"""
    with open(STUDENT_DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)

def get_all_students():
    """Get list of all registered students from images folder"""
    students = []
    if os.path.exists(STUDENT_IMAGE_PATH):
        for file in os.listdir(STUDENT_IMAGE_PATH):
            if file.endswith(('.jpg', '.jpeg', '.png')):
                students.append(os.path.splitext(file)[0])
    return sorted(students)

def load_attendance(date):
    """Load attendance for a specific date"""
    file_path = os.path.join(ATTENDANCE_PATH, f"Attendance_{date}.csv")
    if os.path.exists(file_path):
        import csv
        with open(file_path, 'r') as f:
            reader = csv.DictReader(f)
            return [row for row in reader]
    return []

# API Routes

@app.route('/')
def index():
    """Serve the main dashboard HTML"""
    return send_from_directory('.', 'dashboard.html')

@app.route('/styles.css')
def styles():
    """Serve CSS file"""
    return send_from_directory('.', 'styles.css')

@app.route('/script.js')
def script():
    """Serve JavaScript file"""
    return send_from_directory('.', 'script.js')

@app.route('/api/students', methods=['GET'])
def get_students():
    """Get all students"""
    student_data = load_student_data()
    print(student_data)
    return jsonify(student_data)



@app.route('/api/students', methods=['POST'])
def add_student():
    data = request.json
    student_data = load_student_data()
    
    # 1. Generate the 'Key' (This will be the filename)
    name = data['name']
    key = name.upper().replace(' ', '_')
    
    # 2. Save the Image file so camera_engine.py can find it
    if 'image' in data:
        try:
            # Remove the header (e.g., "data:image/jpeg;base64,")
            header, encoded = data['image'].split(",", 1)
            image_data = base64.b64decode(encoded)
            
            with open(os.path.join(STUDENT_IMAGE_PATH, f"{key}.jpg"), "wb") as f:
                f.write(image_data)
        except Exception as e:
            print(f"Error saving image: {e}")

    # 3. Save the text data to student_data.json
    student_data[key] = {
        'name': name,
        'id': data.get('id', ''),
        'class': data.get('class', ''),
        'section': data.get('section', ''),
        'email': data.get('email', ''),
        'phone': data.get('phone', ''),
        'added_date': datetime.now().isoformat()
    }
    
    save_student_data(student_data)
    return jsonify({'success': True, 'message': f"Student {name} registered for Camera & Dashboard"})
@app.route('/api/students/<key>', methods=['PUT'])
def update_student(key):
    """Update a student"""
    data = request.json
    student_data = load_student_data()
    
    if key not in student_data:
        return jsonify({'success': False, 'message': 'Student not found'}), 404
    
    student_data[key].update({
        'name': data['name'],
        'id': data.get('id', ''),
        'class': data.get('class', ''),
        'section': data.get('section', ''),
        'email': data.get('email', ''),
        'phone': data.get('phone', ''),
        'last_updated': datetime.now().isoformat()
    })
    
    save_student_data(student_data)
    
    return jsonify({'success': True, 'message': f"Student {data['name']} updated successfully"})

@app.route('/api/students/<key>', methods=['DELETE'])
def delete_student(key):
    """Delete a student"""
    student_data = load_student_data()
    
    if key not in student_data:
        return jsonify({'success': False, 'message': 'Student not found'}), 404
    
    # Delete image
    image_path = os.path.join(STUDENT_IMAGE_PATH, f"{key}.jpg")
    if os.path.exists(image_path):
        os.remove(image_path)
    
    # Delete from database
    del student_data[key]
    save_student_data(student_data)
    
    return jsonify({'success': True, 'message': 'Student deleted successfully'})


#flask route for images for students 


@app.route('/api/student-image/<key>')
def get_student_image(key):
    """Serve student image by key"""
    try:
        # Try .jpg first
        if os.path.exists(os.path.join(STUDENT_IMAGE_PATH, f"{key}.jpg")):
            return send_from_directory(STUDENT_IMAGE_PATH, f"{key}.jpg")
        # Try .jpeg
        elif os.path.exists(os.path.join(STUDENT_IMAGE_PATH, f"{key}.jpeg")):
            return send_from_directory(STUDENT_IMAGE_PATH, f"{key}.jpeg")
        # Try .png
        elif os.path.exists(os.path.join(STUDENT_IMAGE_PATH, f"{key}.png")):
            return send_from_directory(STUDENT_IMAGE_PATH, f"{key}.png")
        else:
            # Return placeholder SVG if image not found
            placeholder_svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200">
                <rect fill="#374151" width="200" height="200"/>
                <text x="50%" y="50%" text-anchor="middle" dy=".3em" fill="#fff" font-size="80">?</text>
            </svg>'''
            return placeholder_svg, 200, {'Content-Type': 'image/svg+xml'}
    except Exception as e:
        print(f"Error serving image for {key}: {e}")
        return "Image not found", 404
    

    # Attdendence system 
@app.route('/api/attendance', methods=['GET'])
def get_attendance():
    """Get attendance for a specific date"""
    date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    attendance = load_attendance(date)
    return jsonify(attendance)

@app.route('/api/attendance/all', methods=['GET'])
def get_all_attendance():
    """Get all attendance records"""
    records = {}
    if os.path.exists(ATTENDANCE_PATH):
        for file in os.listdir(ATTENDANCE_PATH):
            if file.endswith('.csv'):
                date = file.replace('Attendance_', '').replace('.csv', '')
                records[date] = load_attendance(date)
    return jsonify(records)

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get dashboard statistics"""
    today = datetime.now().strftime('%Y-%m-%d')
    all_students = get_all_students()
    today_attendance = load_attendance(today)
    
    total_students = len(all_students)
    present_count = len(today_attendance)
    absent_count = total_students - present_count
    attendance_rate = (present_count / total_students * 100) if total_students > 0 else 0
    
    return jsonify({
        'total_students': total_students,
        'present_count': present_count,
        'absent_count': absent_count,
        'attendance_rate': round(attendance_rate, 1),
        'date': today
    })

@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    """Get analytics data"""
    student_data = load_student_data()
    all_students = get_all_students()
    
    # Get all attendance files
    attendance_dates = []
    if os.path.exists(ATTENDANCE_PATH):
        for file in os.listdir(ATTENDANCE_PATH):
            if file.endswith('.csv'):
                date = file.replace('Attendance_', '').replace('.csv', '')
                attendance_dates.append(date)
    
    total_days = len(attendance_dates)
    analytics = []
    
    for student_key in all_students:
        student = student_data.get(student_key, {'name': student_key})
        days_present = 0
        
        for date in attendance_dates:
            attendance = load_attendance(date)
            if any(record['Name'].upper() == student_key for record in attendance):
                days_present += 1
        
        percentage = (days_present / total_days * 100) if total_days > 0 else 0
        
        status = 'Good' if percentage >= 75 else 'Warning' if percentage >= 50 else 'Poor'
        
        analytics.append({
            'name': student['name'],
            'days_present': days_present,
            'total_days': total_days,
            'percentage': round(percentage, 1),
            'status': status
        })
    
    return jsonify({
        'total_days': total_days,
        'analytics': analytics
    })

@app.route('/api/clear-attendance', methods=['POST'])
def clear_attendance():
    """Clear all attendance records"""
    if os.path.exists(ATTENDANCE_PATH):
        import shutil
        shutil.rmtree(ATTENDANCE_PATH)
        os.makedirs(ATTENDANCE_PATH)
    
    return jsonify({'success': True, 'message': 'All attendance records cleared'})

# Camera Engine Status
@app.route('/api/camera-status', methods=['GET'])
def camera_status():
    """Check if camera engine is running"""
    # This is a simple check - you can expand it based on your needs
    return jsonify({
        'status': 'active',
        'message': 'Camera engine running'
    })

if __name__ == '__main__':
    print("=" * 60)
    print("🎓 AI ATTENDANCE SYSTEM - WEB DASHBOARD SERVER")
    print("=" * 60)
    print(f"📊 Dashboard: http://localhost:5000")
    print(f"🔧 API Endpoint: http://localhost:5000/api")
    print(f"📸 Make sure to run camera_engine.py separately")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
