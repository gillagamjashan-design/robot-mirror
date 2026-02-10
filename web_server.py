#!/usr/bin/env python3
"""
Robot Mirror Web Server
Records video from server's webcam and generates robot replay animation.
"""

import socket
import time
import traceback
import math
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
from flask import Flask, render_template, jsonify, send_file, request
from flask_cors import CORS

# Try to import cvzone, use fallback if not available
try:
    from cvzone.PoseModule import PoseDetector
    CVZONE_AVAILABLE = True
except (ImportError, AttributeError):
    CVZONE_AVAILABLE = False
    print("Warning: cvzone/mediapipe not available, using demo pose generator")

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = Path("uploads")
OUTPUT_FOLDER = Path("outputs")
UPLOAD_FOLDER.mkdir(exist_ok=True)
OUTPUT_FOLDER.mkdir(exist_ok=True)

app.config['UPLOAD_FOLDER'] = str(UPLOAD_FOLDER)
app.config['OUTPUT_FOLDER'] = str(OUTPUT_FOLDER)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size

# Video settings
RECORDING_DURATION = 10  # seconds
FPS = 30
FRAME_WIDTH = 640
FRAME_HEIGHT = 480


class VideoRecorder:
    """Handles video recording from webcam."""

    def __init__(self, duration: int = RECORDING_DURATION):
        """Initialize video recorder.

        Args:
            duration: Recording duration in seconds
        """
        self.duration = duration
        self.fps = FPS

    def record_video(self, output_path: str) -> bool:
        """
        Record video from webcam.

        Args:
            output_path: Path to save the recorded video

        Returns:
            True if successful, False otherwise
        """
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return False

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
        cap.set(cv2.CAP_PROP_FPS, self.fps)

        # Define codec and create VideoWriter
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, self.fps,
                             (FRAME_WIDTH, FRAME_HEIGHT))

        start_time = time.time()
        frames_recorded = 0

        while (time.time() - start_time) < self.duration:
            ret, frame = cap.read()
            if not ret:
                break

            # Flip frame for mirror effect
            frame = cv2.flip(frame, 1)
            out.write(frame)
            frames_recorded += 1

        cap.release()
        out.release()

        return frames_recorded > 0


class DemoPoseGenerator:
    """Generates demo poses for testing when MediaPipe is unavailable."""

    @staticmethod
    def generate_demo_poses(num_frames: int) -> list:
        """Generate synthetic poses for demo."""
        poses = []
        center_x, center_y = 320, 240  # Center of 640x480 frame

        for frame_idx in range(num_frames):
            # Create a simple animated pose
            time_factor = frame_idx / num_frames
            angle = time_factor * math.pi * 2  # Full rotation

            # Generate 33 landmarks (MediaPipe format)
            # Each landmark: [id, x, y, z]
            pose = []

            # Head (landmarks 0-10)
            head_y = center_y - 100
            for i in range(11):
                pose.append([i, center_x, head_y, 0])

            # Shoulders (11, 12)
            shoulder_width = 80
            pose.append([11, center_x - shoulder_width, center_y, 0])  # Left
            pose.append([12, center_x + shoulder_width, center_y, 0])  # Right

            # Elbows (13, 14) - animated
            elbow_offset = 50 * math.sin(angle)
            pose.append([13, center_x - shoulder_width - 40, center_y + 60 + elbow_offset, 0])
            pose.append([14, center_x + shoulder_width + 40, center_y + 60 - elbow_offset, 0])

            # Wrists (15, 16) - animated
            wrist_offset = 80 * math.sin(angle)
            pose.append([15, center_x - shoulder_width - 40, center_y + 120 + wrist_offset, 0])
            pose.append([16, center_x + shoulder_width + 40, center_y + 120 - wrist_offset, 0])

            # Fill remaining landmarks (17-22) - hands
            for i in range(17, 23):
                pose.append([i, center_x, center_y, 0])

            # Hips (23, 24)
            hip_width = 60
            hip_y = center_y + 100
            pose.append([23, center_x - hip_width, hip_y, 0])  # Left
            pose.append([24, center_x + hip_width, hip_y, 0])  # Right

            # Knees (25, 26)
            pose.append([25, center_x - hip_width, hip_y + 80, 0])
            pose.append([26, center_x + hip_width, hip_y + 80, 0])

            # Ankles (27, 28)
            pose.append([27, center_x - hip_width, hip_y + 160, 0])
            pose.append([28, center_x + hip_width, hip_y + 160, 0])

            # Feet (29-32)
            for i in range(29, 33):
                pose.append([i, center_x, hip_y + 170, 0])

            poses.append(pose)

        return poses


class PoseExtractor:
    """Extracts pose landmarks from video."""

    def __init__(self):
        """Initialize pose detector."""
        self.use_demo = not CVZONE_AVAILABLE

        if not self.use_demo:
            self.detector = PoseDetector(
                staticMode=False,
                modelComplexity=1,
                smoothLandmarks=True,
                detectionCon=0.5,
                trackCon=0.5
            )

    def extract_poses(self, video_path: str) -> list:
        """
        Extract pose landmarks from each frame of the video.

        Args:
            video_path: Path to the video file

        Returns:
            List of pose landmarks for each frame
        """
        if self.use_demo:
            print("Using demo pose generator (MediaPipe not available)")
            # Get video frame count for realistic timing
            cap = cv2.VideoCapture(video_path)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            cap.release()
            return DemoPoseGenerator.generate_demo_poses(min(frame_count, 300))

        cap = cv2.VideoCapture(video_path)
        poses = []

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            # Detect pose
            frame = self.detector.findPose(frame, draw=False)
            lm_list, _ = self.detector.findPosition(frame, draw=False)

            poses.append(lm_list if lm_list else None)

        cap.release()
        return poses


class RobotAnimator:
    """Generates robot animation video from pose data."""

    # Pose landmark indices
    class Landmark:
        """Pose landmark indices."""
        NOSE = 0
        LEFT_EYE = 2
        RIGHT_EYE = 5
        LEFT_EAR = 7
        RIGHT_EAR = 8
        LEFT_SHOULDER = 11
        RIGHT_SHOULDER = 12
        LEFT_ELBOW = 13
        RIGHT_ELBOW = 14
        LEFT_WRIST = 15
        RIGHT_WRIST = 16
        LEFT_HIP = 23
        RIGHT_HIP = 24
        LEFT_KNEE = 25
        RIGHT_KNEE = 26
        LEFT_ANKLE = 27
        RIGHT_ANKLE = 28

    def __init__(self, width: int = 640, height: int = 480):
        """Initialize robot animator.

        Args:
            width: Video width
            height: Video height
        """
        self.width = width
        self.height = height

        # Colors (BGR for OpenCV)
        self.white = (255, 255, 255)
        self.black = (0, 0, 0)
        self.green = (0, 255, 0)
        self.blue = (255, 150, 100)
        self.red = (100, 100, 255)
        self.orange = (0, 165, 255)

        # Body connections
        self.connections = [
            # Head
            (self.Landmark.NOSE, self.Landmark.LEFT_EYE, self.orange, 4),
            (self.Landmark.NOSE, self.Landmark.RIGHT_EYE, self.orange, 4),
            (self.Landmark.LEFT_EYE, self.Landmark.LEFT_EAR, self.orange, 4),
            (self.Landmark.RIGHT_EYE, self.Landmark.RIGHT_EAR, self.orange, 4),
            # Torso
            (self.Landmark.LEFT_SHOULDER, self.Landmark.RIGHT_SHOULDER, self.blue, 8),
            (self.Landmark.LEFT_SHOULDER, self.Landmark.LEFT_HIP, self.blue, 6),
            (self.Landmark.RIGHT_SHOULDER, self.Landmark.RIGHT_HIP, self.blue, 6),
            (self.Landmark.LEFT_HIP, self.Landmark.RIGHT_HIP, self.blue, 8),
            # Arms
            (self.Landmark.LEFT_SHOULDER, self.Landmark.LEFT_ELBOW, self.green, 5),
            (self.Landmark.LEFT_ELBOW, self.Landmark.LEFT_WRIST, self.green, 5),
            (self.Landmark.RIGHT_SHOULDER, self.Landmark.RIGHT_ELBOW, self.green, 5),
            (self.Landmark.RIGHT_ELBOW, self.Landmark.RIGHT_WRIST, self.green, 5),
            # Legs
            (self.Landmark.LEFT_HIP, self.Landmark.LEFT_KNEE, self.red, 5),
            (self.Landmark.LEFT_KNEE, self.Landmark.LEFT_ANKLE, self.red, 5),
            (self.Landmark.RIGHT_HIP, self.Landmark.RIGHT_KNEE, self.red, 5),
            (self.Landmark.RIGHT_KNEE, self.Landmark.RIGHT_ANKLE, self.red, 5),
        ]

        # Joints to draw
        self.joints = [
            self.Landmark.NOSE, self.Landmark.LEFT_SHOULDER, self.Landmark.RIGHT_SHOULDER,
            self.Landmark.LEFT_ELBOW, self.Landmark.RIGHT_ELBOW,
            self.Landmark.LEFT_WRIST, self.Landmark.RIGHT_WRIST,
            self.Landmark.LEFT_HIP, self.Landmark.RIGHT_HIP,
            self.Landmark.LEFT_KNEE, self.Landmark.RIGHT_KNEE,
            self.Landmark.LEFT_ANKLE, self.Landmark.RIGHT_ANKLE,
        ]

    def get_position(self, landmark) -> tuple:
        """Convert landmark to screen coordinates."""
        if len(landmark) == 4:
            x_coord, y_coord = landmark[1], landmark[2]
        else:
            x_coord, y_coord = landmark[0], landmark[1]

        # Normalize and flip for mirror effect
        x_norm = x_coord / FRAME_WIDTH
        y_norm = y_coord / FRAME_HEIGHT
        x_pos = int((1 - x_norm) * self.width)
        y_pos = int(y_norm * self.height)

        return (x_pos, y_pos)

    def draw_frame(self, landmarks) -> np.ndarray:
        """Draw a single frame with robot pose."""
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)

        if landmarks is None or len(landmarks) == 0:
            # Draw "No pose detected" message
            cv2.putText(frame, "Processing...", (200, 240),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, self.white, 2)
            return frame

        # Draw connections
        for start_idx, end_idx, color, thickness in self.connections:
            if start_idx < len(landmarks) and end_idx < len(landmarks):
                start_pos = self.get_position(landmarks[start_idx])
                end_pos = self.get_position(landmarks[end_idx])
                cv2.line(frame, start_pos, end_pos, color, thickness)

        # Draw joints
        for joint_idx in self.joints:
            if joint_idx < len(landmarks):
                pos = self.get_position(landmarks[joint_idx])
                cv2.circle(frame, pos, 8, self.white, -1)
                cv2.circle(frame, pos, 6, self.orange, -1)

        return frame

    def create_video(self, poses: list, output_path: str, fps: int = FPS) -> bool:
        """
        Create robot animation video from pose data.

        Args:
            poses: List of pose landmarks for each frame
            output_path: Path to save the output video
            fps: Frames per second

        Returns:
            True if successful, False otherwise
        """
        if not poses:
            return False

        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (self.width, self.height))

        for pose in poses:
            frame = self.draw_frame(pose)
            out.write(frame)

        out.release()
        return True


@app.errorhandler(Exception)
def handle_error(error):
    """Global error handler to return JSON errors instead of HTML."""
    print(f"Unhandled error: {error}")
    traceback.print_exc()
    return jsonify({
        'success': False,
        'error': str(error)
    }), 500


@app.route('/')
def index():
    """Render main page."""
    return render_template('index.html')


@app.route('/api/record', methods=['POST'])
def record_video():
    """Record video from webcam."""
    try:
        # Generate unique filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        video_path = UPLOAD_FOLDER / f"recording_{timestamp}.mp4"

        # Record video
        recorder = VideoRecorder(duration=RECORDING_DURATION)
        success = recorder.record_video(str(video_path))

        if not success:
            return jsonify({
                'success': False,
                'error': 'Failed to access webcam or record video'
            }), 500

        return jsonify({
            'success': True,
            'video_path': str(video_path),
            'filename': video_path.name
        })

    except (RuntimeError, OSError, ValueError, IOError) as error:
        return jsonify({
            'success': False,
            'error': str(error)
        }), 500


@app.route('/api/upload', methods=['POST'])
def upload_video():
    """Upload a video file for processing."""
    try:
        # Check if file was uploaded
        if 'video' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No video file provided'
            }), 400

        video_file = request.files['video']

        # Check if filename is empty
        if video_file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400

        # Validate file extension
        allowed_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.webm'}
        file_ext = Path(video_file.filename).suffix.lower()
        if file_ext not in allowed_extensions:
            return jsonify({
                'success': False,
                'error': f'Invalid file type. Allowed: {", ".join(allowed_extensions)}'
            }), 400

        # Generate unique filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_filename = f"upload_{timestamp}{file_ext}"
        video_path = UPLOAD_FOLDER / safe_filename

        # Save uploaded file
        video_file.save(str(video_path))

        return jsonify({
            'success': True,
            'video_path': str(video_path),
            'filename': video_path.name
        })

    except (RuntimeError, OSError, ValueError, IOError) as error:
        return jsonify({
            'success': False,
            'error': str(error)
        }), 500


def _process_video_internal(video_filename):
    """Internal function to process video and generate animation."""
    video_path = UPLOAD_FOLDER / video_filename
    if not video_path.exists():
        return {'success': False, 'error': 'Video file not found'}, 404

    print(f"Processing video: {video_path}")

    # Extract poses
    extractor = PoseExtractor()
    poses = extractor.extract_poses(str(video_path))
    print(f"Extracted {len(poses)} poses from video")

    if not poses or len(poses) == 0:
        return {'success': False, 'error': 'No poses detected in video.'}, 400

    # Generate robot animation
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_filename = f"robot_{timestamp}.mp4"
    output_path = OUTPUT_FOLDER / output_filename

    animator = RobotAnimator()
    success = animator.create_video(poses, str(output_path))

    if not success:
        return {'success': False, 'error': 'Failed to generate robot animation'}, 500

    print(f"Robot animation created: {output_path}")
    return {
        'success': True,
        'original_video': video_filename,
        'robot_video': output_filename
    }, 200


@app.route('/api/process', methods=['POST'])
def process_video():
    """Process video and generate robot animation."""
    try:
        data = request.get_json()
        video_filename = data.get('filename')

        if not video_filename:
            return jsonify({'success': False, 'error': 'No filename provided'}), 400

        result, status_code = _process_video_internal(video_filename)
        return jsonify(result), status_code

    except (RuntimeError, OSError, ValueError, IOError, FileNotFoundError, KeyError) as error:
        print(f"Process video error: {error}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f'Processing failed: {str(error)}'
        }), 500


@app.route('/api/download/<filename>')
def download_video(filename):
    """Download a video file."""
    # Check uploads folder first
    file_path = UPLOAD_FOLDER / filename
    if file_path.exists():
        return send_file(file_path, as_attachment=True)

    # Check outputs folder
    file_path = OUTPUT_FOLDER / filename
    if file_path.exists():
        return send_file(file_path, as_attachment=True)

    return jsonify({'error': 'File not found'}), 404


@app.route('/api/status')
def status():
    """Get server status."""
    # Check if camera is available
    cap = cv2.VideoCapture(0)
    camera_available = cap.isOpened()
    cap.release()

    return jsonify({
        'status': 'online',
        'camera_available': camera_available,
        'pose_detection': 'real' if CVZONE_AVAILABLE else 'demo',
        'recording_duration': RECORDING_DURATION,
        'fps': FPS
    })


def get_local_ip():
    """Get the local IP address of this machine."""
    try:
        # Create a socket connection to get local IP
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # Connect to an external address (doesn't actually send data)
        sock.connect(("8.8.8.8", 80))
        local_ip = sock.getsockname()[0]
        sock.close()
        return local_ip
    except OSError:
        return "127.0.0.1"


def main():
    """Start the web server."""
    local_ip = get_local_ip()

    print("=" * 70)
    print("🤖 Robot Mirror Web Server")
    print("=" * 70)
    print(f"\n📁 Upload folder: {UPLOAD_FOLDER.absolute()}")
    print(f"📁 Output folder: {OUTPUT_FOLDER.absolute()}")
    print(f"⏱️  Recording duration: {RECORDING_DURATION} seconds @ {FPS} FPS")
    print("\n" + "=" * 70)
    print("🌐 Access the web interface from:")
    print("=" * 70)
    print("\n  On this computer:")
    print("    → http://localhost:5000")
    print("    → http://127.0.0.1:5000")
    print("\n  From other devices on your network:")
    print(f"    → http://{local_ip}:5000")
    print("\n" + "=" * 70)
    print("\n💡 Tip: Make sure your firewall allows connections on port 5000")
    print("💡 Tip: Press Ctrl+C to stop the server")
    print("=" * 70 + "\n")

    app.run(host='0.0.0.0', port=5000, debug=True)


if __name__ == '__main__':
    main()
