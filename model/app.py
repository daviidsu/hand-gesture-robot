import cv2
import mediapipe as mp
import numpy as np
from flask import Flask, render_template, Response, jsonify
import json
import base64
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import threading
import time
import logging

app = Flask(__name__)

#POSES 
# Closed_Fist
# Open_Palm
# ILoveYou
# Thumb_Up
# Thumb_Down
# Pointing_Up

# Disable Flask's default request logging
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

class GestureRecognizer:
    def __init__(self, model_path='gesture_model.task'):
        # Initialize MediaPipe gesture recognizer
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.GestureRecognizerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.LIVE_STREAM,
            result_callback=self._result_callback,
            num_hands=2
        )
        self.recognizer = vision.GestureRecognizer.create_from_options(options)
        
        # Initialize camera
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        # Results storage
        self.latest_result = None
        self.latest_frame = None
        self.frame_timestamp = 0
        
        # State tracking for gesture changes
        self.previous_state = ("no hand detected", "no hand detected")
        self.current_state = ("no hand detected", "no hand detected")
        
        # Drawing utilities
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
    def _result_callback(self, result, output_image, timestamp_ms):
        """Callback function for gesture recognition results"""
        self.latest_result = result
        self._update_gesture_state(result)
        
    def _update_gesture_state(self, result):
        """Update gesture state and output changes to console"""
        # Initialize state as no hands detected
        hand1_gesture = "no hand detected"
        hand2_gesture = "no hand detected"
        
        if result and result.gestures:
            # Process up to 2 hands
            for i, hand_gestures in enumerate(result.gestures):
                if hand_gestures and len(hand_gestures) > 0:
                    # Get the highest confidence gesture for this hand
                    best_gesture = max(hand_gestures, key=lambda g: g.score)
                    gesture_name = best_gesture.category_name
                    
                    if i == 0:
                        hand1_gesture = gesture_name
                    elif i == 1:
                        hand2_gesture = gesture_name
        
        # Update current state
        self.current_state = (hand1_gesture, hand2_gesture)
        
        # Check for state change and output to console
        if self.current_state != self.previous_state:
            print(f"Gesture state changed: {self.current_state}")
            self.previous_state = self.current_state
        
    def draw_landmarks_on_frame(self, frame, result):
        """Draw hand landmarks and gestures on frame"""
        if result and result.hand_landmarks:
            for i, hand_landmarks in enumerate(result.hand_landmarks):
                # Convert the landmark list to the proper MediaPipe format
                # Create a landmark list object that mp_drawing expects
                try:
                    # Draw hand landmarks using the direct landmark list
                    self.mp_drawing.draw_landmarks(
                        frame,
                        hand_landmarks,
                        self.mp_hands.HAND_CONNECTIONS,
                        self.mp_drawing_styles.get_default_hand_landmarks_style(),
                        self.mp_drawing_styles.get_default_hand_connections_style()
                    )
                except AttributeError:
                    # If the above fails, draw landmarks manually
                    # Get frame dimensions
                    h, w, _ = frame.shape
                    
                    # Draw landmarks as circles
                    for landmark in hand_landmarks:
                        x = int(landmark.x * w)
                        y = int(landmark.y * h)
                        cv2.circle(frame, (x, y), 3, (0, 255, 0), -1)
                    
                    # Draw basic connections manually
                    connections = [
                        (0, 1), (1, 2), (2, 3), (3, 4),  # thumb
                        (0, 5), (5, 6), (6, 7), (7, 8),  # index
                        (0, 9), (9, 10), (10, 11), (11, 12),  # middle
                        (0, 13), (13, 14), (14, 15), (15, 16),  # ring
                        (0, 17), (17, 18), (18, 19), (19, 20),  # pinky
                        (5, 9), (9, 13), (13, 17)  # palm connections
                    ]
                    
                    for connection in connections:
                        if connection[0] < len(hand_landmarks) and connection[1] < len(hand_landmarks):
                            pt1 = (int(hand_landmarks[connection[0]].x * w), int(hand_landmarks[connection[0]].y * h))
                            pt2 = (int(hand_landmarks[connection[1]].x * w), int(hand_landmarks[connection[1]].y * h))
                            cv2.line(frame, pt1, pt2, (255, 0, 0), 2)
                
                # Draw gesture classification if available
                if result.gestures and i < len(result.gestures):
                    gesture = result.gestures[i]
                    if gesture:
                        gesture_name = gesture[0].category_name
                        confidence = gesture[0].score
                        
                        # Get hand position for text placement (use first landmark as reference)
                        h, w, _ = frame.shape
                        if len(hand_landmarks) > 0:
                            cx = int(hand_landmarks[0].x * w)
                            cy = int(hand_landmarks[0].y * h)
                            
                            # Draw gesture text
                            text = f"{gesture_name}: {confidence:.2f}"
                            cv2.putText(frame, text, (cx - 50, cy - 30), 
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        return frame
    
    def get_frame(self):
        """Get current frame with annotations"""
        ret, frame = self.cap.read()
        if not ret:
            return None
            
        # Frame is now in normal orientation (not mirrored)
        # frame = cv2.flip(frame, 1)  # Removed horizontal flip
        
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        # Process frame for gesture recognition
        timestamp = int(time.time() * 1000)
        self.recognizer.recognize_async(mp_image, timestamp)
        
        # Draw landmarks and gestures
        annotated_frame = self.draw_landmarks_on_frame(frame.copy(), self.latest_result)
        
        self.latest_frame = annotated_frame
        return annotated_frame
    
    def get_gesture_data(self):
        """Get current gesture recognition data as JSON"""
        if not self.latest_result:
            return {"gestures": [], "landmarks": []}
        
        gestures_data = []
        landmarks_data = []
        
        # Process gestures
        if self.latest_result.gestures:
            for hand_gestures in self.latest_result.gestures:
                hand_gesture_data = []
                for gesture in hand_gestures:
                    hand_gesture_data.append({
                        "category": gesture.category_name,
                        "confidence": float(gesture.score)
                    })
                gestures_data.append(hand_gesture_data)
        
        # Process landmarks
        if self.latest_result.hand_landmarks:
            for hand_landmarks in self.latest_result.hand_landmarks:
                hand_landmarks_data = []
                for landmark in hand_landmarks:
                    hand_landmarks_data.append({
                        "x": float(landmark.x),
                        "y": float(landmark.y),
                        "z": float(landmark.z)
                    })
                landmarks_data.append(hand_landmarks_data)
        
        return {
            "gestures": gestures_data,
            "landmarks": landmarks_data
        }
    
    def release(self):
        """Release camera resources"""
        self.cap.release()

# Initialize gesture recognizer
gesture_recognizer = GestureRecognizer()

def generate_frames():
    """Generate video frames for streaming"""
    while True:
        frame = gesture_recognizer.get_frame()
        if frame is not None:
            # Encode frame as JPEG
            ret, buffer = cv2.imencode('.jpg', frame)
            if ret:
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    return Response(generate_frames(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/gesture_data')
def gesture_data():
    """API endpoint for gesture data"""
    return jsonify(gesture_recognizer.get_gesture_data())

@app.route('/shutdown')
def shutdown():
    """Shutdown the application"""
    gesture_recognizer.release()
    return "Application shutdown"

if __name__ == '__main__':
    try:
        app.run(debug=True, host='0.0.0.0', port=5002, threaded=True)
    finally:
        gesture_recognizer.release() 