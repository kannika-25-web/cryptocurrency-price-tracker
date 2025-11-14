import requests
import pandas as pd
import time
import os
from datetime import datetime
os.makedirs("data", exist_ok=True)
csv_file = os.path.join("data", "crypto_data_live.csv")
excel_file = os.path.join("data", "crypto_data_live.xlsx")

def get_crypto_data():
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
        'vs_currency': 'usd',
        'order': 'market_cap_desc',
        'per_page': 10,  
        'page': 1,
        'sparkline': 'false'
    }

    try:
        response = requests.get(url, params=params, timeout=20)
        response.raise_for_status()
        data = response.json()

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        crypto_data = []

        for coin in data:
            crypto_data.append({
                'Timestamp': timestamp,
                'Rank': coin.get('market_cap_rank', ''),
                'Coin Name': f"{coin.get('name', '')} ({coin.get('symbol', '').upper()})",
                'Price (USD)': coin.get('current_price', 0),
                '24h Change (%)': coin.get('price_change_percentage_24h', 0),
                'Market Cap (USD)': coin.get('market_cap', 0)
            })
        return crypto_data

    except Exception as e:
        print(f"⚠️ Error fetching data: {e}")
        return None
def save_data(crypto_data):
    df_new = pd.DataFrame(crypto_data)

    if os.path.exists(csv_file):
        df_new.to_csv(csv_file, mode='a', index=False, header=False)
    else:
        df_new.to_csv(csv_file, index=False)

    try:
        if os.path.exists(excel_file):
            df_existing = pd.read_excel(excel_file)
            df_combined = pd.concat([df_existing, df_new], ignore_index=True)
            df_combined.to_excel(excel_file, index=False)
        else:
            df_new.to_excel(excel_file, index=False)
    except PermissionError:
        print("⚠️ Excel file is open. Please close it to allow updates.")

def display_data(crypto_data):
    print("\n===================================================")
    print(f" Live Cryptocurrency Prices at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("===================================================")
    print(f"{'Rank':<6} {'Coin Name':<25} {'Price (USD)':<15} {'24h Change (%)':<15} {'Market Cap (USD)':<20}")
    print("-" * 85)

    for coin in crypto_data[:10]:
        print(f"{coin['Rank']:<6} {coin['Coin Name']:<25} "
              f"{coin['Price (USD)']:<15,.2f} {coin['24h Change (%)']:<15,.2f} "
              f"{coin['Market Cap (USD)']:<20,}")

def main():
    print("🚀 Starting Continuous Live Cryptocurrency Tracker...")
    print("Press Ctrl + C to stop.\n")

    try:
        while True:
            crypto_data = get_crypto_data()
            if crypto_data:
                os.system('cls' if os.name == 'nt' else 'clear')  # clear console
                display_data(crypto_data)
                save_data(crypto_data)
            else:
                print("⚠️ Skipping this update due to network/API issue.")
            time.sleep(60)  # Fetch data every 60 seconds

    except KeyboardInterrupt:
        print("\n🛑 Tracking stopped by user.")
        print(f"✅ All data saved to: {csv_file} and {excel_file}")

if __name__ == "__main__":
    main()
