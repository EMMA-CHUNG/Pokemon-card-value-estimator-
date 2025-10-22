# Installation Guide

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Tesseract OCR (optional, for better card name recognition)

## System Requirements

### Install Tesseract OCR (Optional but Recommended)

#### Ubuntu/Debian:
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

#### macOS:
```bash
brew install tesseract
```

#### Windows:
Download the installer from: https://github.com/UB-Mannheim/tesseract/wiki

## Installation Steps

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Pokemon-card-value-estimator-
```

### 2. Create a Virtual Environment (Recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 4. Verify Installation

```bash
python -c "import cv2; import flask; print('Installation successful!')"
```

## Configuration

### Optional: Set up Pokémon TCG API Key

For higher rate limits, you can get a free API key:

1. Visit https://dev.pokemontcg.io/
2. Create a free account
3. Copy your API key
4. Set it as an environment variable:

```bash
export POKEMON_TCG_API_KEY="your_api_key_here"
```

Or pass it when using the application (see usage instructions).

## Running the Application

### Web Interface

```bash
python app.py
```

Then open your browser to: http://localhost:5000

### Command Line Interface

```bash
python cli.py --video path/to/your/video.mp4
```

For more CLI options:
```bash
python cli.py --help
```

## Testing the Installation

You can test the individual components:

```python
# Test video processing
from src.video_processor import VideoProcessor
processor = VideoProcessor("test_video.mp4")
print("Video processor works!")

# Test API client
from src.api_client import PokemonTCGAPIClient
client = PokemonTCGAPIClient()
result = client.search_card_by_name("Charizard")
print(f"Found {len(result)} Charizard cards")
```

## Troubleshooting

### Issue: OpenCV not installing
Try: `pip install opencv-python-headless`

### Issue: Tesseract not found
Make sure tesseract is installed and in your PATH. On Linux/Mac:
```bash
which tesseract
```

### Issue: Out of memory during video processing
Try adjusting `FRAME_SKIP` in `config.py` to a higher value (e.g., 60) to process fewer frames.

### Issue: API rate limiting
Get a free API key from https://dev.pokemontcg.io/ for higher rate limits.

## Development

To contribute or modify the code:

```bash
# Install development dependencies
pip install pytest black flake8

# Run tests (if available)
pytest

# Format code
black .
```

## Docker (Optional)

Coming soon: Docker container for easy deployment.

## Support

For issues and questions:
- Check the main README.md
- Review the troubleshooting section above
- Open an issue on the repository
