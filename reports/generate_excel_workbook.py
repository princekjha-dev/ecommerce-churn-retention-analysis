"""
Excel Workbook Generator - Churn Analysis Data Validation
Exports analysis results to Excel for stakeholder review and validation
"""

import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Load analysis data
customers = pd.read_csv('data/customers.csv')
transactions = pd.read_csv('data/transactions.csv')

# Convert date columns
transactions['transaction_date'] = pd.to_datetime(transactions['transaction_date'])
customers['signup_date'] = pd.to_datetime(customers['signup_date'])
customers['last_purchase_date'] = pd.to_datetime(customers['last_purchase_date'])

# Create Excel writer
excel_file = 'reports/churn_analysis_workbook.xlsx'
writer = pd.ExcelWriter(excel_file, engine='xlsxwriter')

print("=" * 70)
print("GENERATING EXCEL WORKBOOK FOR CHURN ANALYSIS")
print("=" * 70)

# ============================================================================
# Sheet 1: Executive Summary
# ============================================================================
print("\n1. Creating Executive Summary sheet...")

reference_date = pd.to_datetime('2025-12-31')
churn_window_days = 90

# RFM calculations
rfm_data = []
for customer_id in customers['customer_id'].unique():
    customer_transactions = transactions[transactions['customer_id'] == customer_id]
    
    if len(customer_transactions) == 0:
        recency = (reference_date - customers[customers['customer_id'] == customer_id]['signup_date'].values[0]).days
        frequency = 0
        monetary = 0
    else:
        last_purchase = customer_transactions['transaction_date'].max()
        recency = (reference_date - last_purchase).days
        frequency = len(customer_transactions)
        monetary = customer_transactions['order_value'].sum()
    
    churned = 1 if recency > churn_window_days else 0
    rfm_data.append({'customer_id': customer_id, 'recency': recency, 'frequency': frequency, 'monetary': monetary, 'churned': churned})

rfm_df = pd.DataFrame(rfm_data)

summary_data = {
    'Metric': [
        'Total Customers',
        'Total Transactions',
        'Total Revenue',
        'Average Customer LTV',
        'Active Customers',
        'Churned Customers',
        'Churn Rate (%)',
        'Analysis Period Start',
        'Analysis Period End',
        'Churn Definition',
        'Average Order Value',
        'Customers with 1 Purchase',
        'Repeat Customer Rate (%)',
        'Median Customer LTV'
    ],
    'Value': [
        f"{len(customers):,}",
        f"{len(transactions):,}",
        f"${transactions['order_value'].sum():,.2f}",
        f"${rfm_df['monetary'].mean():.2f}",
        f"{(rfm_df['churned'] == 0).sum():,}",
        f"{(rfm_df['churned'] == 1).sum():,}",
        f"{(rfm_df['churned'] == 1).sum() / len(rfm_df) * 100:.2f}%",
        "2023-01-01",
        "2025-12-31",
        "No purchase in last 90 days",
        f"${transactions['order_value'].mean():.2f}",
        f"{(rfm_df['frequency'] == 1).sum():,}",
        f"{100 - (rfm_df['frequency'] == 1).sum() / len(rfm_df) * 100:.2f}%",
        f"${rfm_df['monetary'].median():.2f}"
    ]
}

summary_df = pd.DataFrame(summary_data)
summary_df.to_excel(writer, sheet_name='Executive Summary', index=False)
print("   ✓ Executive Summary complete")

# ============================================================================
# Sheet 2: Churn by Segment
# ============================================================================
print("2. Creating Churn by Segment sheet...")

rfm_df_merged = rfm_df.merge(customers[['customer_id', 'segment', 'device_type']], on='customer_id')

segment_summary = rfm_df_merged.groupby('segment').agg({
    'customer_id': 'count',
    'churned': ['sum', 'mean'],
    'monetary': ['sum', 'mean'],
    'frequency': 'mean'
}).round(2)

segment_summary.columns = ['Total_Customers', 'Churned_Count', 'Churn_Rate', 'Total_Revenue', 'Avg_LTV', 'Avg_Purchases']
segment_summary['Churn_Rate'] = (segment_summary['Churn_Rate'] * 100).round(2)
segment_summary = segment_summary.reset_index()

segment_summary.to_excel(writer, sheet_name='Churn by Segment', index=False)
print("   ✓ Churn by Segment complete")

# ============================================================================
# Sheet 3: RFM Quartile Analysis
# ============================================================================
print("3. Creating RFM Analysis sheet...")

# Calculate quartiles
rfm_df_merged['R_quartile'] = pd.qcut(rfm_df_merged['recency'], q=4, labels=[4, 3, 2, 1], duplicates='drop')
rfm_df_merged['F_quartile'] = pd.qcut(rfm_df_merged['frequency'].rank(method='first'), q=4, labels=[1, 2, 3, 4], duplicates='drop')
rfm_df_merged['M_quartile'] = pd.qcut(rfm_df_merged['monetary'].rank(method='first'), q=4, labels=[1, 2, 3, 4], duplicates='drop')

rfm_df_merged['R_quartile'] = rfm_df_merged['R_quartile'].astype(int)
rfm_df_merged['F_quartile'] = rfm_df_merged['F_quartile'].astype(int)
rfm_df_merged['M_quartile'] = rfm_df_merged['M_quartile'].astype(int)

rfm_df_merged['rfm_score'] = (rfm_df_merged['R_quartile'].astype(str) + 
                              rfm_df_merged['F_quartile'].astype(str) + 
                              rfm_df_merged['M_quartile'].astype(str))

# RFM segment classification
def assign_segment(row):
    if row['R_quartile'] >= 3 and row['F_quartile'] >= 3 and row['M_quartile'] >= 3:
        return 'Champions'
    elif row['F_quartile'] >= 3 and row['M_quartile'] >= 3:
        return 'Loyal'
    elif row['R_quartile'] >= 3 and row['F_quartile'] >= 2:
        return 'Potential'
    elif row['R_quartile'] <= 2 and row['M_quartile'] >= 3:
        return 'At-Risk'
    else:
        return 'Lost'

rfm_df_merged['rfm_segment'] = rfm_df_merged.apply(assign_segment, axis=1)

rfm_analysis = rfm_df_merged.groupby('rfm_segment').agg({
    'customer_id': 'count',
    'recency': 'mean',
    'frequency': 'mean',
    'monetary': 'mean',
    'churned': 'mean'
}).round(2)

rfm_analysis.columns = ['Customer_Count', 'Avg_Recency_Days', 'Avg_Frequency', 'Avg_LTV', 'Churn_Rate']
rfm_analysis['Churn_Rate'] = (rfm_analysis['Churn_Rate'] * 100).round(2)
rfm_analysis = rfm_analysis.reset_index()

rfm_analysis.to_excel(writer, sheet_name='RFM Analysis', index=False)
print("   ✓ RFM Analysis complete")

# ============================================================================
# Sheet 4: Device Type Analysis
# ============================================================================
print("4. Creating Device Type Analysis sheet...")

device_analysis = rfm_df_merged.groupby('device_type').agg({
    'customer_id': 'count',
    'churned': ['sum', 'mean'],
    'monetary': 'mean',
    'frequency': 'mean'
}).round(2)

device_analysis.columns = ['Total_Customers', 'Churned_Count', 'Churn_Rate', 'Avg_LTV', 'Avg_Purchases']
device_analysis['Churn_Rate'] = (device_analysis['Churn_Rate'] * 100).round(2)
device_analysis = device_analysis.reset_index()

device_analysis.to_excel(writer, sheet_name='Device Type', index=False)
print("   ✓ Device Type Analysis complete")

# ============================================================================
# Sheet 5: Monthly Trends
# ============================================================================
print("5. Creating Monthly Trends sheet...")

transactions['year_month'] = transactions['transaction_date'].dt.to_period('M')

monthly_trends = transactions.groupby('year_month').agg({
    'order_value': ['sum', 'mean', 'count'],
    'customer_id': 'nunique'
}).round(2)

monthly_trends.columns = ['Total_Revenue', 'Avg_Order_Value', 'Transaction_Count', 'Unique_Customers']
monthly_trends = monthly_trends.reset_index()
monthly_trends['year_month'] = monthly_trends['year_month'].astype(str)

monthly_trends.to_excel(writer, sheet_name='Monthly Trends', index=False)
print("   ✓ Monthly Trends complete")

# ============================================================================
# Sheet 6: Churn Risk Scoring
# ============================================================================
print("6. Creating Churn Risk Score sheet...")

# Calculate behavioral signals
churn_signals = []

for customer_id in rfm_df_merged['customer_id'].unique():
    customer_txns = transactions[transactions['customer_id'] == customer_id].sort_values('transaction_date')
    customer_data = rfm_df_merged[rfm_df_merged['customer_id'] == customer_id].iloc[0]
    
    if len(customer_txns) < 2:
        continue
    
    # Order gaps
    order_dates = customer_txns['transaction_date'].values
    gaps = np.diff(order_dates).astype('timedelta64[D]').astype(int)
    
    # AOV trend
    recent_orders = customer_txns.tail(3)
    historical_orders = customer_txns.head(3)
    
    recent_aov = recent_orders['order_value'].mean() if len(recent_orders) > 0 else 0
    historical_aov = historical_orders['order_value'].mean() if len(historical_orders) > 0 else 0
    aov_decline_pct = ((historical_aov - recent_aov) / historical_aov * 100) if historical_aov > 0 else 0
    
    churn_signals.append({
        'customer_id': customer_id,
        'avg_order_gap_days': gaps.mean() if len(gaps) > 0 else 0,
        'max_order_gap_days': gaps.max() if len(gaps) > 0 else 0,
        'aov_decline_pct': max(0, aov_decline_pct),
        'days_since_last_purchase': customer_data['recency'],
        'purchase_count': customer_data['frequency']
    })

signals_df = pd.DataFrame(churn_signals)

# Risk score
signals_df['churn_risk_score'] = 0
signals_df['churn_risk_score'] += np.minimum(signals_df['days_since_last_purchase'] / 90 * 100, 100)
max_gap = signals_df['max_order_gap_days'].max()
signals_df['churn_risk_score'] += (signals_df['max_order_gap_days'] / max_gap * 50) if max_gap > 0 else 0
signals_df['churn_risk_score'] += signals_df['aov_decline_pct'] / 100 * 30
signals_df['churn_risk_score'] = np.clip(signals_df['churn_risk_score'], 0, 100)

signals_df['risk_category'] = pd.cut(signals_df['churn_risk_score'], 
                                     bins=[0, 25, 50, 75, 100],
                                     labels=['Low', 'Medium', 'High', 'Critical'])

# Export top at-risk customers
at_risk_customers = signals_df[signals_df['risk_category'].isin(['High', 'Critical'])].sort_values('churn_risk_score', ascending=False).head(100)
at_risk_customers.to_excel(writer, sheet_name='At-Risk Customers', index=False)
print("   ✓ At-Risk Customers complete")

# ============================================================================
# Sheet 7: Retention Metrics by Segment
# ============================================================================
print("7. Creating Retention Metrics sheet...")

retention_summary = rfm_df_merged.groupby('rfm_segment').agg({
    'customer_id': 'count',
    'frequency': 'mean',
    'monetary': 'mean',
    'churned': 'mean'
}).round(2)

retention_summary.columns = ['Total_Customers', 'Avg_Purchases', 'Avg_LTV', 'Churn_Rate']
retention_summary['Churn_Rate'] = (retention_summary['Churn_Rate'] * 100).round(2)
retention_summary['Retention_Rate'] = (100 - retention_summary['Churn_Rate']).round(2)
retention_summary = retention_summary[['Total_Customers', 'Avg_Purchases', 'Avg_LTV', 'Retention_Rate', 'Churn_Rate']]
retention_summary = retention_summary.reset_index()

retention_summary.to_excel(writer, sheet_name='Retention Metrics', index=False)
print("   ✓ Retention Metrics complete")

# ============================================================================
# Sheet 8: Data Dictionary
# ============================================================================
print("8. Creating Data Dictionary sheet...")

data_dict = pd.DataFrame({
    'Field': [
        'customer_id', 'segment', 'rfm_segment', 'churned', 'recency', 'frequency', 
        'monetary', 'churn_risk_score', 'device_type', 'country', 'days_since_last_purchase'
    ],
    'Description': [
        'Unique customer identifier',
        'Business segment (Premium, Standard, Budget)',
        'RFM-based segment (Champions, Loyal, At-Risk, Lost)',
        'Binary flag: 1 = Churned, 0 = Active',
        'Days since last purchase',
        'Total number of purchases',
        'Total customer lifetime value',
        'Churn risk score (0-100, higher = more at-risk)',
        'Primary device type used for purchases',
        'Customer country',
        'Days since customer\'s most recent purchase'
    ],
    'Data Type': [
        'Integer', 'String', 'String', 'Integer', 'Integer', 'Integer', 
        'Decimal', 'Decimal', 'String', 'String', 'Integer'
    ]
})

data_dict.to_excel(writer, sheet_name='Data Dictionary', index=False)
print("   ✓ Data Dictionary complete")

# Save workbook
writer.close()

print("\n" + "=" * 70)
print(f"✓ EXCEL WORKBOOK CREATED: {excel_file}")
print("=" * 70)
print(f"\nWorkbook Contents:")
print("  1. Executive Summary - High-level KPIs")
print("  2. Churn by Segment - Business segment analysis")
print("  3. RFM Analysis - Customer classification")
print("  4. Device Type - Channel-specific churn rates")
print("  5. Monthly Trends - Revenue and transaction trends")
print("  6. At-Risk Customers - Top 100 customers at risk of churn")
print("  7. Retention Metrics - Segment-level retention analysis")
print("  8. Data Dictionary - Field definitions")
print("=" * 70)
