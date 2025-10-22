#!/usr/bin/env python3
"""
Flask web application for Pokémon Card Value Estimator.
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import sys
from pathlib import Path
from werkzeug.utils import secure_filename
import threading
import time

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.video_processor import VideoProcessor
from src.card_detector import CardDetector
from src.card_identifier import CardIdentifier
from src.api_client import PokemonTCGAPIClient
from src.value_calculator import ValueCalculator
import config
import cv2

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = config.UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = config.MAX_FILE_SIZE

# Global state for processing
processing_state = {
    'status': 'idle',  # idle, processing, completed, error
    'progress': 0,
    'current_card': 0,
    'total_frames': 0,
    'result': None,
    'error': None
}


def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in config.ALLOWED_EXTENSIONS


def process_video_async(video_path, api_key=None):
    """
    Process video in a background thread.

    Args:
        video_path: Path to the video file
        api_key: Optional API key
    """
    global processing_state

    try:
        processing_state['status'] = 'processing'
        processing_state['progress'] = 0
        processing_state['current_card'] = 0
        processing_state['error'] = None

        # Initialize components
        video_processor = VideoProcessor(video_path, config.FRAME_SKIP)
        card_detector = CardDetector()
        card_identifier = CardIdentifier()
        api_client = PokemonTCGAPIClient(api_key)
        value_calculator = ValueCalculator()

        # Open video
        if not video_processor.open():
            raise Exception("Could not open video file")

        # Extract frames
        frames = video_processor.extract_frames()
        processing_state['total_frames'] = len(frames)

        # Process frames
        previous_cards = []
        cards_detected_count = 0
        last_detection_frame = -config.MIN_FRAMES_BETWEEN_CARDS

        for idx, (frame_num, frame) in enumerate(frames):
            # Update progress
            processing_state['progress'] = int((idx / len(frames)) * 100)

            # Detect cards
            detections = card_detector.detect_cards(frame)

            if not detections:
                continue

            # Process each detection
            for contour, bbox in detections:
                if frame_num - last_detection_frame < config.MIN_FRAMES_BETWEEN_CARDS:
                    continue

                card_image = card_detector.crop_card(frame, bbox)

                if card_identifier.is_card_duplicate(
                    card_image,
                    previous_cards,
                    config.SIMILARITY_THRESHOLD
                ):
                    continue

                # New card detected
                cards_detected_count += 1
                previous_cards.append(card_image)
                last_detection_frame = frame_num
                processing_state['current_card'] = cards_detected_count

                # Extract card details
                text = card_identifier.extract_text_from_card(card_image)
                card_details = card_identifier.extract_card_details(text)
                card_name = card_details.get('name')

                # Save card image
                if card_name and config.SAVE_DETECTED_CARDS:
                    card_filename = f"card_{cards_detected_count}_{card_name.replace(' ', '_')}.jpg"
                    card_path = os.path.join(config.OUTPUT_FOLDER, card_filename)
                    cv2.imwrite(card_path, card_image)

                # Query API
                if card_name:
                    search_results = api_client.search_card_by_name(card_name, limit=5)

                    if search_results:
                        card_data = search_results[0]
                        card_info = api_client.get_card_info(card_data)
                        card_value = api_client.get_best_price_estimate(card_data)
                        value_calculator.add_card(card_info, card_value)
                    else:
                        # Unknown card
                        unknown_info = {
                            'name': card_name,
                            'set_name': 'Unknown',
                            'number': 'N/A',
                            'rarity': 'Unknown'
                        }
                        value_calculator.add_card(unknown_info, 0.0)

        # Close video
        video_processor.close()

        # Store results
        processing_state['status'] = 'completed'
        processing_state['progress'] = 100
        processing_state['result'] = value_calculator.export_to_dict()

    except Exception as e:
        processing_state['status'] = 'error'
        processing_state['error'] = str(e)
        print(f"Error processing video: {e}")
        import traceback
        traceback.print_exc()


@app.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_video():
    """Handle video upload."""
    global processing_state

    # Check if a file was uploaded
    if 'video' not in request.files:
        return jsonify({'error': 'No video file provided'}), 400

    file = request.files['video']

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Allowed types: ' + ', '.join(config.ALLOWED_EXTENSIONS)}), 400

    # Save the file
    filename = secure_filename(file.filename)
    video_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(video_path)

    # Get API key if provided
    api_key = request.form.get('api_key', '')

    # Start processing in background thread
    processing_thread = threading.Thread(
        target=process_video_async,
        args=(video_path, api_key if api_key else None)
    )
    processing_thread.daemon = True
    processing_thread.start()

    return jsonify({'success': True, 'message': 'Video uploaded and processing started'})


@app.route('/status')
def get_status():
    """Get current processing status."""
    return jsonify(processing_state)


@app.route('/results')
def get_results():
    """Get processing results."""
    if processing_state['status'] == 'completed':
        return jsonify(processing_state['result'])
    else:
        return jsonify({'error': 'Processing not completed'}), 400


@app.route('/reset')
def reset():
    """Reset the application state."""
    global processing_state
    processing_state = {
        'status': 'idle',
        'progress': 0,
        'current_card': 0,
        'total_frames': 0,
        'result': None,
        'error': None
    }
    return jsonify({'success': True})


@app.route('/output/<path:filename>')
def serve_output(filename):
    """Serve files from the output directory."""
    return send_from_directory(config.OUTPUT_FOLDER, filename)


if __name__ == '__main__':
    print("Starting Pokémon Card Value Estimator Web App...")
    print("Open your browser to: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
