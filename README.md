# Simfuni Value Dashboard (CSV -> Streamlit)

A simple, brandable Streamlit app to visualize the value Simfuni delivers to customers.

## Quick start (local)
1) Install Python 3.10+
2) pip install -r requirements.txt
3) streamlit run app.py
4) Upload your CSV (see sample_data/simfuni_sample.csv)
5) Replace assets/logo.png or assets/logo.svg and edit .streamlit/config.toml to match your brand.

## Deploy (Streamlit Community Cloud)
- Push this folder to a GitHub repo
- Create a new Streamlit app from that repo, selecting app.py as the entry point

## CSV Columns
- Customer (text)
- Date (YYYY-MM-DD)
- Transactions (int)
- Revenue (number)
- CostSavings (number)
- PaymentSuccessRate (0-100)
- AvgProcessingSeconds (optional)

## Branding
- Put your logo file at assets/logo.png or assets/logo.svg
- Edit .streamlit/config.toml for theme colors
- Edit assets/brand.css for fonts and custom styles
