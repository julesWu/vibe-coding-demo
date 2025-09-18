# ACME Corp Campaign Performance Dashboard

A comprehensive Streamlit application for monitoring and analyzing adtech campaign performance. This dashboard provides interactive visualizations and insights for campaign managers and analysts at ACME Corp.

## 🚀 Features

### 📊 Campaign Overview
- **Key Performance Indicators**: Total impressions, spend, CTR, CPC, and ROAS
- **Revenue Analysis**: Breakdown by channel (device type) and partner (publisher)
- **Performance Trends**: Configurable time-series analysis (daily/weekly/monthly)
- **Interactive Filters**: Date range, campaign selection, and device type filtering

### 🔍 Detailed Analysis
- **Margin Analysis**: Buy-side vs sell-side take rates by auction type
- **Pacing & Budget**: Real-time budget utilization tracking with forecasting
- **Attribution Analysis**: Multi-touch attribution with conversion windows
- **Cash Flow Health**: Simulated accounts receivable/payable monitoring

## 📁 Project Structure

```
vibe-coding-demo/
├── app.py                 # Main Streamlit application
├── data_generator.py      # Synthetic campaign data generation
├── utils.py              # Metric calculation utilities
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── project_plan.md      # Detailed project specifications
└── app.yaml            # Configuration file
```

## 🛠️ Installation & Setup

### For Databricks Environment

1. **Clone or upload** the project files to your Databricks workspace

2. **Install dependencies** in a Databricks notebook cell:
   ```python
   %pip install -r requirements.txt
   ```

3. **Run the application**:
   ```python
   %sh streamlit run app.py --server.port 8501 --server.address 0.0.0.0
   ```

### For Local Development

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd vibe-coding-demo
   ```

2. **Create virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**:
   ```bash
   streamlit run app.py
   ```

5. **Access the dashboard** at `http://localhost:8501`

## 📊 Data Generation

The application automatically generates realistic campaign data using the following approach:

- **Time Range**: 5 years of campaign data (2020-2024)
- **Scale**: ~5,000 impression data points optimized for performance
- **Advertisers**: 10 diverse companies across various industries
- **Campaigns**: 1-2 campaigns per advertiser with concentrated data
- **Metrics**: Realistic CTR, conversion rates, and pricing patterns

### Data Tables Generated:
- **Advertisers**: Company profiles with industry classification
- **Campaigns**: Campaign details with budgets and objectives
- **Creatives**: Ad creative assets and specifications
- **Impressions**: Bid-level transaction data
- **Clicks**: Click-through events with associated costs
- **Conversions**: Attribution and conversion value tracking

## 🎯 Key Metrics & Calculations

### Delivery & Engagement
- **Impressions Served**: Count of successfully delivered ads
- **Click-Through Rate (CTR)**: `(Clicks ÷ Impressions) × 100`
- **Viewability**: Percentage of viewable impressions (simulated)

### Spend & Efficiency
- **Total Spend**: `Σ(Win Price × Impressions) ÷ 1,000`
- **Effective CPM (eCPM)**: `Spend ÷ (Impressions ÷ 1,000)`
- **Cost Per Click (CPC)**: `Spend ÷ Clicks`
- **Cost Per Acquisition (CPA)**: `Spend ÷ Conversions`
- **Return on Ad Spend (ROAS)**: `Conversion Value ÷ Spend`

### Attribution & Conversion
- **Multi-Window Attribution**: 1-day, 7-day, and 30-day lookbacks
- **Attribution Models**: Last-click and view-through attribution
- **Conversion Tracking**: Multiple conversion types (purchase, signup, install)

## 📱 Dashboard Navigation

### Page 1: Campaign Overview
- Executive summary with key KPIs
- Revenue breakdown by channels and partners
- Time-series trend analysis
- Interactive filtering capabilities

### Page 2: Detailed Analysis  
- Margin analysis with auction type breakdown
- Budget pacing with forecasting
- Attribution model performance
- Cash flow health simulation

## 🔧 Customization Options

### Data Volume Adjustment
Modify impression limits in `data_generator.py`:
```python
generator = CampaignDataGenerator(impression_limit=5000)  # Adjust as needed
```

### Time Period Configuration
Update date ranges and trend periods in the sidebar filters:
- Date range selection
- Trend granularity (daily/weekly/monthly)
- Campaign and device filtering

### Metric Calculations
Extend or modify metrics in `utils.py`:
```python
class MetricsCalculator:
    def custom_metric_calculation(self):
        # Add your custom KPI calculations here
        pass
```

## 🚨 Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed
   ```bash
   pip install -r requirements.txt --upgrade
   ```

2. **Data Loading Slow**: Reduce impression limit in data generator
   ```python
   generator = CampaignDataGenerator(impression_limit=2000)
   ```

3. **Memory Issues on Databricks**: Use smaller data samples or increase cluster size

4. **Port Conflicts**: Change the port in the Streamlit run command
   ```bash
   streamlit run app.py --server.port 8502
   ```

### Performance Optimization

- **Caching**: The app uses `@st.cache_data` for data loading optimization
- **Data Sampling**: Impression limit keeps data manageable
- **Lazy Loading**: Charts render on-demand to improve initial load time

## 📈 Future Enhancements

### Planned Features
- Real-time data integration
- Advanced forecasting models
- A/B testing analysis
- Geographic performance mapping
- Fraud detection metrics
- Cross-device attribution

### Integration Possibilities
- Connect to actual ad servers (DV360, Trade Desk)
- Database integration (BigQuery, Snowflake)
- Real-time streaming data (Kafka, Kinesis)
- ML model integration for predictive analytics

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-metric`)
3. Commit changes (`git commit -am 'Add new metric calculation'`)
4. Push to branch (`git push origin feature/new-metric`)
5. Create Pull Request

## 📜 License

This project is created for demonstration purposes as part of the ACME Corp adtech analytics suite.

## 📞 Support

For questions, issues, or feature requests:
- Review the project plan in `project_plan.md`
- Check troubleshooting section above
- Create an issue in the repository

---

**Built with ❤️ for ACME Corp Campaign Analytics Team**
