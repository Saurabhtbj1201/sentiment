# d:\My Projects\trading_sentiment_analysis\feature_engineering.py
import pandas as pd
import numpy as np

class FeatureEngineer:
    """Extract features from trader and sentiment data"""
    
    def __init__(self, merged_df):
        self.df = merged_df.copy()
    
    def create_trader_features(self):
        """Generate trader performance metrics"""
        self.df['win_trade'] = (self.df['Closed PnL'] > 0).astype(int)
        self.df['loss_trade'] = (self.df['Closed PnL'] < 0).astype(int)
        
        # Per account aggregations
        trader_stats = self.df.groupby('Account').agg({
            'Closed PnL': ['sum', 'mean', 'std', 'count'],
            'win_trade': 'sum',
            'loss_trade': 'sum',
            'Size USD': ['sum', 'mean']
        }).reset_index()
        
        trader_stats.columns = ['_'.join(col).strip('_') for col in trader_stats.columns]
        trader_stats['win_rate'] = trader_stats['win_trade_sum'] / (trader_stats['win_trade_sum'] + trader_stats['loss_trade_sum'])
        trader_stats['avg_trade_size'] = trader_stats['Size USD_mean']
        trader_stats['total_volume'] = trader_stats['Size USD_sum']
        
        self.df = self.df.merge(trader_stats, on='Account', how='left')
        return self.df
    
    def create_sentiment_features(self):
        """Encode sentiment classifications"""
        sentiment_map = {'positive': 1, 'neutral': 0, 'negative': -1, 'bullish': 1, 'bearish': -1}
        self.df['sentiment_score'] = self.df['classification'].map(sentiment_map).fillna(0)
        
        # Rolling sentiment metrics
        self.df = self.df.sort_values('Timestamp')
        self.df['sentiment_ma_7'] = self.df.groupby('Account')['sentiment_score'].transform(lambda x: x.rolling(7, min_periods=1).mean())
        self.df['sentiment_volatility'] = self.df.groupby('Account')['sentiment_score'].transform(lambda x: x.rolling(7, min_periods=1).std())
        
        return self.df
    
    def create_interaction_features(self):
        """Create features combining trader behavior and sentiment"""
        self.df['trade_with_sentiment'] = (
            ((self.df['Side'] == 'buy') & (self.df['sentiment_score'] > 0)) |
            ((self.df['Side'] == 'sell') & (self.df['sentiment_score'] < 0))
        ).astype(int)
        
        self.df['trade_against_sentiment'] = (
            ((self.df['Side'] == 'buy') & (self.df['sentiment_score'] < 0)) |
            ((self.df['Side'] == 'sell') & (self.df['sentiment_score'] > 0))
        ).astype(int)
        
        return self.df
    
    def get_features(self):
        """Execute all feature engineering steps"""
        self.create_trader_features()
        self.create_sentiment_features()
        self.create_interaction_features()
        return self.df