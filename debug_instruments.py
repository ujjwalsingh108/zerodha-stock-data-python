"""Debug script to check available instruments"""
from auth import get_authenticated_kite
import pandas as pd

kite = get_authenticated_kite()

print("\nFetching NSE instruments...")
instruments = kite.instruments("NSE")
df = pd.DataFrame(instruments)

print(f"\nTotal instruments: {len(df)}")
print(f"\nColumns: {df.columns.tolist()}")
print(f"\nFirst 10 instruments:")
print(df.head(10)[['tradingsymbol', 'name', 'instrument_type', 'segment', 'exchange']].to_string())

print(f"\n\nUnique instrument types: {df['instrument_type'].unique()}")
print(f"\nUnique segments: {df['segment'].unique()}")

# Filter for EQ segment
eq_df = df[df['segment'] == 'NSE']
print(f"\n\nNSE segment instruments: {len(eq_df)}")
print(eq_df.head(10)[['tradingsymbol', 'name', 'instrument_type', 'segment']].to_string())
