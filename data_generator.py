"""
Data generator for ACME Corp campaign performance dashboard
Generates realistic adtech campaign data for 2020-2024
"""

import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
import random
import uuid

class CampaignDataGenerator:
    def __init__(self, impression_limit=5000):
        self.fake = Faker()
        self.impression_limit = impression_limit
        
        # Set seeds for reproducible data
        Faker.seed(42)
        np.random.seed(42)
        random.seed(42)
        
        # Define industry categories
        self.industries = ['E-commerce', 'Finance', 'Travel', 'Gaming', 'Healthcare', 'Automotive', 'Retail', 'Technology']
        self.objectives = ['awareness', 'performance', 'retargeting', 'conversion', 'brand_safety']
        self.creative_types = ['banner', 'video', 'native', 'rich_media']
        self.dimensions = ['300x250', '728x90', '320x50', '970x250', '160x600', '300x600']
        self.device_types = ['desktop', 'mobile', 'tablet', 'CTV']
        self.auction_types = ['open', 'PMP', 'direct']
        self.conversion_types = ['purchase', 'signup', 'install', 'lead', 'download']
        self.countries = ['US', 'CA', 'UK', 'DE', 'FR', 'AU', 'JP', 'BR']
        
    def generate_advertisers(self, n=10):
        """Generate advertiser data"""
        advertisers = []
        for _ in range(n):
            advertisers.append({
                'advertiser_id': f'ADV_{uuid.uuid4().hex[:8].upper()}',
                'advertiser_name': self.fake.company(),
                'industry': random.choice(self.industries),
                'account_manager': self.fake.name()
            })
        return pd.DataFrame(advertisers)
    
    def generate_campaigns(self, advertisers_df, campaigns_per_advertiser=2):
        """Generate campaign data"""
        campaigns = []
        
        for _, advertiser in advertisers_df.iterrows():
            for i in range(random.randint(1, campaigns_per_advertiser)):
                start_date = self.fake.date_between(start_date='-4y', end_date='-1m')
                end_date = start_date + timedelta(days=random.randint(30, 365))
                budget_total = random.randint(10000, 500000)
                
                campaigns.append({
                    'campaign_id': f'CMP_{uuid.uuid4().hex[:8].upper()}',
                    'campaign_name': f"{advertiser['advertiser_name']} {random.choice(['Q1', 'Q2', 'Q3', 'Q4'])} {random.choice(['2020', '2021', '2022', '2023', '2024'])}",
                    'advertiser_id': advertiser['advertiser_id'],
                    'start_date': start_date,
                    'end_date': end_date,
                    'budget_total': budget_total,
                    'budget_daily': budget_total / max(1, (end_date - start_date).days),
                    'objective': random.choice(self.objectives),
                    'status': random.choices(['active', 'paused', 'completed'], weights=[0.3, 0.1, 0.6])[0]
                })
        
        return pd.DataFrame(campaigns)
    
    def generate_creatives(self, campaigns_df, creatives_per_campaign=2):
        """Generate creative data"""
        creatives = []
        
        for _, campaign in campaigns_df.iterrows():
            for i in range(random.randint(1, creatives_per_campaign)):
                creative_type = random.choice(self.creative_types)
                creatives.append({
                    'creative_id': f'CRE_{uuid.uuid4().hex[:8].upper()}',
                    'campaign_id': campaign['campaign_id'],
                    'creative_type': creative_type,
                    'dimensions': random.choice(self.dimensions),
                    'file_size_kb': random.randint(50, 2000) if creative_type == 'video' else random.randint(10, 500),
                    'click_url': f"https://{self.fake.domain_name()}/landing"
                })
        
        return pd.DataFrame(creatives)
    
    def generate_impression_data(self, campaigns_df, creatives_df):
        """Generate impression fact data (limited to impression_limit)"""
        impressions = []
        
        # Calculate how many impressions per campaign to stay under limit
        active_campaigns = campaigns_df[campaigns_df['status'].isin(['active', 'completed'])]
        impressions_per_campaign = max(50, self.impression_limit // len(active_campaigns))
        
        for _, campaign in active_campaigns.iterrows():
            campaign_creatives = creatives_df[creatives_df['campaign_id'] == campaign['campaign_id']]
            if len(campaign_creatives) == 0:
                continue
                
            # Generate more concentrated impressions per campaign (fewer campaigns, more data each)
            campaign_impressions = random.randint(
                max(100, impressions_per_campaign//2), 
                min(800, impressions_per_campaign*2)
            )
            
            # Generate impressions for this campaign
            for _ in range(campaign_impressions):
                creative = campaign_creatives.sample(1).iloc[0]
                timestamp = self.fake.date_time_between(
                    start_date=campaign['start_date'], 
                    end_date=min(campaign['end_date'], datetime.now().date())
                )
                
                bid_price = random.uniform(0.5, 15.0)  # CPM
                win_price = bid_price * random.uniform(0.8, 1.0)  # Usually slightly lower than bid
                
                impressions.append({
                    'impression_id': f'IMP_{uuid.uuid4().hex[:12].upper()}',
                    'timestamp': timestamp,
                    'campaign_id': campaign['campaign_id'],
                    'creative_id': creative['creative_id'],
                    'publisher_id': f'PUB_{uuid.uuid4().hex[:6].upper()}',
                    'placement_id': f'PLC_{uuid.uuid4().hex[:6].upper()}',
                    'device_type': random.choice(self.device_types),
                    'geo_country': random.choice(self.countries),
                    'geo_region': self.fake.state_abbr(),
                    'geo_city': self.fake.city(),
                    'auction_type': random.choice(self.auction_types),
                    'bid_request_id': f'BR_{uuid.uuid4().hex[:10].upper()}',
                    'bid_price': round(bid_price, 2),
                    'win_price': round(win_price, 2),
                    'impression_outcome': random.choices(['won', 'lost'], weights=[0.8, 0.2])[0]
                })
        
        return pd.DataFrame(impressions)
    
    def generate_click_data(self, impressions_df):
        """Generate click fact data"""
        clicks = []
        
        # Only generate clicks for won impressions, with realistic CTR
        won_impressions = impressions_df[impressions_df['impression_outcome'] == 'won']
        
        for _, impression in won_impressions.iterrows():
            # Realistic CTR varies by device type
            device_ctr = {
                'mobile': 0.015, 'desktop': 0.012, 'tablet': 0.010, 'CTV': 0.005
            }
            ctr = device_ctr.get(impression['device_type'], 0.012)
            
            if random.random() < ctr:  # Generate click based on CTR
                click_cost = impression['win_price'] * random.uniform(0.1, 2.0)  # CPC varies
                
                clicks.append({
                    'click_id': f'CLK_{uuid.uuid4().hex[:8].upper()}',
                    'impression_id': impression['impression_id'],
                    'timestamp': impression['timestamp'] + timedelta(seconds=random.randint(1, 300)),
                    'campaign_id': impression['campaign_id'],
                    'creative_id': impression['creative_id'],
                    'publisher_id': impression['publisher_id'],
                    'device_type': impression['device_type'],
                    'geo_country': impression['geo_country'],
                    'click_cost': round(click_cost, 2)
                })
        
        return pd.DataFrame(clicks)
    
    def generate_conversion_data(self, clicks_df, impressions_df):
        """Generate conversion fact data"""
        conversions = []
        
        # Generate conversions from clicks (higher conversion rate)
        for _, click in clicks_df.iterrows():
            if random.random() < 0.08:  # 8% conversion rate from clicks
                conversion_value = random.uniform(10, 500)
                
                conversions.append({
                    'conversion_id': f'CNV_{uuid.uuid4().hex[:8].upper()}',
                    'click_id': click['click_id'],
                    'impression_id': None,
                    'timestamp': click['timestamp'] + timedelta(hours=random.randint(1, 72)),
                    'campaign_id': click['campaign_id'],
                    'conversion_type': random.choice(self.conversion_types),
                    'conversion_value': round(conversion_value, 2),
                    'attribution_model': 'last_click'
                })
        
        # Generate view-through conversions (lower conversion rate)
        won_impressions = impressions_df[impressions_df['impression_outcome'] == 'won']
        for _, impression in won_impressions.sample(n=min(len(won_impressions), 500)).iterrows():
            if random.random() < 0.002:  # 0.2% view-through conversion rate
                conversion_value = random.uniform(5, 200)
                
                conversions.append({
                    'conversion_id': f'CNV_{uuid.uuid4().hex[:8].upper()}',
                    'click_id': None,
                    'impression_id': impression['impression_id'],
                    'timestamp': impression['timestamp'] + timedelta(hours=random.randint(1, 168)),
                    'campaign_id': impression['campaign_id'],
                    'conversion_type': random.choice(self.conversion_types),
                    'conversion_value': round(conversion_value, 2),
                    'attribution_model': 'view_through'
                })
        
        return pd.DataFrame(conversions)
    
    def generate_all_data(self):
        """Generate complete dataset"""
        print("Generating advertisers...")
        advertisers_df = self.generate_advertisers()
        
        print("Generating campaigns...")
        campaigns_df = self.generate_campaigns(advertisers_df)
        
        print("Generating creatives...")
        creatives_df = self.generate_creatives(campaigns_df)
        
        print("Generating impressions...")
        impressions_df = self.generate_impression_data(campaigns_df, creatives_df)
        
        print("Generating clicks...")
        clicks_df = self.generate_click_data(impressions_df)
        
        print("Generating conversions...")
        conversions_df = self.generate_conversion_data(clicks_df, impressions_df)
        
        print(f"Data generation complete!")
        print(f"- Advertisers: {len(advertisers_df)}")
        print(f"- Campaigns: {len(campaigns_df)}")
        print(f"- Creatives: {len(creatives_df)}")
        print(f"- Impressions: {len(impressions_df)}")
        print(f"- Clicks: {len(clicks_df)}")
        print(f"- Conversions: {len(conversions_df)}")
        
        return {
            'advertisers': advertisers_df,
            'campaigns': campaigns_df,
            'creatives': creatives_df,
            'impressions': impressions_df,
            'clicks': clicks_df,
            'conversions': conversions_df
        }

if __name__ == "__main__":
    generator = CampaignDataGenerator(impression_limit=5000)
    data = generator.generate_all_data()
    
    # Save to CSV files for testing
    for table_name, df in data.items():
        df.to_csv(f"{table_name}.csv", index=False)
        print(f"Saved {table_name}.csv")
