import numpy as np
import pandas as pd
from datetime import datetime
import random
import uuid
from google.cloud import bigquery
import os

random.seed(42)
np.random.seed(42)

num_rows = 10000
variations = ['A', 'B']
geos = ['US', 'FR', 'DE', 'UK', 'JP']

geo_ctr = {
    'US': 0.039, 'FR': 0.029, 'DE': 0.035, 'UK': 0.027, 'JP': 0.031
}

geo_spend_range = {
    'US': (0.1, 0.2),
    'FR': (0.04, 0.1),
    'DE': (0.05, 0.12),
    'UK': (0.06, 0.13),
    'JP': (0.05, 0.12)
}

geo_ppc = {'US': 2.0, 'FR': 1.6, 'DE': 1.8, 'UK': 1.5, 'JP': 1.7}
variation_ctr_coef = {'A': 1.0, 'B': 1.15}
variation_profit_coef = {'A': 1.0, 'B': 1.10}

geo_variation_bonus = {
    ('US', 'B'): 1.13,
    ('US', 'A'): 1.02,
    ('FR', 'A'): 1.04,
    ('JP', 'A'): 1.15,
    ('JP', 'B'): 1.05,
}

start_date = datetime(2025, 7, 1)
end_date = datetime(2025, 7, 31)
date_range = pd.date_range(start_date, end_date)

def calculate_ctr(geo, variation, date, impressions):
    ctr = geo_ctr[geo] * variation_ctr_coef[variation]

    weekday = date.weekday()
    if weekday >= 5:
        ctr *= 0.95

    threshold = 7000
    if impressions > threshold:
        saturation_factor = np.exp(-(impressions - threshold) / 15000)
        ctr *= saturation_factor

    ctr *= geo_variation_bonus.get((geo, variation), 1.0)

    day_number = (date - start_date).days
    ctr *= 1 + day_number * 0.001

    ctr = np.random.normal(ctr, 0.002)
    return max(0, min(1, ctr))

def generate_clicks(impressions, ctr):
    clicks = np.random.binomial(impressions, ctr)
    if random.random() < 0.01:
        clicks = 0
    if random.random() < 0.01:
        clicks *= 5
    return clicks

def calculate_spend(impressions, geo):
    min_rate, max_rate = geo_spend_range[geo]
    spend = impressions * random.uniform(min_rate, max_rate)
    return round(spend, 2)

def calculate_profit(clicks, geo, variation, spend):
    profit_per_click = geo_ppc[geo] * variation_profit_coef[variation]
    profit = clicks * profit_per_click * random.uniform(0.9, 1.1) + spend * random.uniform(0.1, 0.3)
    return round(profit, 2)

def generate_row(date_range, variations, geos):
    row_id = str(uuid.uuid4())
    date = random.choice(date_range)
    variation = random.choice(variations)
    geo = random.choice(geos)

    impressions = random.randint(1000, 10000)
    weekday = date.weekday()
    if weekday >= 5:
        impressions = int(impressions * 1.2)

    ctr = calculate_ctr(geo, variation, date, impressions)
    clicks = generate_clicks(impressions, ctr)
    spend = calculate_spend(impressions, geo)
    profit = calculate_profit(clicks, geo, variation, spend)

    return {
        "id": row_id,
        "datetime": date,
        "variation": variation,
        "spend": spend,
        "geo": geo,
        "impressions": impressions,
        "clicks": clicks,
        "profit": profit
    }

data = [generate_row(date_range, variations, geos) for _ in range(num_rows)]
df = pd.DataFrame(data)

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = r"C:\Users\Admin\Desktop\keys\ad-performance-test-c592b249a881.json"
project_id = "ad-performance-test"
dataset_id = "dataset_ad_performance_test"
table_id = "ad_performance_test"
client = bigquery.Client()

dataset_ref = client.dataset(dataset_id)
table_ref = dataset_ref.table(table_id)
job_config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
client.load_table_from_dataframe(df, table_ref, job_config=job_config).result()

