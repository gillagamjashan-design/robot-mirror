#!/usr/bin/env python3
"""
Robot Mirror - Real-time body movement tracking and robot mirroring
Uses cvzone (MediaPipe wrapper) for pose detection and Pygame for rendering a robot.
"""

import sys
from typing import Tuple

import cv2
import pygame
from cvzone.PoseModule import PoseDetector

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


# MediaPipe pose landmark indices (cvzone uses same indices)
class PoseLandmark:
    """MediaPipe pose landmark indices."""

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


class PoseTracker:
    """Handles webcam input and pose detection using cvzone."""

    def __init__(self):
        """Initialize the webcam and cvzone pose detector."""
        # Open webcam (0 is usually the default camera)
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, WEBCAM_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, WEBCAM_HEIGHT)

        if not self.cap.isOpened():
            raise RuntimeError(
                "Could not open webcam. Please check your camera connection."
            )

        # Initialize cvzone PoseDetector with optimized settings
        self.detector = PoseDetector(
            staticMode=False,  # Dynamic tracking for video
            modelComplexity=1,  # 0=lightweight, 1=balanced, 2=heavy
            smoothLandmarks=True,  # Smooth landmarks over time
            detectionCon=0.5,  # Minimum detection confidence
            trackCon=0.5,  # Minimum tracking confidence
        )

        self.landmarks = None

    def get_frame_and_pose(self):
        """
        Capture a frame from webcam and detect pose landmarks.

        Returns:
            Tuple of (frame, landmarks_list) or (None, None) if capture fails
        """
        success, frame = self.cap.read()
        if not success:
            return None, None

        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)

        # Detect pose using cvzone
        frame = self.detector.findPose(frame, draw=True)
        lm_list, _ = self.detector.findPosition(frame, draw=False)

        # Store landmarks if detected
        if lm_list:
            self.landmarks = lm_list
            return frame, lm_list

        return frame, None

    def release(self):
        """Release webcam resources."""
        self.cap.release()


class RobotRenderer:
    """Handles rendering of the robot figure that mirrors the detected pose."""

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

        # Initialize body part connections
        # Each connection is (start_joint, end_joint, color, thickness)
        self.body_connections = [
            # Head and neck
            (PoseLandmark.NOSE, PoseLandmark.LEFT_EYE, ORANGE, 4),
            (PoseLandmark.NOSE, PoseLandmark.RIGHT_EYE, ORANGE, 4),
            (PoseLandmark.LEFT_EYE, PoseLandmark.LEFT_EAR, ORANGE, 4),
            (PoseLandmark.RIGHT_EYE, PoseLandmark.RIGHT_EAR, ORANGE, 4),
            # Torso
            (PoseLandmark.LEFT_SHOULDER, PoseLandmark.RIGHT_SHOULDER, BLUE, 8),
            (PoseLandmark.LEFT_SHOULDER, PoseLandmark.LEFT_HIP, BLUE, 6),
            (PoseLandmark.RIGHT_SHOULDER, PoseLandmark.RIGHT_HIP, BLUE, 6),
            (PoseLandmark.LEFT_HIP, PoseLandmark.RIGHT_HIP, BLUE, 8),
            # Left arm
            (PoseLandmark.LEFT_SHOULDER, PoseLandmark.LEFT_ELBOW, GREEN, 5),
            (PoseLandmark.LEFT_ELBOW, PoseLandmark.LEFT_WRIST, GREEN, 5),
            # Right arm
            (PoseLandmark.RIGHT_SHOULDER, PoseLandmark.RIGHT_ELBOW, GREEN, 5),
            (PoseLandmark.RIGHT_ELBOW, PoseLandmark.RIGHT_WRIST, GREEN, 5),
            # Left leg
            (PoseLandmark.LEFT_HIP, PoseLandmark.LEFT_KNEE, RED, 5),
            (PoseLandmark.LEFT_KNEE, PoseLandmark.LEFT_ANKLE, RED, 5),
            # Right leg
            (PoseLandmark.RIGHT_HIP, PoseLandmark.RIGHT_KNEE, RED, 5),
            (PoseLandmark.RIGHT_KNEE, PoseLandmark.RIGHT_ANKLE, RED, 5),
        ]

        # Joint indices for drawing circles
        self.joint_indices = [
            PoseLandmark.NOSE,
            PoseLandmark.LEFT_SHOULDER,
            PoseLandmark.RIGHT_SHOULDER,
            PoseLandmark.LEFT_ELBOW,
            PoseLandmark.RIGHT_ELBOW,
            PoseLandmark.LEFT_WRIST,
            PoseLandmark.RIGHT_WRIST,
            PoseLandmark.LEFT_HIP,
            PoseLandmark.RIGHT_HIP,
            PoseLandmark.LEFT_KNEE,
            PoseLandmark.RIGHT_KNEE,
            PoseLandmark.LEFT_ANKLE,
            PoseLandmark.RIGHT_ANKLE,
        ]

    def get_joint_position(self, landmark, flip_x: bool = False) -> Tuple[int, int]:
        """
        Convert cvzone landmark coordinates to screen coordinates.

        Args:
            landmark: cvzone landmark list [id, x, y, z] or [x, y, z]
            flip_x: Whether to flip horizontally (for mirror effect)

        Returns:
            Tuple of (x, y) screen coordinates
        """
        # cvzone landmarks are in format: [id, x, y, z] or just [x, y, z]
        if len(landmark) == 4:
            # Format: [id, x, y, z]
            x_coord, y_coord = landmark[1], landmark[2]
        else:
            # Format: [x, y, z]
            x_coord, y_coord = landmark[0], landmark[1]

        # Normalize coordinates (cvzone gives pixel coords)
        x_norm = x_coord / WEBCAM_WIDTH
        y_norm = y_coord / WEBCAM_HEIGHT

        if flip_x:
            x = int((1 - x_norm) * self.width)
        else:
            x = int(x_norm * self.width)
        y = int(y_norm * self.height)
        return (x, y)

    def draw_robot(self, landmarks):
        """
        Draw a stick-figure robot based on detected pose landmarks.

        Args:
            landmarks: cvzone landmarks list (list of [id, x, y, z])
        """
        # Clear screen with black background
        self.screen.fill(BLACK)

        if landmarks is None or len(landmarks) == 0:
            # Show message if no pose detected
            text = self.font.render("Stand in front of camera", True, WHITE)
            text_rect = text.get_rect(center=(self.width // 2, self.height // 2))
            self.screen.blit(text, text_rect)
            return

        # Draw all connections (limbs)
        self._draw_connections(landmarks)

        # Draw joints as circles
        self._draw_joints(landmarks)

    def _draw_connections(self, landmarks):
        """Draw limb connections between joints."""
        for start_idx, end_idx, color, thickness in self.body_connections:
            # Check if landmarks exist
            if start_idx < len(landmarks) and end_idx < len(landmarks):
                start_landmark = landmarks[start_idx]
                end_landmark = landmarks[end_idx]

                # Draw the connection
                start_pos = self.get_joint_position(start_landmark, flip_x=True)
                end_pos = self.get_joint_position(end_landmark, flip_x=True)
                pygame.draw.line(self.screen, color, start_pos, end_pos, thickness)

    def _draw_joints(self, landmarks):
        """Draw circles at joint positions."""
        for joint_idx in self.joint_indices:
            if joint_idx < len(landmarks):
                landmark = landmarks[joint_idx]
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

    tracker = None
    renderer = None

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
            frame, landmarks = tracker.get_frame_and_pose()

            if frame is None:
                print("Failed to capture frame from webcam")
                break

            # Draw robot mirroring the pose
            renderer.draw_robot(landmarks)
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
        # Clean up resources if they were created
        if tracker is not None:
            tracker.release()
        if renderer is not None:
            renderer.quit()
        cv2.destroyAllWindows()
        print("Goodbye!")

    return 0


if __name__ == "__main__":
    sys.exit(main())
