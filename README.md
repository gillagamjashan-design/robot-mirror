# Robot Mirror 🤖

A real-time body movement tracking application that creates a digital robot twin that mirrors your movements using computer vision and pose detection.

## Features

- **Real-time Pose Tracking**: Uses MediaPipe to detect 33 body landmarks with high accuracy
- **Live Robot Mirroring**: A colorful stick-figure robot that copies your every move
- **Dual Display**: See both your webcam feed with pose overlay and the robot visualization
- **Smooth Performance**: Optimized for 30 FPS with minimal latency
- **Color-Coded Body Parts**:
  - 🔵 Blue torso
  - 🟢 Green arms
  - 🔴 Red legs
  - 🟠 Orange head/joints

## Requirements

- Python 3.8 or higher (tested with Python 3.13)
- **Webcam (built-in or external)** - Required for pose detection
- Linux, macOS, or Windows

**Note**: This application requires a working webcam. If you see a "Could not open webcam" error, ensure your camera is connected, not in use by other applications, and has proper permissions.

## Quick Start

### 1. Install Dependencies

Using the Makefile (recommended):

```bash
make install
```

This will:
- Create a Python virtual environment
- Install all required dependencies
- Set up the project for running

Or install manually:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run the Application

Using the Makefile:

```bash
make run
```

Or run directly:

```bash
source venv/bin/activate  # Activate virtual environment
python robot_mirror.py
```

### 3. Use the Application

1. Stand in front of your webcam (about 3-6 feet away works best)
2. The robot will appear in a separate window
3. Move your arms, legs, or body - the robot will mirror you!
4. Press **ESC** or **Q** to quit

## Makefile Commands

Run `make help` to see all available commands:

```bash
make help
```

### Common Commands

| Command | Description |
|---------|-------------|
| `make help` | Display all available commands |
| `make install` | Install dependencies and set up virtual environment |
| `make run` | Run the robot mirror application |
| `make clean` | Remove Python cache files |
| `make clean-all` | Remove cache files and virtual environment |
| `make info` | Show project information |
| `make deps` | List installed dependencies |
| `make check` | Run syntax checks on code |

## How It Works

### 1. Pose Detection (`PoseTracker` class)

```python
# The application uses cvzone (MediaPipe wrapper) to detect 33 body landmarks:
# - Face: nose, eyes, ears
# - Upper body: shoulders, elbows, wrists
# - Torso: hips
# - Lower body: knees, ankles, feet
```

The tracker:
- Captures frames from your webcam at 640x480 resolution
- Uses cvzone's simplified PoseDetector API for reliable pose detection
- Processes each frame to detect your body pose
- Tracks 33 3D landmarks in real-time with smoothing
- Flips the image horizontally for a natural mirror experience

### 2. Robot Rendering (`RobotRenderer` class)

```python
# The robot is drawn using Pygame with:
# - Lines connecting joints (limbs)
# - Circles at each joint
# - Color-coded body parts for easy visualization
```

The renderer:
- Converts normalized MediaPipe coordinates (0-1) to screen pixels
- Draws connections between joints as colored lines
- Renders joint circles for emphasis
- Updates at 30 FPS for smooth animation

### 3. Main Loop

```python
# Continuous cycle:
# 1. Capture webcam frame
# 2. Detect pose landmarks
# 3. Draw robot mirroring the pose
# 4. Display both windows
# 5. Check for user input (quit)
```

## Dependencies

| Package | Purpose |
|---------|---------|
| `opencv-python` | Webcam capture and video processing |
| `cvzone` | Simplified pose detection (wrapper for MediaPipe) |
| `pygame` | Graphics rendering and window management |
| `numpy` | Numerical operations (required by cvzone) |

## Troubleshooting

### Camera Issues

**Problem**: "Could not open webcam" error

**Solutions**:
- Check if your camera is connected and working
- Close other applications using the camera (Zoom, Skype, etc.)
- On Linux, ensure your user has camera permissions:
  ```bash
  sudo usermod -a -G video $USER
  ```
- Try a different camera index by editing `robot_mirror.py`:
  ```python
  self.cap = cv2.VideoCapture(1)  # Try 1, 2, 3, etc.
  ```

### Performance Issues

**Problem**: Laggy or slow performance

**Solutions**:
- Reduce model complexity in `robot_mirror.py`:
  ```python
  model_complexity=0  # Use lightweight model
  ```
- Close other resource-intensive applications
- Ensure good lighting for better pose detection

### Display Issues

**Problem**: Windows not appearing or displaying incorrectly

**Solutions**:
- On Linux, ensure X11 is running:
  ```bash
  echo $DISPLAY  # Should show :0 or similar
  ```
- Try running with different display settings
- Check if Pygame and OpenCV are properly installed

## Customization

### Change Robot Colors

Edit the color constants in `robot_mirror.py`:

```python
GREEN = (0, 255, 0)      # Arms (R, G, B)
BLUE = (100, 150, 255)   # Torso
RED = (255, 100, 100)    # Legs
ORANGE = (255, 165, 0)   # Head/joints
```

### Adjust Window Sizes

Modify the dimension constants:

```python
WEBCAM_WIDTH = 640    # Webcam window width
WEBCAM_HEIGHT = 480   # Webcam window height
ROBOT_WIDTH = 640     # Robot window width
ROBOT_HEIGHT = 480    # Robot window height
```

### Change Frame Rate

Adjust the FPS in the renderer:

```python
self.clock.tick(30)  # Change 30 to desired FPS (e.g., 60)
```

### Modify Detection Sensitivity

Adjust confidence thresholds:

```python
min_detection_confidence=0.5,  # Lower for easier detection (0.3-0.7)
min_tracking_confidence=0.5,   # Lower for smoother tracking (0.3-0.7)
```

## Project Structure

```
robot_movement-copy/
├── robot_mirror.py      # Main application code
├── requirements.txt     # Python dependencies
├── Makefile            # Build and run commands
└── README.md           # This file
```

## Technical Details

### Pose Landmarks

MediaPipe detects 33 landmarks including:
- **Head**: nose, eyes (inner, outer), ears
- **Arms**: shoulders, elbows, wrists, hands (pinky, index, thumb)
- **Torso**: shoulders, hips
- **Legs**: hips, knees, ankles, feet (heel, index)

### Coordinate System

- **MediaPipe**: Normalized coordinates (0-1) relative to image dimensions
- **Pygame**: Pixel coordinates (0-640 x 0-480 by default)
- **Conversion**: Applied with horizontal flip for mirror effect

### Performance Optimization

- Model complexity set to 1 (balanced between speed and accuracy)
- Frame rate locked at 30 FPS for consistent performance
- Visibility threshold (0.5) filters out uncertain landmarks
- Efficient rendering using Pygame's hardware acceleration

## Contributing

Feel free to fork this project and add your own features! Some ideas:
- Add gesture recognition (wave, jump detection)
- Record and replay movements
- Multiple robot styles (blocky, smooth, skeletal)
- Background effects and themes
- Multi-person tracking

## License

This project is provided as-is for educational purposes.

## Acknowledgments

- Built with [MediaPipe](https://google.github.io/mediapipe/) by Google
- Uses [OpenCV](https://opencv.org/) for computer vision
- Rendered with [Pygame](https://www.pygame.org/)

## Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review the comments in `robot_mirror.py`
3. Ensure all dependencies are correctly installed

---

**Enjoy your digital twin! 🤖✨**
