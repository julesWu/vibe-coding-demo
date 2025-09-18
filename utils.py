"""
Utility functions for ACME Corp campaign performance calculations
Contains metric calculations for adtech KPIs
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class MetricsCalculator:
    """Class to calculate various adtech metrics from campaign data"""
    
    def __init__(self, data_dict):
        """
        Initialize with data dictionary containing all tables
        data_dict should contain: advertisers, campaigns, creatives, impressions, clicks, conversions
        """
        self.advertisers = data_dict['advertisers']
        self.campaigns = data_dict['campaigns']  
        self.creatives = data_dict['creatives']
        self.impressions = data_dict['impressions']
        self.clicks = data_dict['clicks']
        self.conversions = data_dict['conversions']
    
    def calculate_delivery_metrics(self, df=None):
        """Calculate delivery and engagement metrics"""
        if df is None:
            df = self.impressions
        
        # Get won impressions only
        won_impressions = df[df['impression_outcome'] == 'won'] if 'impression_outcome' in df.columns else df
        
        metrics = {}
        metrics['impressions_served'] = len(won_impressions)
        
        # Join with clicks to get click metrics
        if not self.clicks.empty:
            impression_clicks = won_impressions.merge(
                self.clicks, 
                left_on='impression_id', 
                right_on='impression_id', 
                how='left'
            )
            metrics['clicks'] = len(self.clicks)
            metrics['ctr'] = (len(self.clicks) / len(won_impressions)) * 100 if len(won_impressions) > 0 else 0
        else:
            metrics['clicks'] = 0
            metrics['ctr'] = 0
        
        # Mock viewability and video completion (would come from ad server in reality)
        metrics['viewability_pct'] = np.random.uniform(65, 85)
        metrics['video_completion_rate'] = np.random.uniform(70, 90)
        
        return metrics
    
    def calculate_spend_metrics(self, df=None):
        """Calculate spend and efficiency metrics"""
        if df is None:
            df = self.impressions
        
        # Get won impressions only
        won_impressions = df[df['impression_outcome'] == 'won'] if 'impression_outcome' in df.columns else df
        
        if won_impressions.empty:
            return {
                'spend': 0,
                'ecpm': 0,
                'cpc': 0,
                'cpa': 0,
                'roas': 0
            }
        
        # Calculate spend: sum of win_price (CPM) * impressions / 1000
        spend = (won_impressions['win_price'].sum() * len(won_impressions)) / 1000
        
        metrics = {}
        metrics['spend'] = round(spend, 2)
        
        # eCPM: effective cost per mille
        metrics['ecpm'] = round((spend / (len(won_impressions) / 1000)), 2) if len(won_impressions) > 0 else 0
        
        # CPC: cost per click
        total_clicks = len(self.clicks) if not self.clicks.empty else 0
        metrics['cpc'] = round(spend / total_clicks, 2) if total_clicks > 0 else 0
        
        # CPA: cost per acquisition (conversion)
        total_conversions = len(self.conversions) if not self.conversions.empty else 0
        metrics['cpa'] = round(spend / total_conversions, 2) if total_conversions > 0 else 0
        
        # ROAS: return on ad spend
        total_conversion_value = self.conversions['conversion_value'].sum() if not self.conversions.empty else 0
        metrics['roas'] = round(total_conversion_value / spend, 2) if spend > 0 else 0
        
        return metrics
    
    def calculate_pacing_metrics(self, campaign_id=None):
        """Calculate pacing and budget metrics"""
        if campaign_id:
            campaign = self.campaigns[self.campaigns['campaign_id'] == campaign_id].iloc[0]
            campaign_impressions = self.impressions[self.impressions['campaign_id'] == campaign_id]
        else:
            # Calculate for all campaigns
            campaign_impressions = self.impressions
            budget_total = self.campaigns['budget_total'].sum()
            budget_daily = self.campaigns['budget_daily'].sum()
        
        spend_metrics = self.calculate_spend_metrics(campaign_impressions)
        current_spend = spend_metrics['spend']
        
        if campaign_id:
            budget_total = campaign['budget_total']
            budget_daily = campaign['budget_daily']
            days_elapsed = (datetime.now().date() - pd.to_datetime(campaign['start_date']).date()).days
        else:
            days_elapsed = 30  # Approximate for portfolio view
        
        metrics = {}
        metrics['daily_spend'] = round(current_spend / max(1, days_elapsed), 2)
        metrics['daily_budget'] = budget_daily
        metrics['pct_budget_spent'] = round((current_spend / budget_total) * 100, 2) if budget_total > 0 else 0
        metrics['forecasted_spend'] = round(metrics['daily_spend'] * 30, 2)  # 30-day forecast
        metrics['budget_remaining'] = round(budget_total - current_spend, 2)
        
        return metrics
    
    def calculate_attribution_metrics(self):
        """Calculate attribution metrics"""
        if self.conversions.empty:
            return {
                'conversions_1d': 0,
                'conversions_7d': 0, 
                'conversions_30d': 0,
                'click_attribution_pct': 0,
                'view_attribution_pct': 0
            }
        
        now = datetime.now()
        
        # Conversions by window (approximated by conversion timestamp)
        conversions_1d = len(self.conversions[
            pd.to_datetime(self.conversions['timestamp']) >= (now - timedelta(days=1))
        ])
        conversions_7d = len(self.conversions[
            pd.to_datetime(self.conversions['timestamp']) >= (now - timedelta(days=7))
        ])
        conversions_30d = len(self.conversions[
            pd.to_datetime(self.conversions['timestamp']) >= (now - timedelta(days=30))
        ])
        
        # Attribution model breakdown
        total_conversions = len(self.conversions)
        click_conversions = len(self.conversions[self.conversions['attribution_model'] == 'last_click'])
        view_conversions = len(self.conversions[self.conversions['attribution_model'] == 'view_through'])
        
        return {
            'conversions_1d': conversions_1d,
            'conversions_7d': conversions_7d,
            'conversions_30d': conversions_30d,
            'click_attribution_pct': round((click_conversions / total_conversions) * 100, 1) if total_conversions > 0 else 0,
            'view_attribution_pct': round((view_conversions / total_conversions) * 100, 1) if total_conversions > 0 else 0
        }
    
    def get_revenue_by_partner(self):
        """Calculate revenue by publisher (partner)"""
        if self.impressions.empty:
            return pd.DataFrame()
        
        won_impressions = self.impressions[self.impressions['impression_outcome'] == 'won']
        
        # Calculate spend by publisher
        partner_metrics = won_impressions.groupby('publisher_id').agg({
            'win_price': ['sum', 'count'],
            'impression_id': 'count'
        }).reset_index()
        
        partner_metrics.columns = ['publisher_id', 'total_win_price', 'bid_count', 'impression_count']
        partner_metrics['spend'] = (partner_metrics['total_win_price'] * partner_metrics['impression_count']) / 1000
        partner_metrics = partner_metrics.sort_values('spend', ascending=False)
        
        return partner_metrics
    
    def get_revenue_by_channel(self):
        """Calculate revenue by device type (channel)"""
        if self.impressions.empty:
            return pd.DataFrame()
        
        won_impressions = self.impressions[self.impressions['impression_outcome'] == 'won']
        
        # Calculate spend by device type
        channel_metrics = won_impressions.groupby('device_type').agg({
            'win_price': ['sum', 'count'],
            'impression_id': 'count'
        }).reset_index()
        
        channel_metrics.columns = ['device_type', 'total_win_price', 'bid_count', 'impression_count']  
        channel_metrics['spend'] = (channel_metrics['total_win_price'] * channel_metrics['impression_count']) / 1000
        channel_metrics = channel_metrics.sort_values('spend', ascending=False)
        
        return channel_metrics
    
    def get_margin_analysis(self):
        """Calculate buy-side vs sell-side take rates (simplified)"""
        if self.impressions.empty:
            return pd.DataFrame()
        
        won_impressions = self.impressions[self.impressions['impression_outcome'] == 'won']
        
        # Simulate buy-side and sell-side pricing
        # In reality, this would come from different data sources
        margin_data = []
        
        for auction_type in won_impressions['auction_type'].unique():
            type_impressions = won_impressions[won_impressions['auction_type'] == auction_type]
            
            avg_bid = type_impressions['bid_price'].mean()
            avg_win = type_impressions['win_price'].mean() 
            
            # Simulate sell-side floor prices (what publishers get)
            sell_side_cpm = avg_win * np.random.uniform(0.6, 0.8)  # Publishers typically get 60-80%
            
            margin_data.append({
                'auction_type': auction_type,
                'buy_side_cpm': round(avg_bid, 2),
                'win_price_cpm': round(avg_win, 2),
                'sell_side_cpm': round(sell_side_cpm, 2),
                'platform_take_rate': round(((avg_win - sell_side_cpm) / avg_win) * 100, 1),
                'impression_volume': len(type_impressions)
            })
        
        return pd.DataFrame(margin_data)
    
    def get_trends_over_time(self, metric='spend', period='daily'):
        """Get trends for various metrics over time"""
        if self.impressions.empty:
            return pd.DataFrame()
        
        won_impressions = self.impressions[self.impressions['impression_outcome'] == 'won'].copy()
        won_impressions['timestamp'] = pd.to_datetime(won_impressions['timestamp'])
        
        if period == 'daily':
            won_impressions['period'] = won_impressions['timestamp'].dt.date
        elif period == 'weekly':
            won_impressions['period'] = won_impressions['timestamp'].dt.to_period('W').dt.start_time.dt.date
        elif period == 'monthly':
            won_impressions['period'] = won_impressions['timestamp'].dt.to_period('M').dt.start_time.dt.date
        
        # Group by period and calculate metrics
        trends = won_impressions.groupby('period').agg({
            'win_price': ['sum', 'mean'],
            'impression_id': 'count'
        }).reset_index()
        
        trends.columns = ['period', 'total_win_price', 'avg_cpm', 'impressions']
        trends['spend'] = (trends['total_win_price'] * trends['impressions']) / 1000
        
        # Calculate additional metrics by joining with clicks/conversions
        if not self.clicks.empty:
            clicks_by_period = self.clicks.copy()
            clicks_by_period['timestamp'] = pd.to_datetime(clicks_by_period['timestamp'])
            if period == 'daily':
                clicks_by_period['period'] = clicks_by_period['timestamp'].dt.date
            elif period == 'weekly':
                clicks_by_period['period'] = clicks_by_period['timestamp'].dt.to_period('W').dt.start_time.dt.date
            elif period == 'monthly':
                clicks_by_period['period'] = clicks_by_period['timestamp'].dt.to_period('M').dt.start_time.dt.date
            
            click_counts = clicks_by_period.groupby('period')['click_id'].count().reset_index()
            click_counts.columns = ['period', 'clicks']
            
            trends = trends.merge(click_counts, on='period', how='left')
            trends['clicks'] = trends['clicks'].fillna(0)
            trends['ctr'] = (trends['clicks'] / trends['impressions']) * 100
            trends['cpc'] = trends['spend'] / trends['clicks'].replace(0, 1)
        
        return trends.sort_values('period')

def format_currency(value):
    """Format number as currency"""
    return f"${value:,.2f}"

def format_percentage(value):
    """Format number as percentage"""
    return f"{value:.1f}%"

def format_number(value):
    """Format large numbers with K/M suffixes"""
    if value >= 1_000_000:
        return f"{value/1_000_000:.1f}M"
    elif value >= 1_000:
        return f"{value/1_000:.1f}K"
    else:
        return f"{value:,.0f}"
