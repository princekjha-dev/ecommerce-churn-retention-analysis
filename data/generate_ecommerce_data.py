"""
E-Commerce Customer Churn Dataset Generator (2023-2025)
Generates realistic transaction data with modern e-commerce characteristics
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)

def generate_customer_data(n_customers=5000, start_date='2023-01-01', end_date='2025-12-31'):
    """
    Generate realistic e-commerce customer and transaction data
    """
    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)
    
    # Initialize customer base
    customers = pd.DataFrame({
        'customer_id': range(1, n_customers + 1)
    })
    
    # Assign signup dates (gradually over the period)
    customers['signup_date'] = customers.apply(
        lambda x: start + timedelta(days=random.randint(0, (end - start).days)),
        axis=1
    )
    
    # Customer segments with churn propensities
    segments = np.random.choice(
        ['Premium', 'Standard', 'Budget'],
        size=n_customers,
        p=[0.15, 0.50, 0.35]
    )
    customers['segment'] = segments
    
    # Device type
    devices = np.random.choice(
        ['Mobile', 'Desktop', 'App'],
        size=n_customers,
        p=[0.50, 0.30, 0.20]
    )
    customers['device_type'] = devices
    
    # Country (simulating geographic diversity)
    countries = np.random.choice(
        ['USA', 'UK', 'Germany', 'France', 'Canada', 'Australia', 'India'],
        size=n_customers,
        p=[0.30, 0.20, 0.15, 0.12, 0.10, 0.08, 0.05]
    )
    customers['country'] = countries
    
    print(f"✓ Generated {len(customers)} customers")
    
    # Generate transactions
    transactions = []
    for idx, customer in customers.iterrows():
        customer_id = customer['customer_id']
        signup_date = customer['signup_date']
        segment = customer['segment']
        
        # Segment-based purchase behavior
        if segment == 'Premium':
            purchase_frequency = np.random.normal(0.8, 0.2)  # Orders per month
            churn_probability = 0.05
            aov = np.random.normal(150, 40)
        elif segment == 'Standard':
            purchase_frequency = np.random.normal(0.4, 0.15)
            churn_probability = 0.25
            aov = np.random.normal(75, 25)
        else:  # Budget
            purchase_frequency = np.random.normal(0.2, 0.08)
            churn_probability = 0.45
            aov = np.random.normal(35, 10)
        
        purchase_frequency = max(0.05, purchase_frequency)
        aov = max(5, aov)
        
        # Generate orders for this customer
        current_date = signup_date
        order_num = 0
        has_churned = False
        
        while current_date <= end:
            # Calculate days until next purchase
            days_to_next = int(30 / purchase_frequency) + np.random.randint(-15, 15)
            current_date += timedelta(days=days_to_next)
            
            if current_date > end:
                break
            
            # Simulate churn events
            if random.random() < churn_probability / 12:  # Monthly churn check
                has_churned = True
                # Add some residual purchases after "churn"
                if random.random() < 0.2:
                    pass
                else:
                    break
            
            order_num += 1
            
            # Add transaction
            transactions.append({
                'transaction_id': f"TXN_{customer_id}_{order_num}",
                'customer_id': customer_id,
                'transaction_date': current_date,
                'order_value': max(5, np.random.normal(aov, abs(aov * 0.3))),
                'product_category': random.choice(['Electronics', 'Fashion', 'Home', 'Beauty', 'Sports']),
                'payment_method': random.choice(['Credit Card', 'Debit Card', 'PayPal', 'Digital Wallet']),
                'shipping_cost': np.random.normal(8, 3),
                'discount_applied': 1 if random.random() < 0.3 else 0,
                'returned': 1 if random.random() < 0.08 else 0
            })
    
    transactions_df = pd.DataFrame(transactions)
    transactions_df['transaction_date'] = pd.to_datetime(transactions_df['transaction_date'])
    transactions_df['order_value'] = transactions_df['order_value'].round(2)
    transactions_df['shipping_cost'] = transactions_df['shipping_cost'].round(2)
    
    print(f"✓ Generated {len(transactions_df)} transactions")
    
    # Add product data
    transactions_df['quantity'] = np.random.randint(1, 5, len(transactions_df))
    transactions_df['product_price'] = (transactions_df['order_value'] / transactions_df['quantity']).round(2)
    
    return customers, transactions_df


def calculate_churn_labels(customers, transactions, churn_window_days=90):
    """
    Define churn: Customer with no purchase in last 90 days (as of end date)
    """
    reference_date = pd.to_datetime('2025-12-31')
    
    # Last purchase date for each customer
    last_purchase = transactions.groupby('customer_id')['transaction_date'].max()
    
    # Days since last purchase
    days_inactive = (reference_date - last_purchase).dt.days
    
    # Churn flag
    churn_labels = (days_inactive > churn_window_days).astype(int)
    
    customers['last_purchase_date'] = customers['customer_id'].map(last_purchase)
    customers['days_since_purchase'] = customers['customer_id'].map(days_inactive)
    customers['churned'] = customers['customer_id'].map(churn_labels)
    
    churn_rate = customers['churned'].sum() / len(customers) * 100
    print(f"✓ Churn Rate: {churn_rate:.2f}%")
    
    return customers


def main():
    print("=" * 60)
    print("E-COMMERCE CUSTOMER CHURN DATASET GENERATOR")
    print("=" * 60)
    
    # Generate data
    customers, transactions = generate_customer_data(n_customers=5000)
    customers = calculate_churn_labels(customers, transactions, churn_window_days=90)
    
    # Save datasets
    customers.to_csv('c:\\Users\\pkjha\\OneDrive\\Pictures\\Project\\E-Commerce\\data\\customers.csv', index=False)
    transactions.to_csv('c:\\Users\\pkjha\\OneDrive\\Pictures\\Project\\E-Commerce\\data\\transactions.csv', index=False)
    
    print("\n" + "=" * 60)
    print("DATASET SUMMARY")
    print("=" * 60)
    print(f"Customers File: data/customers.csv ({len(customers)} rows)")
    print(f"Transactions File: data/transactions.csv ({len(transactions)} rows)")
    print(f"\nCustomer Segments:")
    print(customers['segment'].value_counts())
    print(f"\nChurn Distribution:")
    print(customers['churned'].value_counts())
    print(f"\nTransaction Date Range: {transactions['transaction_date'].min().date()} to {transactions['transaction_date'].max().date()}")
    print("=" * 60)


if __name__ == "__main__":
    main()
