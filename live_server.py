#!/usr/bin/env python3
"""
Robot Mirror Live Server
Real-time webcam tracking with robot mirroring using WebSocket streaming.
"""
# pylint: disable=global-statement  # Global state needed for WebSocket handlers

import socket
import time
import math
import base64
import os
import sys
import errno
import ssl
import argparse
from pathlib import Path

import cv2
import numpy as np
from flask import Flask, render_template
from flask_socketio import SocketIO, emit
from flask_cors import CORS

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'robot-mirror-secret!'
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Configuration
FPS = 30
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
DEFAULT_PORT = int(os.environ.get('FLASK_PORT', 5000))

# Global state
ROBOT_ACTIVE = False
LATEST_POSE = None  # Store latest pose data from client


def is_port_available(port: int) -> bool:
    """
    Check if a port is available for binding.

    Args:
        port: Port number to check

    Returns:
        True if port is available, False if in use
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1)
    try:
        sock.bind(('0.0.0.0', port))
        sock.close()
        return True
    except OSError as error:
        if error.errno == errno.EADDRINUSE:
            return False
        raise


def find_available_port(start_port: int = 5000, max_attempts: int = 10) -> int:
    """
    Find an available port starting from start_port.

    Args:
        start_port: Port to start searching from
        max_attempts: Maximum number of ports to try

    Returns:
        Available port number

    Raises:
        RuntimeError: If no available port found
    """
    for port in range(start_port, start_port + max_attempts):
        if is_port_available(port):
            return port
    raise RuntimeError(f"No available ports found in range {start_port}-{start_port + max_attempts}")


def get_process_using_port(port: int) -> str:
    """
    Get information about process using a port.

    Args:
        port: Port number to check

    Returns:
        String describing the process, or empty string if not found
    """
    try:
        import subprocess
        result = subprocess.run(
            ['lsof', '-i', f':{port}', '-t'],
            capture_output=True,
            text=True,
            timeout=2
        )
        if result.returncode == 0 and result.stdout.strip():
            pid = result.stdout.strip()
            return f"PID {pid}"
    except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.SubprocessError):
        pass
    return "unknown process"


class LivePoseGenerator:
    """Generates real-time animated poses for demo mode."""

    def __init__(self):
        """Initialize pose generator."""
        self.frame_count = 0
        self.start_time = time.time()

    def generate_pose(self) -> list:
        """
        Generate a single pose frame based on current time.

        Returns:
            List of landmarks in format [id, x, y, z]
        """
        # Use time-based animation for smooth real-time movement
        elapsed = time.time() - self.start_time
        angle = elapsed * math.pi  # Oscillate over time

        center_x, center_y = FRAME_WIDTH // 2, FRAME_HEIGHT // 2
        pose = []

        # Head (landmarks 0-10)
        head_y = center_y - 100
        for i in range(11):
            pose.append([i, center_x, head_y, 0])

        # Shoulders (11, 12)
        shoulder_width = 80
        pose.append([11, center_x - shoulder_width, center_y, 0])
        pose.append([12, center_x + shoulder_width, center_y, 0])

        # Elbows (13, 14) - animated waving
        wave_amplitude = 60
        elbow_offset = wave_amplitude * math.sin(angle)
        pose.append([13, center_x - shoulder_width - 40, center_y + 60 + elbow_offset, 0])
        pose.append([14, center_x + shoulder_width + 40, center_y + 60 - elbow_offset, 0])

        # Wrists (15, 16) - animated waving
        wrist_offset = wave_amplitude * 1.5 * math.sin(angle)
        pose.append([15, center_x - shoulder_width - 40, center_y + 120 + wrist_offset, 0])
        pose.append([16, center_x + shoulder_width + 40, center_y + 120 - wrist_offset, 0])

        # Fill remaining hand landmarks (17-22)
        for i in range(17, 23):
            pose.append([i, center_x, center_y, 0])

        # Hips (23, 24)
        hip_width = 60
        hip_y = center_y + 100
        pose.append([23, center_x - hip_width, hip_y, 0])
        pose.append([24, center_x + hip_width, hip_y, 0])

        # Knees (25, 26)
        pose.append([25, center_x - hip_width, hip_y + 80, 0])
        pose.append([26, center_x + hip_width, hip_y + 80, 0])

        # Ankles (27, 28)
        pose.append([27, center_x - hip_width, hip_y + 160, 0])
        pose.append([28, center_x + hip_width, hip_y + 160, 0])

        # Feet (29-32)
        for i in range(29, 33):
            pose.append([i, center_x, hip_y + 170, 0])

        self.frame_count += 1
        return pose


class RobotRenderer:
    """Renders robot stick figure from pose landmarks."""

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

    def __init__(self, width: int = FRAME_WIDTH, height: int = FRAME_HEIGHT):
        """Initialize robot renderer."""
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

        # TensorFlow.js MoveNet returns normalized coordinates (0-1)
        # Need to scale to pixel coordinates
        # If coordinates are already in pixel range (> 1), don't scale
        if x_coord <= 1.0 and y_coord <= 1.0:
            # Normalized coordinates - scale to frame size
            x_coord = x_coord * FRAME_WIDTH
            y_coord = y_coord * FRAME_HEIGHT

        # Flip for mirror effect
        x_pos = int((FRAME_WIDTH - x_coord))
        y_pos = int(y_coord)

        return (x_pos, y_pos)

    def draw_robot_limb(self, frame, start_pos, end_pos, color, width=25):
        """Draw a robot limb as a rounded rectangle."""
        # Calculate angle and length
        dx = end_pos[0] - start_pos[0]
        dy = end_pos[1] - start_pos[1]
        angle = np.arctan2(dy, dx)
        length = int(np.sqrt(dx*dx + dy*dy))

        if length < 5:
            return

        # Create rectangle points
        half_width = width // 2
        cos_a = np.cos(angle)
        sin_a = np.sin(angle)

        # Four corners of the rectangle
        p1 = (int(start_pos[0] - half_width * sin_a), int(start_pos[1] + half_width * cos_a))
        p2 = (int(start_pos[0] + half_width * sin_a), int(start_pos[1] - half_width * cos_a))
        p3 = (int(end_pos[0] + half_width * sin_a), int(end_pos[1] - half_width * cos_a))
        p4 = (int(end_pos[0] - half_width * sin_a), int(end_pos[1] + half_width * cos_a))

        points = np.array([p1, p2, p3, p4], np.int32)

        # Draw filled limb
        cv2.fillPoly(frame, [points], color)
        # Draw outline
        cv2.polylines(frame, [points], True, self.white, 2)

    def render_frame(self, landmarks) -> np.ndarray:
        """Render a single robot frame with robot-like appearance."""
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)

        if not landmarks or len(landmarks) == 0:
            # Show waiting message
            cv2.putText(frame, "Waiting for human...", (150, 240),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.2, self.white, 3)
            cv2.putText(frame, "Stand in front of camera", (120, 280),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (100, 100, 255), 2)
            return frame

        # Draw torso (chest rectangle)
        if (self.Landmark.LEFT_SHOULDER < len(landmarks) and
            self.Landmark.RIGHT_SHOULDER < len(landmarks) and
            self.Landmark.LEFT_HIP < len(landmarks) and
            self.Landmark.RIGHT_HIP < len(landmarks)):

            left_shoulder = self.get_position(landmarks[self.Landmark.LEFT_SHOULDER])
            right_shoulder = self.get_position(landmarks[self.Landmark.RIGHT_SHOULDER])
            left_hip = self.get_position(landmarks[self.Landmark.LEFT_HIP])
            right_hip = self.get_position(landmarks[self.Landmark.RIGHT_HIP])

            # Draw torso as rounded rectangle
            torso_points = np.array([left_shoulder, right_shoulder, right_hip, left_hip], np.int32)
            cv2.fillPoly(frame, [torso_points], self.blue)
            cv2.polylines(frame, [torso_points], True, self.white, 3)

            # Add chest detail (center line)
            chest_top = ((left_shoulder[0] + right_shoulder[0])//2, (left_shoulder[1] + right_shoulder[1])//2)
            chest_bottom = ((left_hip[0] + right_hip[0])//2, (left_hip[1] + right_hip[1])//2)
            cv2.line(frame, chest_top, chest_bottom, (200, 200, 200), 2)

        # Draw arms (upper and lower)
        arm_connections = [
            (self.Landmark.LEFT_SHOULDER, self.Landmark.LEFT_ELBOW, self.green, 22),
            (self.Landmark.LEFT_ELBOW, self.Landmark.LEFT_WRIST, self.green, 18),
            (self.Landmark.RIGHT_SHOULDER, self.Landmark.RIGHT_ELBOW, self.green, 22),
            (self.Landmark.RIGHT_ELBOW, self.Landmark.RIGHT_WRIST, self.green, 18),
        ]

        for start_idx, end_idx, color, width in arm_connections:
            if start_idx < len(landmarks) and end_idx < len(landmarks):
                start_pos = self.get_position(landmarks[start_idx])
                end_pos = self.get_position(landmarks[end_idx])
                self.draw_robot_limb(frame, start_pos, end_pos, color, width)

        # Draw legs (upper and lower)
        leg_connections = [
            (self.Landmark.LEFT_HIP, self.Landmark.LEFT_KNEE, self.red, 24),
            (self.Landmark.LEFT_KNEE, self.Landmark.LEFT_ANKLE, self.red, 20),
            (self.Landmark.RIGHT_HIP, self.Landmark.RIGHT_KNEE, self.red, 24),
            (self.Landmark.RIGHT_KNEE, self.Landmark.RIGHT_ANKLE, self.red, 20),
        ]

        for start_idx, end_idx, color, width in leg_connections:
            if start_idx < len(landmarks) and end_idx < len(landmarks):
                start_pos = self.get_position(landmarks[start_idx])
                end_pos = self.get_position(landmarks[end_idx])
                self.draw_robot_limb(frame, start_pos, end_pos, color, width)

        # Draw robot head with face
        if self.Landmark.NOSE < len(landmarks):
            nose_pos = self.get_position(landmarks[self.Landmark.NOSE])
            head_center_x, head_center_y = nose_pos

            # Head (larger rectangle)
            head_size = 60
            head_top_left = (head_center_x - head_size//2, head_center_y - head_size//2 - 20)
            head_bottom_right = (head_center_x + head_size//2, head_center_y + head_size//2 - 20)

            # Draw head with metallic look
            cv2.rectangle(frame, head_top_left, head_bottom_right, (180, 180, 180), -1)
            cv2.rectangle(frame, head_top_left, head_bottom_right, self.white, 3)

            # Robot antenna
            antenna_start = (head_center_x, head_top_left[1])
            antenna_end = (head_center_x, head_top_left[1] - 20)
            cv2.line(frame, antenna_start, antenna_end, self.orange, 3)
            cv2.circle(frame, antenna_end, 6, self.red, -1)

            # Robot eyes (LED-style)
            eye_y = head_center_y - 25
            left_eye_pos = (head_center_x - 15, eye_y)
            right_eye_pos = (head_center_x + 15, eye_y)

            # Outer eye circles (white)
            cv2.circle(frame, left_eye_pos, 10, self.white, -1)
            cv2.circle(frame, right_eye_pos, 10, self.white, -1)

            # Inner eye circles (glowing cyan)
            cv2.circle(frame, left_eye_pos, 7, (255, 255, 0), -1)  # Cyan
            cv2.circle(frame, right_eye_pos, 7, (255, 255, 0), -1)

            # Eye pupils
            cv2.circle(frame, left_eye_pos, 3, self.black, -1)
            cv2.circle(frame, right_eye_pos, 3, self.black, -1)

            # Robot mouth (LED display style)
            mouth_y = head_center_y - 5
            mouth_left = head_center_x - 20
            mouth_right = head_center_x + 20
            cv2.line(frame, (mouth_left, mouth_y), (mouth_right, mouth_y), (0, 200, 0), 4)
            # Smile curve
            cv2.ellipse(frame, (head_center_x, mouth_y - 5), (20, 10), 0, 0, 180, (0, 200, 0), 3)

        # Draw mechanical joints (larger circles with details)
        for joint_idx in self.joints:
            if joint_idx < len(landmarks):
                pos = self.get_position(landmarks[joint_idx])
                # Outer joint (metallic)
                cv2.circle(frame, pos, 12, (200, 200, 200), -1)
                # Inner joint (darker)
                cv2.circle(frame, pos, 10, (100, 100, 100), -1)
                # Center bolt
                cv2.circle(frame, pos, 4, self.orange, -1)
                cv2.circle(frame, pos, 2, self.black, -1)

        # Draw hand/feet rectangles
        for hand_idx in [self.Landmark.LEFT_WRIST, self.Landmark.RIGHT_WRIST]:
            if hand_idx < len(landmarks):
                pos = self.get_position(landmarks[hand_idx])
                # Robot hands (rectangles)
                hand_size = 15
                top_left = (pos[0] - hand_size//2, pos[1] - hand_size//2)
                bottom_right = (pos[0] + hand_size//2, pos[1] + hand_size//2)
                cv2.rectangle(frame, top_left, bottom_right, self.green, -1)
                cv2.rectangle(frame, top_left, bottom_right, self.white, 2)

        for foot_idx in [self.Landmark.LEFT_ANKLE, self.Landmark.RIGHT_ANKLE]:
            if foot_idx < len(landmarks):
                pos = self.get_position(landmarks[foot_idx])
                # Robot feet (rectangles)
                foot_width = 20
                foot_height = 12
                top_left = (pos[0] - foot_width//2, pos[1] - foot_height//2)
                bottom_right = (pos[0] + foot_width//2, pos[1] + foot_height//2)
                cv2.rectangle(frame, top_left, bottom_right, self.red, -1)
                cv2.rectangle(frame, top_left, bottom_right, self.white, 2)

        return frame


def get_local_ip():
    """Get the local IP address of this machine."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.connect(("8.8.8.8", 80))
        local_ip = sock.getsockname()[0]
        sock.close()
        return local_ip
    except OSError:
        return "127.0.0.1"


def get_ssl_context():
    """
    Get SSL context for HTTPS server.

    Returns:
        ssl.SSLContext if certificates exist, None otherwise
    """
    cert_file = Path(__file__).parent / 'ssl' / 'cert.pem'
    key_file = Path(__file__).parent / 'ssl' / 'key.pem'

    if not cert_file.exists() or not key_file.exists():
        return None

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(str(cert_file), str(key_file))
    return context


def setup_https():
    """
    Set up HTTPS by generating certificates if needed.

    Returns:
        True if setup successful, False otherwise
    """
    cert_file = Path(__file__).parent / 'ssl' / 'cert.pem'
    key_file = Path(__file__).parent / 'ssl' / 'key.pem'

    # Check if certificates already exist
    if cert_file.exists() and key_file.exists():
        return True

    print("\n" + "=" * 70)
    print("🔒 HTTPS certificates not found")
    print("=" * 70)
    print("\nGenerating self-signed SSL certificates...")
    print("This is required for camera access from network devices.")
    print("")

    # Run the certificate generation script
    import subprocess
    try:
        result = subprocess.run(
            [sys.executable, 'generate_ssl_cert.py'],
            timeout=60
        )
        return result.returncode == 0
    except (subprocess.TimeoutExpired, subprocess.SubprocessError) as error:
        print(f"❌ Error generating certificates: {error}")
        return False


def frame_to_base64(frame: np.ndarray) -> str:
    """Convert OpenCV frame to base64 encoded JPEG."""
    _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
    jpg_as_text = base64.b64encode(buffer).decode('utf-8')
    return f"data:image/jpeg;base64,{jpg_as_text}"


@app.route('/')
def index():
    """Render main page."""
    return render_template('live.html')


@app.route('/test')
def test_camera():
    """Render camera test page."""
    return render_template('camera_test.html')


@socketio.on('webcam_frame_upload')
def handle_webcam_frame(data):
    """Receive webcam frame from client browser."""
    # Client sends frames - just echo them back for display
    # In real implementation, you could process these frames
    socketio.emit('webcam_frame', {'frame': data['frame']})


@socketio.on('check_server_camera')
def handle_check_camera():
    """Check if server has a camera (for backwards compatibility)."""
    cap = cv2.VideoCapture(0)
    has_camera = cap.isOpened()
    cap.release()
    emit('server_camera_status', {'available': has_camera})


@socketio.on('pose_data')
def handle_pose_data(data):
    """Receive real pose data from client - ONLY accepts human poses."""
    global LATEST_POSE
    landmarks = data.get('landmarks')

    if not landmarks or len(landmarks) == 0:
        LATEST_POSE = None
        return

    # Check confidence scores - only accept if human is clearly detected
    # landmarks format: [id, x, y, confidence]
    confidence_scores = [lm[3] for lm in landmarks if len(lm) > 3]

    if not confidence_scores:
        LATEST_POSE = None
        return

    # Calculate average confidence
    avg_confidence = sum(confidence_scores) / len(confidence_scores)

    # Only accept pose if average confidence is high (human clearly detected)
    MIN_CONFIDENCE = 0.3  # Threshold for human detection
    if avg_confidence >= MIN_CONFIDENCE:
        LATEST_POSE = landmarks
        # Debug: Uncomment to see pose updates
        # print(f"📡 Human detected! Confidence: {avg_confidence:.2f}")
    else:
        LATEST_POSE = None
        # print(f"⚠️ Low confidence ({avg_confidence:.2f}) - ignoring")


@socketio.on('start_robot')
def handle_start_robot():
    """Start robot mirroring - ONLY follows HUMAN movements."""
    global ROBOT_ACTIVE, LATEST_POSE
    ROBOT_ACTIVE = True

    # CRITICAL: Reset pose data to prevent using old cached poses
    LATEST_POSE = None
    print("🔄 Cleared old pose data - waiting for LIVE poses from webcam...")

    renderer = RobotRenderer()
    last_pose = None  # Track previous pose to detect movement
    no_human_frames = 0  # Count frames without human detection
    human_detected = False

    print("🤖 Robot started - HUMAN DETECTION MODE")
    print("👤 Waiting for human to appear in camera...")

    while ROBOT_ACTIVE:
        # Only render if we have REAL pose data from a HUMAN
        if LATEST_POSE and len(LATEST_POSE) > 0:
            # Human detected!
            if not human_detected:
                print("✓✓✓ HUMAN DETECTED - Robot now copying YOUR movements! ✓✓✓")
                human_detected = True

            pose = LATEST_POSE
            last_pose = pose
            no_human_frames = 0

        else:
            # No human detected
            if human_detected:
                no_human_frames += 1

                # If human lost for more than 1 second, show waiting message
                if no_human_frames > FPS:
                    print("⚠️ Human lost - Robot waiting...")
                    human_detected = False
                    pose = None
                else:
                    # Keep showing last pose for smooth transition
                    pose = last_pose
            else:
                pose = None

        # Render robot (will show "waiting" message if no pose)
        robot_frame = renderer.render_frame(pose)

        # Convert to base64 and send
        frame_data = frame_to_base64(robot_frame)
        socketio.emit('robot_frame', {'frame': frame_data})

        # Control frame rate
        socketio.sleep(1 / FPS)

    print("🤖 Robot stopped")


@socketio.on('stop_robot')
def handle_stop_robot():
    """Stop robot mirroring."""
    global ROBOT_ACTIVE
    ROBOT_ACTIVE = False
    print("Robot stop requested")


@socketio.on('connect')
def handle_connect():
    """Handle client connection."""
    print("Client connected")
    emit('status', {
        'connected': True,
        'mode': 'demo',
        'fps': FPS,
        'resolution': f"{FRAME_WIDTH}x{FRAME_HEIGHT}"
    })


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection."""
    global WEBCAM_ACTIVE, ROBOT_ACTIVE
    WEBCAM_ACTIVE = False
    ROBOT_ACTIVE = False
    print("Client disconnected")


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description='Robot Mirror Live Tracking Server',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        '--https',
        action='store_true',
        help='Enable HTTPS mode (required for camera access from network)'
    )
    parser.add_argument(
        '--port',
        type=int,
        default=DEFAULT_PORT,
        help=f'Port to use (default: {DEFAULT_PORT})'
    )
    return parser.parse_args()


def main():
    """Start the live tracking server."""
    # Parse command-line arguments
    args = parse_args()

    # Override port if specified
    if args.port != DEFAULT_PORT:
        port = args.port
    else:
        port = DEFAULT_PORT

    local_ip = get_local_ip()

    # HTTPS mode handling
    use_https = args.https or os.environ.get('FLASK_HTTPS', '').lower() in ('1', 'true', 'yes')
    ssl_context = None
    protocol = 'http'

    if use_https:
        # Set up HTTPS certificates
        if not setup_https():
            print("\n❌ Failed to set up HTTPS certificates")
            print("Run: python generate_ssl_cert.py")
            sys.exit(1)

        ssl_context = get_ssl_context()
        if ssl_context is None:
            print("\n❌ SSL certificates not found")
            print("Run: python generate_ssl_cert.py")
            sys.exit(1)

        protocol = 'https'
        print("\n" + "=" * 70)
        print("🔒 HTTPS Mode Enabled")
        print("=" * 70)
        print("\n✅ SSL certificates loaded successfully")
        print("⚠️  Your browser will show a security warning (normal for self-signed certs)")
        print("   Click 'Advanced' and 'Proceed' to continue")
        print("")

    # Check if default port is available
    port = port
    if not is_port_available(port):
        process_info = get_process_using_port(port)
        print("\n" + "=" * 70)
        print("⚠️  PORT CONFLICT DETECTED")
        print("=" * 70)
        print(f"\n❌ Port {port} is already in use by {process_info}")
        print("\n📋 Options to fix this:")
        print(f"   1. Kill the process: kill $(lsof -ti:{port})")
        print(f"   2. Use a different port: FLASK_PORT=5001 python {sys.argv[0]}")
        print("   3. Let me auto-find an available port (recommended)")
        print("\n" + "=" * 70)

        # Try to find an available port automatically
        try:
            port = find_available_port(start_port=port + 1)
            print(f"\n✅ Auto-selected available port: {port}")
            print("\n" + "=" * 70)
        except RuntimeError as error:
            print(f"\n❌ Error: {error}")
            print("\nPlease manually stop the process using the port or specify a custom port.")
            print("=" * 70 + "\n")
            sys.exit(1)

    print("\n" + "=" * 70)
    print("🤖 Robot Mirror Live Tracking Server")
    print("=" * 70)
    print("\n⚡ Real-time mode: Demo animation (Python 3.13 compatible)")
    print(f"🎥 Frame rate: {FPS} FPS")
    print(f"📐 Resolution: {FRAME_WIDTH}x{FRAME_HEIGHT}")
    print(f"🔌 Port: {port}")
    print(f"🔒 Protocol: {protocol.upper()}")
    print("\n" + "=" * 70)
    print("🌐 Access the live interface from:")
    print("=" * 70)
    print("\n  On this computer:")
    print(f"    → {protocol}://localhost:{port}")
    print(f"    → {protocol}://127.0.0.1:{port}")
    print("\n  From other devices on your network:")
    print(f"    → {protocol}://{local_ip}:{port}")
    print("\n" + "=" * 70)
    print("\n💡 Tip: Robot uses demo animation (waving arms)")
    print("💡 Tip: For real pose tracking, use Python 3.11 with MediaPipe")
    print("💡 Tip: Press Ctrl+C to stop the server")
    print(f"💡 Tip: To use a specific port, use --port <PORT>")

    if not use_https:
        print("\n⚠️  WARNING: Running in HTTP mode")
        print("   Camera access from network devices will NOT work!")
        print("   Use --https flag or run: make live-https")

    print("=" * 70 + "\n")

    try:
        socketio.run(
            app,
            host='0.0.0.0',
            port=port,
            debug=False,
            allow_unsafe_werkzeug=True,
            ssl_context=ssl_context
        )
    except OSError as error:
        if error.errno == errno.EADDRINUSE:
            print("\n" + "=" * 70)
            print("❌ ERROR: Address already in use")
            print("=" * 70)
            print(f"\nPort {port} is in use by another program.")
            print("Either identify and stop that program, or start the server with a different port.")
            print(f"\nExample: FLASK_PORT=5001 python {sys.argv[0]}")
            print("=" * 70 + "\n")
            sys.exit(1)
        raise


if __name__ == '__main__':
    main()
