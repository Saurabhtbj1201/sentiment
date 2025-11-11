# d:\My Projects\trading_sentiment_analysis\data_loader.py
import pandas as pd
import numpy as np
from datetime import datetime

class DataLoader:
    """Load and preprocess Bitcoin sentiment and Hyperliquid trader data"""
    
    def __init__(self, sentiment_path, trader_path):
        self.sentiment_path = sentiment_path
        self.trader_path = trader_path
        self.sentiment_df = None
        self.trader_df = None
    
    def load_sentiment_data(self):
        """Load and parse sentiment dataset"""
        self.sentiment_df = pd.read_csv(self.sentiment_path)
        self.sentiment_df['timestamp'] = pd.to_datetime(self.sentiment_df['timestamp'])
        self.sentiment_df['date'] = pd.to_datetime(self.sentiment_df['date'])
        print(f"Loaded {len(self.sentiment_df)} sentiment records")
        return self.sentiment_df
    
    def load_trader_data(self):
        """Load and preprocess trader data."""
        self.trader_df = pd.read_csv(self.trader_path)
        
        # Use dayfirst=True for dd-mm-yyyy format and rename to 'Timestamp'
        self.trader_df['Timestamp'] = pd.to_datetime(
            self.trader_df['Timestamp IST'], 
            dayfirst=True
        )
        print(f"Loaded {len(self.trader_df)} trader records")
        return self.trader_df
    
    def get_merged_data(self, time_window='1h'):  # Changed to lowercase 'h'
        """Merge datasets on aligned timestamps"""
        # Resample sentiment to match trader timeframes
        sentiment_resampled = self.sentiment_df.set_index('timestamp').resample(time_window).agg({
            'value': 'mean',
            'classification': lambda x: x.mode()[0] if len(x) > 0 else 'neutral'
        }).reset_index()
        
        # Merge on nearest timestamp
        self.trader_df['time_bucket'] = self.trader_df['Timestamp'].dt.floor(time_window)
        sentiment_resampled['time_bucket'] = sentiment_resampled['timestamp'].dt.floor(time_window)
        
        merged = pd.merge_asof(
            self.trader_df.sort_values('Timestamp'),
            sentiment_resampled.sort_values('timestamp'),
            left_on='Timestamp',
            right_on='timestamp',
            direction='nearest',
            tolerance=pd.Timedelta(time_window)
        )
        
        print(f"Merged dataset: {len(merged)} records")
        return merged