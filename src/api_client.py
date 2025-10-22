import requests
import time
from typing import Optional, Dict, List
import config

class PokemonTCGAPIClient:
    """
    Client for interacting with the Pokémon TCG API.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the API client.

        Args:
            api_key: Optional API key for higher rate limits
        """
        self.base_url = config.POKEMON_TCG_API_BASE_URL
        self.api_key = api_key or config.POKEMON_TCG_API_KEY
        self.session = requests.Session()

        if self.api_key:
            self.session.headers.update({'X-Api-Key': self.api_key})

    def _make_request(self, endpoint: str, params: Optional[Dict] = None,
                     retry_count: int = 0) -> Optional[Dict]:
        """
        Make a request to the API with error handling and retries.

        Args:
            endpoint: API endpoint (e.g., '/cards')
            params: Query parameters
            retry_count: Current retry attempt

        Returns:
            JSON response or None if failed
        """
        url = f"{self.base_url}{endpoint}"

        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()

            # Rate limiting delay
            time.sleep(config.API_REQUEST_DELAY)

            return response.json()

        except requests.exceptions.RequestException as e:
            print(f"API request error: {e}")

            if retry_count < config.MAX_RETRIES:
                print(f"Retrying... (attempt {retry_count + 1}/{config.MAX_RETRIES})")
                time.sleep(1 * (retry_count + 1))  # Exponential backoff
                return self._make_request(endpoint, params, retry_count + 1)

            return None

    def search_card_by_name(self, card_name: str, limit: int = 10) -> List[Dict]:
        """
        Search for cards by name.

        Args:
            card_name: Name of the card to search for
            limit: Maximum number of results

        Returns:
            List of card data dictionaries
        """
        if not card_name:
            return []

        # Clean up the card name
        cleaned_name = card_name.strip()

        params = {
            'q': f'name:"{cleaned_name}"',
            'pageSize': limit
        }

        response = self._make_request('/cards', params)

        if response and 'data' in response:
            return response['data']

        return []

    def get_card_by_id(self, card_id: str) -> Optional[Dict]:
        """
        Get a specific card by its ID.

        Args:
            card_id: Pokémon TCG API card ID

        Returns:
            Card data dictionary or None
        """
        response = self._make_request(f'/cards/{card_id}')

        if response and 'data' in response:
            return response['data']

        return None

    def search_card_by_set_and_number(self, set_code: str,
                                     card_number: str) -> Optional[Dict]:
        """
        Search for a card by set code and card number.

        Args:
            set_code: Set code (e.g., 'base1', 'xy1')
            card_number: Card number within the set

        Returns:
            Card data dictionary or None
        """
        params = {
            'q': f'set.id:{set_code} number:{card_number}'
        }

        response = self._make_request('/cards', params)

        if response and 'data' in response and len(response['data']) > 0:
            return response['data'][0]

        return None

    def get_card_value(self, card_data: Dict) -> Dict[str, float]:
        """
        Extract pricing information from card data.

        Args:
            card_data: Card data from API

        Returns:
            Dictionary with pricing info (market prices in USD)
        """
        prices = {
            'low': 0.0,
            'mid': 0.0,
            'high': 0.0,
            'market': 0.0
        }

        if not card_data:
            return prices

        # Check for TCGPlayer prices (most common)
        if 'tcgplayer' in card_data and 'prices' in card_data['tcgplayer']:
            tcg_prices = card_data['tcgplayer']['prices']

            # Cards can have different variants (normal, holofoil, reverseHolofoil, etc.)
            # We'll try to get the most relevant price
            price_variants = ['holofoil', 'normal', 'reverseHolofoil', '1stEditionHolofoil', 'unlimitedHolofoil']

            for variant in price_variants:
                if variant in tcg_prices:
                    variant_prices = tcg_prices[variant]

                    if 'low' in variant_prices:
                        prices['low'] = float(variant_prices['low'] or 0)
                    if 'mid' in variant_prices:
                        prices['mid'] = float(variant_prices['mid'] or 0)
                    if 'high' in variant_prices:
                        prices['high'] = float(variant_prices['high'] or 0)
                    if 'market' in variant_prices:
                        prices['market'] = float(variant_prices['market'] or 0)

                    break  # Use first available variant

        # Fallback to cardmarket prices if available
        elif 'cardmarket' in card_data and 'prices' in card_data['cardmarket']:
            cm_prices = card_data['cardmarket']['prices']

            if 'averageSellPrice' in cm_prices:
                prices['market'] = float(cm_prices['averageSellPrice'] or 0)
            if 'lowPrice' in cm_prices:
                prices['low'] = float(cm_prices['lowPrice'] or 0)

        return prices

    def get_card_info(self, card_data: Dict) -> Dict:
        """
        Extract relevant card information.

        Args:
            card_data: Card data from API

        Returns:
            Dictionary with card info
        """
        if not card_data:
            return {}

        info = {
            'id': card_data.get('id', ''),
            'name': card_data.get('name', 'Unknown'),
            'set_name': card_data.get('set', {}).get('name', 'Unknown'),
            'set_code': card_data.get('set', {}).get('id', ''),
            'number': card_data.get('number', ''),
            'rarity': card_data.get('rarity', 'Unknown'),
            'artist': card_data.get('artist', 'Unknown'),
            'image_url': card_data.get('images', {}).get('small', ''),
            'hp': card_data.get('hp', 'N/A'),
            'types': card_data.get('types', []),
        }

        return info

    def search_cards_fuzzy(self, search_term: str, limit: int = 10) -> List[Dict]:
        """
        Fuzzy search for cards (allows partial matches).

        Args:
            search_term: Term to search for
            limit: Maximum number of results

        Returns:
            List of card data dictionaries
        """
        if not search_term:
            return []

        params = {
            'q': f'name:{search_term}*',  # Wildcard search
            'pageSize': limit
        }

        response = self._make_request('/cards', params)

        if response and 'data' in response:
            return response['data']

        return []

    def get_all_sets(self) -> List[Dict]:
        """
        Get all available sets.

        Returns:
            List of set data dictionaries
        """
        response = self._make_request('/sets')

        if response and 'data' in response:
            return response['data']

        return []

    def search_by_hp_and_type(self, hp: str, card_type: str, limit: int = 10) -> List[Dict]:
        """
        Search for cards by HP and type.

        Args:
            hp: HP value
            card_type: Pokémon type
            limit: Maximum results

        Returns:
            List of card data dictionaries
        """
        params = {
            'q': f'hp:{hp} types:{card_type}',
            'pageSize': limit
        }

        response = self._make_request('/cards', params)

        if response and 'data' in response:
            return response['data']

        return []

    def get_best_price_estimate(self, card_data: Dict) -> float:
        """
        Get the best available price estimate for a card.

        Args:
            card_data: Card data from API

        Returns:
            Best estimated price in USD
        """
        prices = self.get_card_value(card_data)

        # Prefer market price, then mid, then average of low and high
        if prices['market'] > 0:
            return prices['market']
        elif prices['mid'] > 0:
            return prices['mid']
        elif prices['low'] > 0 and prices['high'] > 0:
            return (prices['low'] + prices['high']) / 2
        elif prices['low'] > 0:
            return prices['low']
        elif prices['high'] > 0:
            return prices['high']

        return 0.0
