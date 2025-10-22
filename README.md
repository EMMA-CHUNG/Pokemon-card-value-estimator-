# Pokémon Card Collection Value Estimator

An automated tool that estimates the total value of your Pokémon card collection from a video recording.

## Features

- **Video Processing**: Automatically extracts and processes frames from your video
- **Card Detection**: Uses computer vision to detect and crop individual cards
- **Value Estimation**: Integrates with Pokémon TCG API to fetch real-time market prices
- **Duplicate Handling**: Avoids counting the same card multiple times
- **Total Calculation**: Calculates and displays the total estimated value

## Architecture

```
Video Input → Frame Extraction → Card Detection → Card Cropping →
Card Recognition → API Query → Value Retrieval → Total Calculation → Display
```

## Technology Stack

- **Python 3.8+**: Core programming language
- **OpenCV**: Video processing and card detection
- **Pokémon TCG API**: Card identification and pricing data
- **Flask**: Web interface
- **NumPy**: Image array manipulation

## Installation

```bash
pip install -r requirements.txt
```

## API Configuration

This app uses the free Pokémon TCG API (https://pokemontcg.io/).

For better rate limits, you can optionally:
1. Create a free account at https://dev.pokemontcg.io/
2. Get your API key
3. Set it in `config.py` or as an environment variable:
   ```bash
   export POKEMON_TCG_API_KEY=your_api_key_here
   ```

## Usage

### Web Interface

```bash
python app.py
```

Then open your browser to `http://localhost:5000`

### Command Line

```bash
python cli.py --video path/to/your/video.mp4
```

## Project Structure

```
.
├── app.py                 # Flask web application
├── cli.py                 # Command-line interface
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── src/
│   ├── video_processor.py    # Video frame extraction
│   ├── card_detector.py      # Card detection using CV
│   ├── card_identifier.py    # Card identification
│   ├── api_client.py         # Pokémon TCG API client
│   └── value_calculator.py   # Value calculation logic
├── static/                # Static files (CSS, JS)
├── templates/             # HTML templates
└── uploads/              # Temporary video uploads
```

## How It Works

1. **Upload Video**: User uploads a video showing their Pokémon cards one by one
2. **Frame Extraction**: System extracts frames at regular intervals
3. **Card Detection**: OpenCV detects rectangular card shapes in each frame
4. **Card Cropping**: Detected cards are cropped and preprocessed
5. **Card Identification**: OCR extracts card name and set information
6. **API Query**: Queries Pokémon TCG API for card details and pricing
7. **Value Calculation**: Calculates total value, handling duplicates
8. **Results Display**: Shows detected cards and total collection value

## Tips for Best Results

- **Good Lighting**: Ensure cards are well-lit in the video
- **Steady Camera**: Hold the camera steady or use a tripod
- **Clear Background**: Use a contrasting background (e.g., white surface)
- **One Card at a Time**: Show each card clearly for 1-2 seconds
- **Card Orientation**: Hold cards straight and flat

## Limitations

- Pricing is estimated based on market data and may not reflect exact sale values
- Card condition is assumed to be Near Mint unless otherwise specified
- Very damaged or obscured cards may not be detected
- Requires internet connection for API access

## License

See LICENSE file for details.
