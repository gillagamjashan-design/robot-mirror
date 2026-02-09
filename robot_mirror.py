#!/usr/bin/env python3
"""
Robot Mirror - Real-time body movement tracking and robot mirroring
Uses MediaPipe for pose detection and Pygame for rendering a robot that copies your movements.
"""

import sys
from typing import Optional, Tuple

import cv2
import mediapipe as mp
import pygame

# Initialize MediaPipe Pose
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

# Color constants (RGB format for Pygame)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
BLUE = (100, 150, 255)
RED = (255, 100, 100)
ORANGE = (255, 165, 0)

# Window dimensions
WEBCAM_WIDTH = 640
WEBCAM_HEIGHT = 480
ROBOT_WIDTH = 640
ROBOT_HEIGHT = 480


class PoseTracker:
    """Handles webcam input and pose detection using MediaPipe."""

    def __init__(self):
        """Initialize the webcam and MediaPipe pose detector."""
        # Open webcam (0 is usually the default camera)
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, WEBCAM_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, WEBCAM_HEIGHT)

        if not self.cap.isOpened():
            raise RuntimeError(
                "Could not open webcam. Please check your camera connection."
            )

        # Initialize MediaPipe Pose with optimized settings
        self.pose = mp_pose.Pose(
            min_detection_confidence=0.5,  # Minimum confidence for detection
            min_tracking_confidence=0.5,  # Minimum confidence for tracking
            model_complexity=1,  # 0=lightweight, 1=balanced, 2=heavy
        )

        self.landmarks = None

    def get_frame_and_pose(self):
        """
        Capture a frame from webcam and detect pose landmarks.

        Returns:
            Tuple of (frame, pose_landmarks) or (None, None) if capture fails
        """
        success, frame = self.cap.read()
        if not success:
            return None, None

        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)

        # Convert BGR (OpenCV) to RGB (MediaPipe)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Process frame to detect pose
        results = self.pose.process(rgb_frame)

        # Draw pose landmarks on the webcam frame
        if results.pose_landmarks:
            mp_drawing.draw_landmarks(
                frame,
                results.pose_landmarks,
                mp_pose.POSE_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                mp_drawing.DrawingSpec(color=(0, 0, 255), thickness=2),
            )
            self.landmarks = results.pose_landmarks

        return frame, results.pose_landmarks

    def release(self):
        """Release webcam and MediaPipe resources."""
        self.cap.release()
        self.pose.close()


class RobotRenderer:
    """Handles rendering of the robot figure that mirrors the detected pose."""

    # Define body part connections as class constant
    # Each connection is (start_joint, end_joint, color, thickness)
    BODY_CONNECTIONS = None  # Will be initialized after mp_pose is available

    # Joint indices for drawing circles
    JOINT_INDICES = None  # Will be initialized after mp_pose is available

    def __init__(self, width: int, height: int):
        """
        Initialize Pygame window for robot rendering.

        Args:
            width: Window width in pixels
            height: Window height in pixels
        """
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Robot Mirror - Your Digital Twin")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)

        # Initialize class constants if not already done
        if RobotRenderer.BODY_CONNECTIONS is None:
            RobotRenderer._initialize_constants()

    @staticmethod
    def _initialize_constants():
        """Initialize class constants for body connections and joints."""
        RobotRenderer.BODY_CONNECTIONS = [
            # Head and neck
            (mp_pose.PoseLandmark.NOSE, mp_pose.PoseLandmark.LEFT_EYE, ORANGE, 4),
            (mp_pose.PoseLandmark.NOSE, mp_pose.PoseLandmark.RIGHT_EYE, ORANGE, 4),
            (mp_pose.PoseLandmark.LEFT_EYE, mp_pose.PoseLandmark.LEFT_EAR, ORANGE, 4),
            (mp_pose.PoseLandmark.RIGHT_EYE, mp_pose.PoseLandmark.RIGHT_EAR, ORANGE, 4),
            # Torso
            (mp_pose.PoseLandmark.LEFT_SHOULDER, mp_pose.PoseLandmark.RIGHT_SHOULDER, BLUE, 8),
            (mp_pose.PoseLandmark.LEFT_SHOULDER, mp_pose.PoseLandmark.LEFT_HIP, BLUE, 6),
            (mp_pose.PoseLandmark.RIGHT_SHOULDER, mp_pose.PoseLandmark.RIGHT_HIP, BLUE, 6),
            (mp_pose.PoseLandmark.LEFT_HIP, mp_pose.PoseLandmark.RIGHT_HIP, BLUE, 8),
            # Left arm
            (mp_pose.PoseLandmark.LEFT_SHOULDER, mp_pose.PoseLandmark.LEFT_ELBOW, GREEN, 5),
            (mp_pose.PoseLandmark.LEFT_ELBOW, mp_pose.PoseLandmark.LEFT_WRIST, GREEN, 5),
            # Right arm
            (mp_pose.PoseLandmark.RIGHT_SHOULDER, mp_pose.PoseLandmark.RIGHT_ELBOW, GREEN, 5),
            (mp_pose.PoseLandmark.RIGHT_ELBOW, mp_pose.PoseLandmark.RIGHT_WRIST, GREEN, 5),
            # Left leg
            (mp_pose.PoseLandmark.LEFT_HIP, mp_pose.PoseLandmark.LEFT_KNEE, RED, 5),
            (mp_pose.PoseLandmark.LEFT_KNEE, mp_pose.PoseLandmark.LEFT_ANKLE, RED, 5),
            # Right leg
            (mp_pose.PoseLandmark.RIGHT_HIP, mp_pose.PoseLandmark.RIGHT_KNEE, RED, 5),
            (mp_pose.PoseLandmark.RIGHT_KNEE, mp_pose.PoseLandmark.RIGHT_ANKLE, RED, 5),
        ]

        RobotRenderer.JOINT_INDICES = [
            mp_pose.PoseLandmark.NOSE,
            mp_pose.PoseLandmark.LEFT_SHOULDER,
            mp_pose.PoseLandmark.RIGHT_SHOULDER,
            mp_pose.PoseLandmark.LEFT_ELBOW,
            mp_pose.PoseLandmark.RIGHT_ELBOW,
            mp_pose.PoseLandmark.LEFT_WRIST,
            mp_pose.PoseLandmark.RIGHT_WRIST,
            mp_pose.PoseLandmark.LEFT_HIP,
            mp_pose.PoseLandmark.RIGHT_HIP,
            mp_pose.PoseLandmark.LEFT_KNEE,
            mp_pose.PoseLandmark.RIGHT_KNEE,
            mp_pose.PoseLandmark.LEFT_ANKLE,
            mp_pose.PoseLandmark.RIGHT_ANKLE,
        ]

    def get_joint_position(self, landmark, flip_x: bool = False) -> Tuple[int, int]:
        """
        Convert MediaPipe normalized coordinates to screen coordinates.

        Args:
            landmark: MediaPipe landmark with x, y coordinates (0-1 range)
            flip_x: Whether to flip horizontally (for mirror effect)

        Returns:
            Tuple of (x, y) screen coordinates
        """
        if flip_x:
            x = int((1 - landmark.x) * self.width)
        else:
            x = int(landmark.x * self.width)
        y = int(landmark.y * self.height)
        return (x, y)

    def draw_robot(self, pose_landmarks):
        """
        Draw a stick-figure robot based on detected pose landmarks.

        Args:
            pose_landmarks: MediaPipe pose landmarks object
        """
        # Clear screen with black background
        self.screen.fill(BLACK)

        if pose_landmarks is None:
            # Show message if no pose detected
            text = self.font.render("Stand in front of camera", True, WHITE)
            text_rect = text.get_rect(center=(self.width // 2, self.height // 2))
            self.screen.blit(text, text_rect)
            return

        landmarks = pose_landmarks.landmark

        # Draw all connections (limbs) using class constants
        self._draw_connections(landmarks)

        # Draw joints as circles using class constants
        self._draw_joints(landmarks)

    def _draw_connections(self, landmarks):
        """Draw limb connections between joints."""
        for start_idx, end_idx, color, thickness in self.BODY_CONNECTIONS:
            start_landmark = landmarks[start_idx.value]
            end_landmark = landmarks[end_idx.value]

            # Only draw if both landmarks are visible
            if start_landmark.visibility > 0.5 and end_landmark.visibility > 0.5:
                start_pos = self.get_joint_position(start_landmark, flip_x=True)
                end_pos = self.get_joint_position(end_landmark, flip_x=True)
                pygame.draw.line(self.screen, color, start_pos, end_pos, thickness)

    def _draw_joints(self, landmarks):
        """Draw circles at joint positions."""
        for joint_idx in self.JOINT_INDICES:
            landmark = landmarks[joint_idx.value]
            if landmark.visibility > 0.5:
                pos = self.get_joint_position(landmark, flip_x=True)
                pygame.draw.circle(self.screen, WHITE, pos, 8)
                pygame.draw.circle(self.screen, ORANGE, pos, 6)

    def update_display(self):
        """Update the display and maintain frame rate."""
        pygame.display.flip()
        self.clock.tick(30)  # 30 FPS

    def quit(self):
        """Clean up Pygame resources."""
        pygame.quit()


def main():
    """Main application loop."""
    print("=" * 60)
    print("Robot Mirror - Real-time Movement Tracking")
    print("=" * 60)
    print("\nInitializing...")
    print("- Setting up webcam")
    print("- Loading pose detection model")
    print("- Creating robot renderer")
    print("\nControls:")
    print("  ESC or Q - Quit the application")
    print("  Any other key - Continue")
    print("\nStand in front of your camera and move!")
    print("=" * 60)

    try:
        # Initialize components
        tracker = PoseTracker()
        renderer = RobotRenderer(ROBOT_WIDTH, ROBOT_HEIGHT)

        print("\n✓ Initialization complete!")
        print("\nRunning... (Press ESC or Q to quit)\n")

        # Main loop
        running = True
        while running:
            # Handle Pygame events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_q):
                        running = False

            # Get webcam frame and detect pose
            frame, pose_landmarks = tracker.get_frame_and_pose()

            if frame is None:
                print("Failed to capture frame from webcam")
                break

            # Draw robot mirroring the pose
            renderer.draw_robot(pose_landmarks)
            renderer.update_display()

            # Show webcam feed in OpenCV window
            cv2.imshow("Webcam Feed (with pose overlay)", frame)

            # Check for OpenCV window quit
            if cv2.waitKey(1) & 0xFF == ord("q"):
                running = False

        print("\nShutting down...")

    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    except (RuntimeError, OSError, ValueError) as error:
        print(f"\nError: {error}")
        return 1
    finally:
        # Clean up resources
        tracker.release()
        renderer.quit()
        cv2.destroyAllWindows()
        print("Goodbye!")

    return 0


if __name__ == "__main__":
    sys.exit(main())
