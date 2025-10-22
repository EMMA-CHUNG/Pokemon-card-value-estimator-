from typing import List, Dict, Optional
import numpy as np

class ValueCalculator:
    """
    Calculates the total value of a Pokémon card collection.
    """

    def __init__(self):
        """Initialize the value calculator."""
        self.detected_cards = []
        self.total_value = 0.0

    def add_card(self, card_info: Dict, card_value: float):
        """
        Add a card to the collection.

        Args:
            card_info: Dictionary containing card information
            card_value: Estimated value of the card
        """
        card_entry = {
            'info': card_info,
            'value': card_value
        }

        self.detected_cards.append(card_entry)
        self.total_value += card_value

    def get_total_value(self) -> float:
        """
        Get the total estimated value of the collection.

        Returns:
            Total value in USD
        """
        return self.total_value

    def get_card_count(self) -> int:
        """
        Get the number of cards in the collection.

        Returns:
            Number of cards
        """
        return len(self.detected_cards)

    def get_average_card_value(self) -> float:
        """
        Get the average value per card.

        Returns:
            Average card value in USD
        """
        if not self.detected_cards:
            return 0.0

        return self.total_value / len(self.detected_cards)

    def get_most_valuable_cards(self, limit: int = 10) -> List[Dict]:
        """
        Get the most valuable cards in the collection.

        Args:
            limit: Maximum number of cards to return

        Returns:
            List of card entries sorted by value (descending)
        """
        sorted_cards = sorted(
            self.detected_cards,
            key=lambda x: x['value'],
            reverse=True
        )

        return sorted_cards[:limit]

    def get_cards_by_set(self) -> Dict[str, List[Dict]]:
        """
        Group cards by set.

        Returns:
            Dictionary mapping set names to lists of cards
        """
        sets = {}

        for card in self.detected_cards:
            set_name = card['info'].get('set_name', 'Unknown')

            if set_name not in sets:
                sets[set_name] = []

            sets[set_name].append(card)

        return sets

    def get_value_by_set(self) -> Dict[str, float]:
        """
        Calculate total value grouped by set.

        Returns:
            Dictionary mapping set names to total values
        """
        cards_by_set = self.get_cards_by_set()

        value_by_set = {}
        for set_name, cards in cards_by_set.items():
            value_by_set[set_name] = sum(card['value'] for card in cards)

        return value_by_set

    def get_value_distribution(self) -> Dict[str, int]:
        """
        Get distribution of card values in ranges.

        Returns:
            Dictionary with value ranges and counts
        """
        ranges = {
            '$0-1': 0,
            '$1-5': 0,
            '$5-10': 0,
            '$10-25': 0,
            '$25-50': 0,
            '$50-100': 0,
            '$100+': 0
        }

        for card in self.detected_cards:
            value = card['value']

            if value < 1:
                ranges['$0-1'] += 1
            elif value < 5:
                ranges['$1-5'] += 1
            elif value < 10:
                ranges['$5-10'] += 1
            elif value < 25:
                ranges['$10-25'] += 1
            elif value < 50:
                ranges['$25-50'] += 1
            elif value < 100:
                ranges['$50-100'] += 1
            else:
                ranges['$100+'] += 1

        return ranges

    def get_summary(self) -> Dict:
        """
        Get a comprehensive summary of the collection.

        Returns:
            Dictionary with collection statistics
        """
        summary = {
            'total_cards': self.get_card_count(),
            'total_value': self.get_total_value(),
            'average_value': self.get_average_card_value(),
            'most_valuable': self.get_most_valuable_cards(5),
            'value_by_set': self.get_value_by_set(),
            'value_distribution': self.get_value_distribution()
        }

        return summary

    def export_to_dict(self) -> Dict:
        """
        Export all collected data as a dictionary.

        Returns:
            Dictionary with all card data
        """
        return {
            'cards': self.detected_cards,
            'summary': self.get_summary()
        }

    def export_to_csv_format(self) -> List[List[str]]:
        """
        Export cards in CSV format.

        Returns:
            List of rows (each row is a list of values)
        """
        rows = [
            ['Card Name', 'Set', 'Card Number', 'Rarity', 'Estimated Value']
        ]

        for card in self.detected_cards:
            info = card['info']
            rows.append([
                info.get('name', 'Unknown'),
                info.get('set_name', 'Unknown'),
                info.get('number', 'N/A'),
                info.get('rarity', 'Unknown'),
                f"${card['value']:.2f}"
            ])

        # Add summary row
        rows.append([])
        rows.append(['TOTAL', '', '', '', f"${self.total_value:.2f}"])

        return rows

    def clear(self):
        """Clear all collected data."""
        self.detected_cards = []
        self.total_value = 0.0

    def remove_card(self, index: int) -> bool:
        """
        Remove a card from the collection by index.

        Args:
            index: Index of the card to remove

        Returns:
            True if successful, False otherwise
        """
        if 0 <= index < len(self.detected_cards):
            removed_card = self.detected_cards.pop(index)
            self.total_value -= removed_card['value']
            return True

        return False

    def get_cards_above_value(self, min_value: float) -> List[Dict]:
        """
        Get all cards with value above a threshold.

        Args:
            min_value: Minimum value threshold

        Returns:
            List of cards above the threshold
        """
        return [card for card in self.detected_cards if card['value'] >= min_value]

    def get_median_value(self) -> float:
        """
        Get the median card value.

        Returns:
            Median value in USD
        """
        if not self.detected_cards:
            return 0.0

        values = sorted([card['value'] for card in self.detected_cards])
        n = len(values)

        if n % 2 == 0:
            return (values[n // 2 - 1] + values[n // 2]) / 2
        else:
            return values[n // 2]
