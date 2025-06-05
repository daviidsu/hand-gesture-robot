# MediaPipe Gesture Recognition Flask App

A real-time gesture recognition web application using Google's MediaPipe and Flask. This app captures video from your laptop camera, detects hand gestures, and displays both gesture classifications and hand landmarks in a modern web interface.

## Features

- **Real-time gesture recognition** using MediaPipe's pre-trained models
- **Hand landmark detection** with 21 key points per hand
- **Multi-hand support** - detect up to 2 hands simultaneously
- **Live video streaming** with annotated overlays
- **Modern web interface** with real-time data updates
- **Responsive design** that works on desktop and mobile devices

## Prerequisites

- Python 3.7 or higher
- A laptop/computer with a webcam
- MediaPipe gesture model file (`gesture_model.task`)

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd /path/to/your/project
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Ensure your gesture model file is present:**
   - Make sure `gesture_model.task` is in the project root directory
   - This file should be the MediaPipe gesture recognition model you downloaded

## Usage

1. **Start the Flask application:**
   ```bash
   python app.py
   ```

2. **Open your web browser and navigate to:**
   ```
   http://localhost:5000
   ```

3. **Allow camera access** when prompted by your browser

4. **Show your hands to the camera** to see:
   - Live video feed with hand landmarks overlaid
   - Gesture classifications with confidence scores
   - Key landmark coordinates (wrist, thumb, index, middle, ring, pinky tips)

## Supported Gestures

The app can recognize various hand gestures depending on your MediaPipe model, including:
- Thumbs up
- Thumbs down
- Open palm
- Closed fist
- Peace sign
- Pointing gesture
- And more (depending on your specific model)

## Features Explained

### Video Feed
- **Live camera stream** with real-time processing
- **Hand landmarks** drawn as connected points
- **Gesture labels** displayed near detected hands
- **Mirror effect** for natural interaction

### Gesture Recognition
- **Real-time classification** with confidence scores
- **Multi-hand support** - track both hands independently
- **Confidence visualization** with progress bars
- **Smooth updates** at 10 FPS

### Hand Landmarks
- **21 landmark points** per hand
- **3D coordinates** (x, y, z) for each point
- **Key landmarks displayed** for easy viewing
- **Real-time coordinate updates**

## Technical Details

### Architecture
- **Flask backend** handles video processing and API endpoints
- **MediaPipe** for gesture recognition and hand tracking
- **OpenCV** for camera capture and image processing
- **WebRTC-style streaming** for low-latency video
- **REST API** for gesture data delivery

### Performance
- **~30 FPS** camera capture
- **~10 FPS** gesture recognition updates
- **Low latency** streaming for responsive interaction
- **Efficient processing** with asynchronous callbacks

## API Endpoints

- `GET /` - Main web interface
- `GET /video_feed` - Video stream endpoint
- `GET /gesture_data` - JSON API for current gesture/landmark data
- `GET /shutdown` - Gracefully shutdown the application

## Troubleshooting

### Camera Issues
- Ensure your camera is not being used by other applications
- Check camera permissions in your browser/system settings
- Try refreshing the page if video doesn't load

### Model Issues
- Verify `gesture_model.task` file is present and valid
- Check MediaPipe version compatibility
- Ensure the model file isn't corrupted

### Performance Issues
- Close other camera applications
- Reduce video resolution if needed
- Check system resources (CPU/memory usage)

### Browser Compatibility
- Chrome/Chromium: Full support
- Firefox: Full support
- Safari: May have limitations with camera access
- Edge: Full support

## Development

To modify or extend the application:

1. **Backend changes:** Edit `app.py`
2. **Frontend changes:** Edit `templates/index.html`
3. **Styling changes:** Modify the CSS in the HTML template
4. **Add new features:** Extend the `GestureRecognizer` class

## Dependencies

- **Flask** - Web framework
- **OpenCV** - Computer vision and camera handling
- **MediaPipe** - Google's ML solutions for gesture recognition
- **NumPy** - Numerical computing support

## License

This project uses MediaPipe which is licensed under Apache 2.0. Please ensure compliance with Google's MediaPipe licensing terms when using their models.

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Verify all dependencies are installed correctly
3. Ensure your camera is working properly
4. Check browser console for JavaScript errors 