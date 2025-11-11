# d:\My Projects\trading_sentiment_analysis\main.py
import os
from data_loader import DataLoader
from feature_engineering import FeatureEngineer
from analysis import SentimentTraderAnalysis

def main():
    # Update these paths to your actual file locations
    SENTIMENT_PATH = r"d:\VS Code\data mining\Sentiment\fear_greed_index.csv"
    TRADER_PATH = r"d:\VS Code\data mining\Sentiment\historical_data.csv"
    
    # Check if files exist
    if not os.path.exists(SENTIMENT_PATH):
        print(f"Error: Sentiment file not found at {SENTIMENT_PATH}")
        print("Please update SENTIMENT_PATH with the correct file location")
        return
    
    if not os.path.exists(TRADER_PATH):
        print(f"Error: Trader file not found at {TRADER_PATH}")
        print("Please update TRADER_PATH with the correct file location")
        return
    
    # Initialize data loader
    loader = DataLoader(SENTIMENT_PATH, TRADER_PATH)
    
    # Load datasets
    loader.load_sentiment_data()
    loader.load_trader_data()
    
    # Merge data
    merged_df = loader.get_merged_data(time_window='1H')
    
    # Feature engineering
    engineer = FeatureEngineer(merged_df)
    feature_df = engineer.get_features()
    
    # Analysis
    analyzer = SentimentTraderAnalysis(feature_df)
    analyzer.analyze_sentiment_pnl_correlation()
    analyzer.analyze_trader_sentiment_alignment()
    analyzer.identify_top_performers()
    analyzer.sentiment_regime_analysis()
    analyzer.generate_insights_report()

if __name__ == "__main__":
    main()