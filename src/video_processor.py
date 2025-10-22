import cv2
import os
from typing import List, Tuple
import numpy as np

class VideoProcessor:
    """
    Handles video file processing and frame extraction.
    """

    def __init__(self, video_path: str, frame_skip: int = 30):
        """
        Initialize the video processor.

        Args:
            video_path: Path to the video file
            frame_skip: Process every Nth frame (default: 30 = ~1 second at 30fps)
        """
        self.video_path = video_path
        self.frame_skip = frame_skip
        self.video = None
        self.fps = 0
        self.total_frames = 0
        self.width = 0
        self.height = 0

    def open(self) -> bool:
        """
        Open the video file and read metadata.

        Returns:
            True if successful, False otherwise
        """
        if not os.path.exists(self.video_path):
            print(f"Error: Video file not found at {self.video_path}")
            return False

        self.video = cv2.VideoCapture(self.video_path)

        if not self.video.isOpened():
            print(f"Error: Could not open video file {self.video_path}")
            return False

        self.fps = int(self.video.get(cv2.CAP_PROP_FPS))
        self.total_frames = int(self.video.get(cv2.CAP_PROP_FRAME_COUNT))
        self.width = int(self.video.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.video.get(cv2.CAP_PROP_FRAME_HEIGHT))

        print(f"Video loaded: {self.width}x{self.height}, {self.fps} fps, {self.total_frames} frames")
        return True

    def extract_frames(self) -> List[Tuple[int, np.ndarray]]:
        """
        Extract frames from the video at regular intervals.

        Returns:
            List of tuples containing (frame_number, frame_image)
        """
        if self.video is None:
            if not self.open():
                return []

        frames = []
        frame_count = 0

        while True:
            ret, frame = self.video.read()

            if not ret:
                break

            # Only process every Nth frame
            if frame_count % self.frame_skip == 0:
                frames.append((frame_count, frame))

            frame_count += 1

            # Progress indicator
            if frame_count % 100 == 0:
                progress = (frame_count / self.total_frames) * 100
                print(f"Progress: {progress:.1f}% ({frame_count}/{self.total_frames} frames)", end='\r')

        print(f"\nExtracted {len(frames)} frames from {self.total_frames} total frames")
        return frames

    def get_frame_at(self, frame_number: int) -> np.ndarray:
        """
        Get a specific frame from the video.

        Args:
            frame_number: The frame number to retrieve

        Returns:
            The frame as a numpy array, or None if failed
        """
        if self.video is None:
            if not self.open():
                return None

        self.video.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        ret, frame = self.video.read()

        return frame if ret else None

    def close(self):
        """Release the video file."""
        if self.video is not None:
            self.video.release()
            self.video = None

    def __enter__(self):
        """Context manager entry."""
        self.open()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()

    @staticmethod
    def save_frame(frame: np.ndarray, output_path: str) -> bool:
        """
        Save a frame to disk.

        Args:
            frame: The frame to save
            output_path: Path where to save the frame

        Returns:
            True if successful, False otherwise
        """
        try:
            cv2.imwrite(output_path, frame)
            return True
        except Exception as e:
            print(f"Error saving frame: {e}")
            return False
