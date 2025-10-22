#!/usr/bin/env python3
"""
Command-line interface for Pokémon Card Value Estimator.
"""

import argparse
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.video_processor import VideoProcessor
from src.card_detector import CardDetector
from src.card_identifier import CardIdentifier
from src.api_client import PokemonTCGAPIClient
from src.value_calculator import ValueCalculator
import config
import cv2


def process_video(video_path: str, api_key: str = None, save_cards: bool = True):
    """
    Process a video and estimate card collection value.

    Args:
        video_path: Path to the video file
        api_key: Optional Pokémon TCG API key
        save_cards: Whether to save detected card images
    """
    print("=" * 60)
    print("Pokémon Card Collection Value Estimator")
    print("=" * 60)
    print()

    # Initialize components
    print("Initializing components...")
    video_processor = VideoProcessor(video_path, config.FRAME_SKIP)
    card_detector = CardDetector()
    card_identifier = CardIdentifier()
    api_client = PokemonTCGAPIClient(api_key)
    value_calculator = ValueCalculator()

    # Open video
    print(f"Opening video: {video_path}")
    if not video_processor.open():
        print("Error: Could not open video file.")
        return

    # Extract frames
    print("\nExtracting frames from video...")
    frames = video_processor.extract_frames()
    print(f"Extracted {len(frames)} frames to process")

    # Process frames
    print("\nDetecting and analyzing cards...")
    previous_cards = []
    cards_detected_count = 0
    last_detection_frame = -config.MIN_FRAMES_BETWEEN_CARDS

    for frame_num, frame in frames:
        # Detect cards in frame
        detections = card_detector.detect_cards(frame)

        if not detections:
            continue

        # Process each detected card
        for contour, bbox in detections:
            # Skip if too soon after last detection (avoid duplicates)
            if frame_num - last_detection_frame < config.MIN_FRAMES_BETWEEN_CARDS:
                continue

            # Crop card
            card_image = card_detector.crop_card(frame, bbox)

            # Check for duplicates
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

            print(f"\n[Card {cards_detected_count}] Detected at frame {frame_num}")

            # Extract text from card
            text = card_identifier.extract_text_from_card(card_image)
            card_details = card_identifier.extract_card_details(text)

            card_name = card_details.get('name')
            print(f"  Extracted name: {card_name if card_name else 'Unknown'}")

            # Save card image if enabled
            if save_cards and card_name:
                card_filename = f"card_{cards_detected_count}_{card_name.replace(' ', '_')}.jpg"
                card_path = os.path.join(config.OUTPUT_FOLDER, card_filename)
                cv2.imwrite(card_path, card_image)

            # Search for card in API
            if card_name:
                print(f"  Searching API for: {card_name}")
                search_results = api_client.search_card_by_name(card_name, limit=5)

                if search_results:
                    # Use the first result (most likely match)
                    card_data = search_results[0]
                    card_info = api_client.get_card_info(card_data)
                    card_value = api_client.get_best_price_estimate(card_data)

                    print(f"  Found: {card_info['name']}")
                    print(f"  Set: {card_info['set_name']}")
                    print(f"  Rarity: {card_info['rarity']}")
                    print(f"  Estimated Value: ${card_value:.2f}")

                    # Add to calculator
                    value_calculator.add_card(card_info, card_value)
                else:
                    print(f"  No results found in API")
                    # Add with unknown value
                    unknown_info = {
                        'name': card_name,
                        'set_name': 'Unknown',
                        'number': 'N/A',
                        'rarity': 'Unknown'
                    }
                    value_calculator.add_card(unknown_info, 0.0)
            else:
                print(f"  Could not extract card name")

    # Close video
    video_processor.close()

    # Display results
    print("\n" + "=" * 60)
    print("COLLECTION SUMMARY")
    print("=" * 60)

    summary = value_calculator.get_summary()

    print(f"\nTotal Cards Detected: {summary['total_cards']}")
    print(f"Total Estimated Value: ${summary['total_value']:.2f}")
    print(f"Average Card Value: ${summary['average_value']:.2f}")
    print(f"Median Card Value: ${value_calculator.get_median_value():.2f}")

    # Display most valuable cards
    print("\nMost Valuable Cards:")
    print("-" * 60)
    for i, card in enumerate(summary['most_valuable'][:5], 1):
        info = card['info']
        print(f"{i}. {info['name']} - {info['set_name']}")
        print(f"   ${card['value']:.2f}")

    # Display value by set
    if summary['value_by_set']:
        print("\nValue by Set:")
        print("-" * 60)
        for set_name, value in sorted(
            summary['value_by_set'].items(),
            key=lambda x: x[1],
            reverse=True
        ):
            print(f"  {set_name}: ${value:.2f}")

    # Display value distribution
    print("\nValue Distribution:")
    print("-" * 60)
    for range_name, count in summary['value_distribution'].items():
        print(f"  {range_name}: {count} cards")

    print("\n" + "=" * 60)
    print("Processing complete!")
    if save_cards:
        print(f"Card images saved to: {config.OUTPUT_FOLDER}")


def main():
    """Main entry point for CLI."""
    parser = argparse.ArgumentParser(
        description="Estimate the value of your Pokémon card collection from a video"
    )

    parser.add_argument(
        '--video',
        '-v',
        required=True,
        help='Path to the video file'
    )

    parser.add_argument(
        '--api-key',
        '-k',
        help='Pokémon TCG API key (optional, for higher rate limits)'
    )

    parser.add_argument(
        '--no-save',
        action='store_true',
        help='Do not save detected card images'
    )

    parser.add_argument(
        '--frame-skip',
        type=int,
        default=config.FRAME_SKIP,
        help=f'Process every Nth frame (default: {config.FRAME_SKIP})'
    )

    args = parser.parse_args()

    # Validate video file
    if not os.path.exists(args.video):
        print(f"Error: Video file not found: {args.video}")
        sys.exit(1)

    # Update config if custom frame skip
    if args.frame_skip != config.FRAME_SKIP:
        config.FRAME_SKIP = args.frame_skip

    # Process video
    try:
        process_video(
            args.video,
            api_key=args.api_key,
            save_cards=not args.no_save
        )
    except KeyboardInterrupt:
        print("\n\nProcessing interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\nError during processing: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
