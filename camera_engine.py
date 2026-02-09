import cv2
import face_recognition
import os
import pandas as pd
from datetime import datetime
import pyttsx3
import threading
import time

# -------------------- CONFIGURATION --------------------
# Performance settings
FRAME_SKIP = 3  # Process every 3rd frame for better performance
RECOGNITION_THRESHOLD = 0.6  # Lower = stricter matching (0.4-0.6 recommended)
RESIZE_SCALE = 0.25  # Resize for faster processing

# Visual settings
BOX_COLOR_RECOGNIZED = (0, 255, 0)  # Green for recognized faces
BOX_COLOR_UNKNOWN = (0, 0, 255)  # Red for unknown faces
TEXT_COLOR = (255, 255, 255)  # White text
BOX_THICKNESS = 2
FONT = cv2.FONT_HERSHEY_DUPLEX
FONT_SCALE = 0.6
FONT_THICKNESS = 1

# -------------------- VOICE ENGINE (NON-BLOCKING) --------------------
engine = pyttsx3.init()
voice_queue = []
voice_lock = threading.Lock()

def speak_async(text):
    """Add text to voice queue for non-blocking speech"""
    with voice_lock:
        voice_queue.append(text)

def voice_worker():
    """Background thread for voice announcements"""
    while True:
        if voice_queue:
            with voice_lock:
                text = voice_queue.pop(0)
            try:
                engine.say(text)
                engine.runAndWait()
            except:
                pass
        time.sleep(0.1)

# Start voice thread
voice_thread = threading.Thread(target=voice_worker, daemon=True)
voice_thread.start()

# -------------------- LOAD STUDENT IMAGES --------------------
IMAGE_PATH = "images_students"
images = []
classNames = []

print("=" * 60)
print("🎓 LOADING STUDENT DATABASE...")
print("=" * 60)

if not os.path.exists(IMAGE_PATH):
    print(f"❌ Error: {IMAGE_PATH} folder not found!")
    exit(1)

for file in os.listdir(IMAGE_PATH):
    if file.endswith(('.jpg', '.jpeg', '.png')):
        img_path = f"{IMAGE_PATH}/{file}"
        img = cv2.imread(img_path)
        if img is not None:
            images.append(img)
            name = os.path.splitext(file)[0].upper()
            classNames.append(name)
            print(f"✅ Loaded: {name}")
        else:
            print(f"⚠️  Failed to load: {file}")

print(f"\n📊 Total Students Loaded: {len(classNames)}")

if len(classNames) == 0:
    print("❌ No student images found! Please add images to images_students/ folder.")
    exit(1)

# -------------------- FACE ENCODING --------------------
def find_encodings(images):
    """Generate face encodings for all student images"""
    encode_list = []
    print("\n🔍 Generating Face Encodings...")
    
    for i, img in enumerate(images):
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        encodes = face_recognition.face_encodings(img_rgb)
        
        if encodes:
            encode_list.append(encodes[0])
            print (encodes)
            print(f"✅ Encoded: {classNames[i]}")
        else:
            print(f"⚠️  No face found in image: {classNames[i]}")
            encode_list.append(None)
    
    return encode_list

known_encodings = find_encodings(images)

# Remove students with no valid encodings
valid_data = [(name, enc) for name, enc in zip(classNames, known_encodings) if enc is not None]
if valid_data:
    classNames, known_encodings = zip(*valid_data)
    classNames = list(classNames)
    known_encodings = list(known_encodings)
else:
    print("❌ No valid face encodings found!")
    exit(1)

print(f"\n✅ Ready! {len(classNames)} students can be recognized.")
speak_async("Smart Attendance System Started")

# -------------------- ATTENDANCE TRACKING --------------------
# Keep track of who was marked today to avoid spam
marked_today = set()
last_announcement = {}  # Track last announcement time per student

def mark_attendance(name):
    """Mark attendance for a student"""
    today = datetime.now().strftime("%Y-%m-%d")
    time_now = datetime.now().strftime("%H:%M:%S")

    if not os.path.exists("attendance_records"):
        os.mkdir("attendance_records")

    file_path = f"attendance_records/Attendance_{today}.csv"

    # Create file if it doesn't exist
    if not os.path.isfile(file_path):
        df = pd.DataFrame(columns=["Name", "Time", "Status"])
        df.to_csv(file_path, index=False)

    df = pd.read_csv(file_path)

    # Prevent duplicate attendance
    if name not in df["Name"].values:
        # Determine status based on time (9 AM cutoff)
        status = "Late" if datetime.now().hour >= 9 else "Present"
        
        # Add to dataframe
        df.loc[len(df)] = [name, time_now, status]
        df.to_csv(file_path, index=False)
        
        # Mark as processed
        marked_today.add(name)
        
        # Announce
        print(f"✅ Attendance marked: {name} - {status} at {time_now}")
        speak_async(f"Attendance marked for {name}")
        
        return True
    
    return False

def should_announce(name):
    """Check if enough time has passed to announce again (avoid spam)"""
    current_time = time.time()
    
    if name not in last_announcement:
        last_announcement[name] = current_time
        return True
    
    # Only announce once every 5 seconds per student
    if current_time - last_announcement[name] > 5:
        last_announcement[name] = current_time
        return True
    
    return False

# -------------------- DRAWING FUNCTIONS --------------------
def draw_face_box(img, top, right, bottom, left, name, confidence, is_recognized):
    """Draw a box around the face with name and confidence"""
    
    # Scale coordinates back to original image size
    top *= 4
    right *= 4
    bottom *= 4
    left *= 4
    
    # Choose color based on recognition
    color = BOX_COLOR_RECOGNIZED if is_recognized else BOX_COLOR_UNKNOWN
    
    # Draw rectangle around face
    cv2.rectangle(img, (left, top), (right, bottom), color, BOX_THICKNESS)
    
    # Draw solid background for text
    cv2.rectangle(img, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
    
    # Prepare display text
    if is_recognized:
        confidence_percent = int((1 - confidence) * 100)
        display_text = f"{name} ({confidence_percent}%)"
    else:
        display_text = "UNKNOWN"
    
    # Draw text
    cv2.putText(img, display_text, (left + 6, bottom - 10), 
                FONT, FONT_SCALE, TEXT_COLOR, FONT_THICKNESS)
    
    return img

def draw_info_panel(img, fps, students_present, total_students):
    """Draw information panel on the image"""
    height, width = img.shape[:2]
    
    # Semi-transparent panel
    overlay = img.copy()
    cv2.rectangle(overlay, (10, 10), (400, 120), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.7, img, 0.3, 0, img)
    
    # Draw info text
    cv2.putText(img, "AI ATTENDANCE SYSTEM", (20, 35), 
                FONT, 0.7, (0, 255, 0), 2)
    cv2.putText(img, f"FPS: {fps:.1f}", (20, 60), 
                FONT, 0.5, (255, 255, 255), 1)
    cv2.putText(img, f"Present Today: {students_present}/{total_students}", (20, 85), 
                FONT, 0.5, (255, 255, 255), 1)
    cv2.putText(img, "Press 'Q' to quit | 'R' to refresh", (20, 105), 
                FONT, 0.4, (200, 200, 200), 1)
    
    return img

# -------------------- MAIN CAMERA LOOP --------------------
print("\n" + "=" * 60)
print("📸 STARTING CAMERA...")
print("=" * 60)
print("Controls:")
print("  Q - Quit")
print("  R - Refresh attendance count")
print("=" * 60 + "\n")

cap = cv2.VideoCapture(0)

# Set camera properties for better performance
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 30)

if not cap.isOpened():
    print("❌ Error: Cannot access camera!")
    exit(1)

# FPS calculation variables
fps = 0
frame_count = 0
start_time = time.time()
process_this_frame = 0

# Recognition caching (to avoid re-processing same person)
face_cache = {}
cache_timeout = 2.0  # Cache recognition for 2 seconds

while True:
    success, img = cap.read()
    if not success:
        print("⚠️  Failed to grab frame")
        break
    
    frame_count += 1
    process_this_frame = (process_this_frame + 1) % FRAME_SKIP
    
    # Only process every Nth frame for efficiency
    if process_this_frame == 0:
        # Resize for faster processing
        img_small = cv2.resize(img, (0, 0), None, RESIZE_SCALE, RESIZE_SCALE)
        img_small = cv2.cvtColor(img_small, cv2.COLOR_BGR2RGB)
        
        # Find faces
        faces = face_recognition.face_locations(img_small, model='hog')  # 'hog' is faster, 'cnn' is more accurate
        encodes = face_recognition.face_encodings(img_small, faces)
        
        # Clear old cache entries
        current_time = time.time()
        face_cache = {k: v for k, v in face_cache.items() 
                     if current_time - v['time'] < cache_timeout}
        
        # Process each detected face
        for (top, right, bottom, left), encode_face in zip(faces, encodes):
            
            # Compare with known faces
            matches = face_recognition.compare_faces(known_encodings, encode_face, 
                                                    tolerance=RECOGNITION_THRESHOLD)
            distances = face_recognition.face_distance(known_encodings, encode_face)
            
            name = "UNKNOWN"
            confidence = 1.0
            is_recognized = False
            
            if len(distances) > 0 and any(matches):
                match_index = distances.argmin()
                
                if matches[match_index]:
                    name = classNames[match_index]
                    confidence = distances[match_index]
                    is_recognized = True
                    
                    # Mark attendance (only once per person per day)
                    if name not in marked_today:
                        mark_attendance(name)
                    elif should_announce(name):
                        # Show visual feedback even if already marked
                        print(f"👋 {name} detected (already marked)")
            
            # Draw the box with name
            draw_face_box(img, top, right, bottom, left, name, confidence, is_recognized)
    
    # Calculate FPS
    if frame_count % 30 == 0:
        end_time = time.time()
        fps = 30 / (end_time - start_time)
        start_time = time.time()
    
    # Draw info panel
    img = draw_info_panel(img, fps, len(marked_today), len(classNames))
    
    # Display the image
    cv2.imshow("🎓 Smart Attendance Camera - AI Recognition", img)
    
    # Handle keyboard input
    key = cv2.waitKey(1) & 0xFF
    
    if key == ord('q') or key == ord('Q'):
        print("\n🛑 Shutting down...")
        break
    elif key == ord('r') or key == ord('R'):
        print(f"\n📊 Attendance Status: {len(marked_today)}/{len(classNames)} present")
        for name in sorted(marked_today):
            print(f"  ✅ {name}")

# -------------------- CLEANUP --------------------
cap.release()
cv2.destroyAllWindows()

print("\n" + "=" * 60)
print("✅ SYSTEM SHUTDOWN COMPLETE")
print(f"📊 Final Count: {len(marked_today)}/{len(classNames)} students marked present")
print("=" * 60)