import cv2
import numpy as np
from typing import List, Tuple, Optional
import config

class CardDetector:
    """
    Detects Pokémon cards in video frames using computer vision techniques.
    """

    def __init__(self,
                 min_area: int = config.MIN_CARD_AREA,
                 max_area: int = config.MAX_CARD_AREA,
                 aspect_ratio_min: float = config.CARD_ASPECT_RATIO_MIN,
                 aspect_ratio_max: float = config.CARD_ASPECT_RATIO_MAX):
        """
        Initialize the card detector.

        Args:
            min_area: Minimum area for card detection (pixels)
            max_area: Maximum area for card detection (pixels)
            aspect_ratio_min: Minimum aspect ratio for cards
            aspect_ratio_max: Maximum aspect ratio for cards
        """
        self.min_area = min_area
        self.max_area = max_area
        self.aspect_ratio_min = aspect_ratio_min
        self.aspect_ratio_max = aspect_ratio_max

    def preprocess_frame(self, frame: np.ndarray) -> np.ndarray:
        """
        Preprocess frame for better card detection.

        Args:
            frame: Input frame (BGR image)

        Returns:
            Preprocessed grayscale image
        """
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)

        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            blurred,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            11,
            2
        )

        return thresh

    def detect_cards(self, frame: np.ndarray) -> List[Tuple[np.ndarray, np.ndarray]]:
        """
        Detect cards in a frame.

        Args:
            frame: Input frame (BGR image)

        Returns:
            List of tuples containing (card_contour, bounding_box)
            where bounding_box is (x, y, w, h)
        """
        # Preprocess the frame
        processed = self.preprocess_frame(frame)

        # Find contours
        contours, _ = cv2.findContours(
            processed,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        detected_cards = []

        for contour in contours:
            # Calculate contour area
            area = cv2.contourArea(contour)

            # Filter by area
            if area < self.min_area or area > self.max_area:
                continue

            # Approximate the contour to a polygon
            peri = cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, config.CONTOUR_APPROXIMATION_EPSILON * peri, True)

            # Cards should have 4 corners (quadrilateral)
            if len(approx) == 4:
                # Get bounding rectangle
                x, y, w, h = cv2.boundingRect(approx)

                # Calculate aspect ratio
                aspect_ratio = min(w, h) / max(w, h)

                # Check if aspect ratio matches a card
                if self.aspect_ratio_min <= aspect_ratio <= self.aspect_ratio_max:
                    detected_cards.append((approx, (x, y, w, h)))

        return detected_cards

    def crop_card(self, frame: np.ndarray, bounding_box: Tuple[int, int, int, int],
                  padding: int = 10) -> np.ndarray:
        """
        Crop a card from the frame using its bounding box.

        Args:
            frame: Input frame
            bounding_box: Tuple of (x, y, width, height)
            padding: Extra padding around the card (pixels)

        Returns:
            Cropped card image
        """
        x, y, w, h = bounding_box
        height, width = frame.shape[:2]

        # Add padding while staying within frame bounds
        x1 = max(0, x - padding)
        y1 = max(0, y - padding)
        x2 = min(width, x + w + padding)
        y2 = min(height, y + h + padding)

        cropped = frame[y1:y2, x1:x2]
        return cropped

    def enhance_card_image(self, card_image: np.ndarray) -> np.ndarray:
        """
        Enhance the cropped card image for better OCR/recognition.

        Args:
            card_image: Cropped card image

        Returns:
            Enhanced card image
        """
        # Convert to grayscale if it's not already
        if len(card_image.shape) == 3:
            gray = cv2.cvtColor(card_image, cv2.COLOR_BGR2GRAY)
        else:
            gray = card_image

        # Apply contrast enhancement
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)

        # Apply bilateral filter to reduce noise while keeping edges sharp
        denoised = cv2.bilateralFilter(enhanced, 9, 75, 75)

        return denoised

    def get_card_orientation(self, contour: np.ndarray) -> float:
        """
        Get the orientation angle of the card.

        Args:
            contour: Card contour

        Returns:
            Rotation angle in degrees
        """
        rect = cv2.minAreaRect(contour)
        angle = rect[2]

        # Adjust angle based on aspect ratio
        if rect[1][0] < rect[1][1]:
            angle = angle + 90

        return angle

    def rotate_card(self, card_image: np.ndarray, angle: float) -> np.ndarray:
        """
        Rotate card to correct orientation.

        Args:
            card_image: Card image to rotate
            angle: Rotation angle in degrees

        Returns:
            Rotated card image
        """
        height, width = card_image.shape[:2]
        center = (width // 2, height // 2)

        # Get rotation matrix
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)

        # Calculate new image dimensions
        cos = np.abs(rotation_matrix[0, 0])
        sin = np.abs(rotation_matrix[0, 1])
        new_width = int((height * sin) + (width * cos))
        new_height = int((height * cos) + (width * sin))

        # Adjust rotation matrix
        rotation_matrix[0, 2] += (new_width / 2) - center[0]
        rotation_matrix[1, 2] += (new_height / 2) - center[1]

        # Perform rotation
        rotated = cv2.warpAffine(
            card_image,
            rotation_matrix,
            (new_width, new_height),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=(255, 255, 255)
        )

        return rotated

    def draw_detections(self, frame: np.ndarray,
                       detections: List[Tuple[np.ndarray, np.ndarray]]) -> np.ndarray:
        """
        Draw detection boxes on frame for visualization.

        Args:
            frame: Input frame
            detections: List of (contour, bounding_box) tuples

        Returns:
            Frame with detection boxes drawn
        """
        result = frame.copy()

        for contour, bbox in detections:
            x, y, w, h = bbox

            # Draw rectangle
            cv2.rectangle(result, (x, y), (x + w, y + h), (0, 255, 0), 2)

            # Draw contour
            cv2.drawContours(result, [contour], -1, (255, 0, 0), 2)

            # Add label
            cv2.putText(
                result,
                "Card",
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                2
            )

        return result
