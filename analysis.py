# d:\My Projects\trading_sentiment_analysis\analysis.py
import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns

class SentimentTraderAnalysis:
    """Analyze relationships between sentiment and trader performance"""
    
    def __init__(self, feature_df):
        self.df = feature_df
        self.results = {}
    
    def analyze_sentiment_pnl_correlation(self):
        """Correlation between sentiment and PnL"""
        correlation = self.df[['sentiment_score', 'Closed PnL', 'sentiment_ma_7']].corr()
        self.results['correlation_matrix'] = correlation
        
        # Statistical significance test
        corr_coef, p_value = stats.pearsonr(
            self.df['sentiment_score'].dropna(), 
            self.df['Closed PnL'].dropna()
        )
        self.results['sentiment_pnl_correlation'] = {
            'correlation': corr_coef,
            'p_value': p_value,
            'significant': p_value < 0.05
        }
        
        return self.results['sentiment_pnl_correlation']
    
    def analyze_trader_sentiment_alignment(self):
        """Analyze success rates when trading with/against sentiment"""
        alignment_analysis = self.df.groupby('trade_with_sentiment').agg({
            'Closed PnL': ['mean', 'sum', 'count'],
            'win_trade': 'mean'
        })
        
        self.results['alignment_analysis'] = alignment_analysis
        return alignment_analysis
    
    def identify_top_performers(self, top_n=10):
        """Identify traders with best performance metrics"""
        trader_summary = self.df.groupby('Account').agg({
            'Closed PnL_sum': 'first',
            'win_rate': 'first',
            'total_volume': 'first',
            'sentiment_score': 'mean'
        }).sort_values('Closed PnL_sum', ascending=False).head(top_n)
        
        self.results['top_performers'] = trader_summary
        return trader_summary
    
    def sentiment_regime_analysis(self):
        """Analyze performance across different sentiment regimes"""
        self.df['sentiment_regime'] = pd.cut(
            self.df['sentiment_score'], 
            bins=[-np.inf, -0.3, 0.3, np.inf],
            labels=['bearish', 'neutral', 'bullish']
        )
        
        regime_performance = self.df.groupby('sentiment_regime').agg({
            'Closed PnL': ['mean', 'sum', 'count'],
            'win_rate': 'mean',
            'Size USD': 'sum'
        })
        
        self.results['regime_performance'] = regime_performance
        return regime_performance
    
    def generate_insights_report(self):
        """Generate comprehensive insights summary"""
        print("="*60)
        print("TRADING SENTIMENT ANALYSIS REPORT")
        print("="*60)
        
        print("\n1. Sentiment-PnL Correlation:")
        print(f"   Correlation: {self.results['sentiment_pnl_correlation']['correlation']:.4f}")
        print(f"   P-value: {self.results['sentiment_pnl_correlation']['p_value']:.4f}")
        print(f"   Statistically Significant: {self.results['sentiment_pnl_correlation']['significant']}")
        
        print("\n2. Trading Alignment Analysis:")
        print(self.results['alignment_analysis'])
        
        print("\n3. Top 10 Performers:")
        print(self.results['top_performers'])
        
        print("\n4. Performance by Sentiment Regime:")
        print(self.results['regime_performance'])