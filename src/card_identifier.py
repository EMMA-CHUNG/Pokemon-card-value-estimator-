import cv2
import numpy as np
from typing import Optional, Dict, List
import re

try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False
    print("Warning: pytesseract not available. OCR functionality will be limited.")

class CardIdentifier:
    """
    Identifies Pokémon cards using OCR and image processing.
    """

    def __init__(self):
        """Initialize the card identifier."""
        self.tesseract_available = TESSERACT_AVAILABLE

    def extract_text_from_card(self, card_image: np.ndarray) -> str:
        """
        Extract text from a card image using OCR.

        Args:
            card_image: Card image (BGR or grayscale)

        Returns:
            Extracted text as a string
        """
        if not self.tesseract_available:
            return ""

        try:
            # Preprocess image for better OCR
            processed = self._preprocess_for_ocr(card_image)

            # Perform OCR
            text = pytesseract.image_to_string(
                processed,
                config='--psm 6'  # Assume uniform block of text
            )

            return text.strip()
        except Exception as e:
            print(f"OCR error: {e}")
            return ""

    def _preprocess_for_ocr(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image for better OCR results.

        Args:
            image: Input image

        Returns:
            Preprocessed image
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image

        # Resize for better OCR (height ~1000 pixels)
        height, width = gray.shape
        if height < 1000:
            scale = 1000 / height
            new_width = int(width * scale)
            gray = cv2.resize(gray, (new_width, 1000), interpolation=cv2.INTER_CUBIC)

        # Apply bilateral filter
        filtered = cv2.bilateralFilter(gray, 9, 75, 75)

        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            filtered,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            11,
            2
        )

        return thresh

    def extract_card_name(self, text: str) -> Optional[str]:
        """
        Extract the card name from OCR text.

        Args:
            text: OCR extracted text

        Returns:
            Card name or None if not found
        """
        if not text:
            return None

        lines = text.split('\n')

        # The card name is usually one of the first prominent lines
        # Filter out short lines and common card text
        for line in lines[:5]:  # Check first 5 lines
            line = line.strip()

            # Skip empty lines or very short text
            if len(line) < 3:
                continue

            # Skip common card terms
            skip_terms = ['hp', 'basic', 'stage', 'evolves', 'pokémon', 'pokemon']
            if any(term in line.lower() for term in skip_terms):
                continue

            # Clean up the line
            cleaned = re.sub(r'[^a-zA-Z\s\'-]', '', line)

            if len(cleaned) >= 3:
                return cleaned.strip()

        return None

    def extract_card_details(self, text: str) -> Dict[str, str]:
        """
        Extract various details from the card text.

        Args:
            text: OCR extracted text

        Returns:
            Dictionary with extracted details
        """
        details = {
            'name': None,
            'hp': None,
            'type': None,
            'set_number': None,
            'rarity': None
        }

        if not text:
            return details

        # Extract card name
        details['name'] = self.extract_card_name(text)

        # Extract HP
        hp_match = re.search(r'HP\s*(\d+)', text, re.IGNORECASE)
        if hp_match:
            details['hp'] = hp_match.group(1)

        # Extract set number (usually at bottom, format like "25/102")
        set_match = re.search(r'(\d+)/(\d+)', text)
        if set_match:
            details['set_number'] = set_match.group(0)

        # Extract Pokémon type
        types = ['grass', 'fire', 'water', 'lightning', 'psychic',
                'fighting', 'darkness', 'metal', 'fairy', 'dragon', 'colorless']
        for poke_type in types:
            if poke_type in text.lower():
                details['type'] = poke_type.capitalize()
                break

        return details

    def get_top_card_region(self, card_image: np.ndarray,
                           top_percent: float = 0.25) -> np.ndarray:
        """
        Get the top portion of the card where the name usually is.

        Args:
            card_image: Full card image
            top_percent: Percentage of card height to extract (0-1)

        Returns:
            Top region of card
        """
        height = card_image.shape[0]
        top_height = int(height * top_percent)
        return card_image[:top_height, :]

    def compute_image_hash(self, image: np.ndarray, hash_size: int = 8) -> str:
        """
        Compute a perceptual hash of the image for duplicate detection.

        Args:
            image: Input image
            hash_size: Size of the hash

        Returns:
            Hash string
        """
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image

        # Resize to hash_size x hash_size
        resized = cv2.resize(gray, (hash_size, hash_size), interpolation=cv2.INTER_AREA)

        # Compute mean
        avg = resized.mean()

        # Create hash based on whether pixels are above or below mean
        hash_str = ''.join('1' if pixel > avg else '0' for pixel in resized.flatten())

        return hash_str

    def calculate_hash_similarity(self, hash1: str, hash2: str) -> float:
        """
        Calculate similarity between two hashes (Hamming distance).

        Args:
            hash1: First hash string
            hash2: Second hash string

        Returns:
            Similarity score (0-1, where 1 is identical)
        """
        if len(hash1) != len(hash2):
            return 0.0

        # Count matching bits
        matches = sum(c1 == c2 for c1, c2 in zip(hash1, hash2))

        # Return similarity ratio
        return matches / len(hash1)

    def is_card_duplicate(self, card_image: np.ndarray,
                         previous_cards: List[np.ndarray],
                         threshold: float = 0.85) -> bool:
        """
        Check if a card is a duplicate of previously detected cards.

        Args:
            card_image: Card image to check
            previous_cards: List of previously detected card images
            threshold: Similarity threshold (0-1)

        Returns:
            True if duplicate, False otherwise
        """
        if not previous_cards:
            return False

        current_hash = self.compute_image_hash(card_image)

        for prev_card in previous_cards:
            prev_hash = self.compute_image_hash(prev_card)
            similarity = self.calculate_hash_similarity(current_hash, prev_hash)

            if similarity >= threshold:
                return True

        return False

    def extract_set_info(self, text: str) -> Optional[Dict[str, str]]:
        """
        Extract set information from card text.

        Args:
            text: OCR text from card

        Returns:
            Dictionary with set info or None
        """
        set_info = {}

        # Look for set numbers (e.g., "25/102")
        set_match = re.search(r'(\d+)/(\d+)', text)
        if set_match:
            set_info['card_number'] = set_match.group(1)
            set_info['total_in_set'] = set_match.group(2)

        # Look for set symbols/codes (usually 2-4 uppercase letters)
        code_match = re.search(r'\b([A-Z]{2,4})\b', text)
        if code_match:
            set_info['set_code'] = code_match.group(1)

        return set_info if set_info else None
