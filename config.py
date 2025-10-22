import os

# API Configuration
POKEMON_TCG_API_BASE_URL = "https://api.pokemontcg.io/v2"
POKEMON_TCG_API_KEY = os.environ.get("POKEMON_TCG_API_KEY", "")

# Video Processing Settings
FRAME_SKIP = 30  # Process every Nth frame (30 frames = ~1 second at 30fps)
MIN_CARD_AREA = 10000  # Minimum pixel area for card detection
MAX_CARD_AREA = 500000  # Maximum pixel area for card detection

# Card Detection Settings
CARD_ASPECT_RATIO_MIN = 0.6  # Pokémon cards are typically 2.5:3.5 (≈0.71)
CARD_ASPECT_RATIO_MAX = 0.8
CONTOUR_APPROXIMATION_EPSILON = 0.02

# Duplicate Detection Settings
SIMILARITY_THRESHOLD = 0.85  # Threshold for considering two cards as duplicates (0-1)
MIN_FRAMES_BETWEEN_CARDS = 15  # Minimum frames between detecting new cards

# API Rate Limiting
API_REQUEST_DELAY = 0.1  # Delay between API requests (seconds)
MAX_RETRIES = 3

# File Upload Settings
UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv'}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500MB

# Output Settings
OUTPUT_FOLDER = "output"
SAVE_DETECTED_CARDS = True  # Save cropped card images

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
