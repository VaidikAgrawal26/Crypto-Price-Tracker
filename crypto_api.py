import requests
import pandas as pd

def get_crypto_prices():
    """
    Fetches live cryptocurrency prices from the CoinGecko API.
    Returns a list of dictionaries containing price data.
    """
    # URL for the CoinGecko API endpoint
    # vs_currency: The target currency of market data (usd, eur, jpy, etc.)
    # ids: The ids of the coin, joined by commas (bitcoin, ethereum, etc.)
    url = "https://api.coingecko.com/api/v3/coins/markets"
    
    params = {
        "vs_currency": "usd",
        "ids": "bitcoin,ethereum,dogecoin,solana,cardano",  # Add more coins here
        "order": "market_cap_desc",
        "per_page": 10,
        "page": 1,
        "sparkline": "false"
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status() # Checks for HTTP errors (like 404 or 500)
        data = response.json()
        return data
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data: {e}")
        return []

def get_historical_data(coin_id, days=7):
    """
    Fetches historical market data for a specific coin.
    """
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"
    params = {
        "vs_currency": "usd",
        "days": days,
        "interval": "daily"
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        prices = data.get('prices', [])
        
        # Convert to DataFrame
        df = pd.DataFrame(prices, columns=['timestamp', 'price'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        df.set_index('timestamp', inplace=True)
        return df
    except Exception as e:
        print(f"Error fetching historical data for {coin_id}: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    # Test the function
    print("Fetching crypto prices...")
    prices = get_crypto_prices()
    if prices:
        # Create a DataFrame for better readability in terminal
        df = pd.DataFrame(prices)
        # Select only relevant columns
        print(df[['name', 'symbol', 'current_price', 'price_change_percentage_24h']])
        
        # Test historical data
        print("\nFetching historical data for Bitcoin...")
        hist_data = get_historical_data("bitcoin")
        print(hist_data.head())
    else:
        print("No data received.")
