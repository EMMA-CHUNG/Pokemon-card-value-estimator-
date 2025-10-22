# Usage Examples

## Command Line Interface Examples

### Basic Usage

Process a video with default settings:
```bash
python cli.py --video my_pokemon_cards.mp4
```

### With API Key

Use an API key for higher rate limits:
```bash
python cli.py --video my_pokemon_cards.mp4 --api-key YOUR_API_KEY
```

### Custom Frame Skip

Process more frames for better accuracy (slower):
```bash
python cli.py --video my_pokemon_cards.mp4 --frame-skip 15
```

Process fewer frames for faster processing:
```bash
python cli.py --video my_pokemon_cards.mp4 --frame-skip 60
```

### Don't Save Card Images

To save disk space:
```bash
python cli.py --video my_pokemon_cards.mp4 --no-save
```

## Web Interface Usage

1. Start the web server:
```bash
python app.py
```

2. Open your browser to: http://localhost:5000

3. Upload your video and optionally provide an API key

4. Wait for processing to complete

5. View your collection summary and individual card values

## Python API Examples

### Using Individual Components

#### Video Processing

```python
from src.video_processor import VideoProcessor

# Open and extract frames
processor = VideoProcessor("video.mp4", frame_skip=30)
processor.open()
frames = processor.extract_frames()
print(f"Extracted {len(frames)} frames")
processor.close()
```

#### Card Detection

```python
from src.card_detector import CardDetector
import cv2

detector = CardDetector()

# Read an image
frame = cv2.imread("frame.jpg")

# Detect cards
detections = detector.detect_cards(frame)
print(f"Found {len(detections)} cards")

# Crop first detected card
if detections:
    contour, bbox = detections[0]
    card_image = detector.crop_card(frame, bbox)
    cv2.imwrite("detected_card.jpg", card_image)
```

#### API Client

```python
from src.api_client import PokemonTCGAPIClient

client = PokemonTCGAPIClient()

# Search for a card by name
results = client.search_card_by_name("Pikachu")
print(f"Found {len(results)} Pikachu cards")

# Get the first result
if results:
    card = results[0]
    info = client.get_card_info(card)
    value = client.get_best_price_estimate(card)

    print(f"Card: {info['name']}")
    print(f"Set: {info['set_name']}")
    print(f"Value: ${value:.2f}")
```

#### Card Identifier

```python
from src.card_identifier import CardIdentifier
import cv2

identifier = CardIdentifier()

# Load card image
card_img = cv2.imread("card.jpg")

# Extract text
text = identifier.extract_text_from_card(card_img)
print(f"Extracted text: {text}")

# Get card details
details = identifier.extract_card_details(text)
print(f"Card name: {details['name']}")
print(f"HP: {details['hp']}")
```

#### Value Calculator

```python
from src.value_calculator import ValueCalculator

calc = ValueCalculator()

# Add cards
calc.add_card(
    {'name': 'Charizard', 'set_name': 'Base Set', 'rarity': 'Rare Holo'},
    150.00
)
calc.add_card(
    {'name': 'Pikachu', 'set_name': 'Base Set', 'rarity': 'Common'},
    5.00
)

# Get summary
print(f"Total value: ${calc.get_total_value():.2f}")
print(f"Average value: ${calc.get_average_card_value():.2f}")
print(f"Card count: {calc.get_card_count()}")

# Get most valuable
valuable = calc.get_most_valuable_cards(3)
for card in valuable:
    print(f"{card['info']['name']}: ${card['value']:.2f}")
```

### Complete Processing Pipeline

```python
from src.video_processor import VideoProcessor
from src.card_detector import CardDetector
from src.card_identifier import CardIdentifier
from src.api_client import PokemonTCGAPIClient
from src.value_calculator import ValueCalculator
import config

def process_collection(video_path):
    # Initialize
    processor = VideoProcessor(video_path, config.FRAME_SKIP)
    detector = CardDetector()
    identifier = CardIdentifier()
    api_client = PokemonTCGAPIClient()
    calculator = ValueCalculator()

    # Process
    with processor:
        frames = processor.extract_frames()
        previous_cards = []

        for frame_num, frame in frames:
            detections = detector.detect_cards(frame)

            for contour, bbox in detections:
                card_img = detector.crop_card(frame, bbox)

                # Check duplicates
                if identifier.is_card_duplicate(card_img, previous_cards):
                    continue

                previous_cards.append(card_img)

                # Identify
                text = identifier.extract_text_from_card(card_img)
                details = identifier.extract_card_details(text)

                if details['name']:
                    # Query API
                    results = api_client.search_card_by_name(details['name'])
                    if results:
                        card_data = results[0]
                        info = api_client.get_card_info(card_data)
                        value = api_client.get_best_price_estimate(card_data)
                        calculator.add_card(info, value)

    # Get results
    summary = calculator.get_summary()
    return summary

# Use it
summary = process_collection("my_cards.mp4")
print(f"Total value: ${summary['total_value']:.2f}")
```

## API Query Examples

### Search by Name

```python
client = PokemonTCGAPIClient()

# Exact match
cards = client.search_card_by_name("Charizard")

# Fuzzy search
cards = client.search_cards_fuzzy("Char")  # Finds Charizard, Charmeleon, etc.
```

### Search by Set and Number

```python
card = client.search_card_by_set_and_number("base1", "4")
```

### Search by HP and Type

```python
cards = client.search_by_hp_and_type("120", "Fire")
```

### Get Card Details

```python
card_data = client.get_card_by_id("base1-4")
info = client.get_card_info(card_data)
prices = client.get_card_value(card_data)

print(f"Name: {info['name']}")
print(f"Market price: ${prices['market']:.2f}")
print(f"Low: ${prices['low']:.2f}")
print(f"High: ${prices['high']:.2f}")
```

## Configuration Examples

### Custom Configuration

Create a `config_custom.py`:

```python
# Import base config
from config import *

# Override settings
FRAME_SKIP = 15  # Process more frames
MIN_CARD_AREA = 5000  # Detect smaller cards
API_REQUEST_DELAY = 0.2  # Slower API requests
```

Use it:
```python
import config_custom as config
```

### Environment Variables

```bash
export POKEMON_TCG_API_KEY="your_key"
export FRAME_SKIP=60
export MIN_CARD_AREA=8000
```

## Tips for Best Results

### Video Recording Tips

1. **Lighting**: Record in bright, even lighting
2. **Background**: Use a solid, contrasting background (white works best)
3. **Stability**: Keep the camera steady
4. **Duration**: Show each card for 1-2 seconds
5. **Angle**: Keep cards flat and perpendicular to the camera
6. **Distance**: Fill most of the frame with the card

### Processing Tips

1. **Frame Skip**: Adjust based on video quality and card movement speed
2. **API Key**: Use an API key to avoid rate limiting
3. **Duplicate Detection**: Adjust `SIMILARITY_THRESHOLD` if getting too many/few duplicates
4. **Card Size**: Adjust `MIN_CARD_AREA` and `MAX_CARD_AREA` based on your video

### Troubleshooting

**Cards not being detected:**
- Lower `MIN_CARD_AREA` in config.py
- Reduce `FRAME_SKIP` to process more frames
- Improve video lighting and contrast

**Too many duplicates:**
- Increase `SIMILARITY_THRESHOLD`
- Increase `MIN_FRAMES_BETWEEN_CARDS`

**Wrong cards identified:**
- Ensure card names are clearly visible
- Improve video quality
- Manually review results

**Slow processing:**
- Increase `FRAME_SKIP`
- Process smaller video resolution
- Use `--no-save` flag to skip saving images
