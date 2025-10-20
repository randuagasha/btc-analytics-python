import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import re

DATA_PATH = "data"                  
FILE_NAME = "cryptocurrency.csv"    
FILE_PATH = os.path.join(DATA_PATH, FILE_NAME)

df = pd.read_csv(FILE_PATH)
print(df.columns)

print("✅ Data berhasil dimuat!")
print(f"Total baris: {len(df)}")
print("Kolom yang tersedia:", df.columns.tolist())
print("\nContoh data:")
print(df.head())

asset_col = None
for col in df.columns:
    if 'symbol' in col.lower() or 'asset' in col.lower():
        asset_col = col
        break

if asset_col is None:
    raise ValueError("Kolom aset (symbol/asset) tidak ditemukan di dataset!")

btc_df = df[df[asset_col].str.contains("BTC", case=False, na=False)]
print(f"\n✅ Total data Bitcoin: {len(btc_df)} baris")

time_col = None
for col in df.columns:
    if 'time' in col.lower() or 'date' in col.lower():
        time_col = col
        break

if time_col:
    btc_df[time_col] = pd.to_datetime(btc_df[time_col], errors='coerce')
    btc_df = btc_df.sort_values(by=time_col)

def convert_to_number(value):
    if isinstance(value, str):
        value = value.replace('$', '').replace(',', '').strip()
        match = re.match(r'([\d\.]+)([KMBT]?)', value, re.I)
        if not match:
            return np.nan
        num, suffix = match.groups()
        num = float(num)
        multiplier = {'': 1, 'K': 1e3, 'M': 1e6, 'B': 1e9, 'T': 1e12}
        return num * multiplier.get(suffix.upper(), 1)
    return value

btc_df['price_usd'] = btc_df['price_usd'].apply(convert_to_number)

if 'vol_24h' in btc_df.columns:
    btc_df['vol_24h'] = btc_df['vol_24h'].apply(convert_to_number)

if 'market_cap' in btc_df.columns:
    btc_df['market_cap'] = btc_df['market_cap'].apply(convert_to_number)

print("\nStatistik Bitcoin:")
print(btc_df.describe())

plt.figure(figsize=(12,6))
plt.plot(btc_df[time_col], btc_df['price_usd'], label='BTC Price (USD)', color='orange')
plt.title("Bitcoin Hourly Price (USD)")
plt.xlabel("Tanggal")
plt.ylabel("Harga (USD)")
plt.legend()
plt.grid(True)
plt.tight_layout()

if 'vol_24h' in btc_df.columns:
    plt.figure(figsize=(8,5))
    sns.histplot(btc_df['vol_24h'], bins=50, color='blue', kde=True)
    plt.title("Distribusi Volume Perdagangan BTC (24h)")
    plt.xlabel("Volume (24h)")
    plt.ylabel("Frekuensi")
    plt.tight_layout()

plt.show()

OUTPUT_PATH = os.path.join(DATA_PATH, "bitcoin_only.csv")
btc_df.to_csv(OUTPUT_PATH, index=False)
print(f"\n✅ Data Bitcoin berhasil disimpan ke: {OUTPUT_PATH}")