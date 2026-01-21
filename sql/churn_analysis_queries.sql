-- =============================================================================
-- CUSTOMER CHURN & RETENTION ANALYSIS - SQL VALIDATION QUERIES
-- Purpose: Validate Python analysis using SQL
-- Database: Generic SQL (works with PostgreSQL, MySQL, SQL Server with minor modifications)
-- =============================================================================

-- ============================================================================
-- 1. CHURN CALCULATION - VALIDATE 90-DAY INACTIVITY DEFINITION
-- ============================================================================

-- Verify churn count and rate
SELECT 
    'Churn Analysis' AS analysis_type,
    COUNT(DISTINCT CASE WHEN days_since_purchase > 90 THEN customer_id END) AS churned_customers,
    COUNT(DISTINCT CASE WHEN days_since_purchase <= 90 THEN customer_id END) AS active_customers,
    COUNT(DISTINCT customer_id) AS total_customers,
    ROUND(
        100.0 * COUNT(DISTINCT CASE WHEN days_since_purchase > 90 THEN customer_id END) / 
        COUNT(DISTINCT customer_id), 
        2
    ) AS churn_rate_pct
FROM (
    SELECT 
        c.customer_id,
        CAST('2025-12-31' AS DATE) - CAST(MAX(t.transaction_date) AS DATE) AS days_since_purchase
    FROM customers c
    LEFT JOIN transactions t ON c.customer_id = t.customer_id
    GROUP BY c.customer_id
) AS churn_window
GROUP BY 1;

-- ============================================================================
-- 2. RFM METRICS - VALIDATE RECENCY, FREQUENCY, MONETARY
-- ============================================================================

-- Calculate RFM for all customers and validate
WITH customer_rfm AS (
    SELECT 
        c.customer_id,
        CAST('2025-12-31' AS DATE) - CAST(MAX(t.transaction_date) AS DATE) AS recency,
        COUNT(DISTINCT t.transaction_id) AS frequency,
        SUM(t.order_value) AS monetary,
        COUNT(DISTINCT t.transaction_id) * 1.0 / 
            (EXTRACT(EPOCH FROM (CAST('2025-12-31' AS DATE) - c.signup_date)) / 86400 / 30) AS purchases_per_month,
        CASE WHEN CAST('2025-12-31' AS DATE) - CAST(MAX(t.transaction_date) AS DATE) > 90 THEN 1 ELSE 0 END AS churned
    FROM customers c
    LEFT JOIN transactions t ON c.customer_id = t.customer_id
    GROUP BY c.customer_id, c.signup_date
)
SELECT 
    'RFM Summary' AS metric_type,
    COUNT(*) AS total_customers,
    ROUND(AVG(recency), 1) AS avg_recency_days,
    ROUND(AVG(frequency), 2) AS avg_frequency,
    ROUND(AVG(monetary), 2) AS avg_monetary_ltv,
    ROUND(SUM(monetary), 2) AS total_ltv,
    SUM(churned) AS churned_count,
    ROUND(100.0 * SUM(churned) / COUNT(*), 2) AS churn_rate_pct
FROM customer_rfm;

-- Detailed RFM distribution
SELECT 
    PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY recency) AS recency_25th_pctl,
    PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY recency) AS recency_median,
    PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY recency) AS recency_75th_pctl,
    PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY frequency) AS frequency_25th_pctl,
    PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY frequency) AS frequency_median,
    PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY frequency) AS frequency_75th_pctl,
    PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY monetary) AS monetary_25th_pctl,
    PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY monetary) AS monetary_median,
    PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY monetary) AS monetary_75th_pctl
FROM (
    SELECT 
        CAST('2025-12-31' AS DATE) - CAST(MAX(t.transaction_date) AS DATE) AS recency,
        COUNT(DISTINCT t.transaction_id) AS frequency,
        SUM(t.order_value) AS monetary
    FROM customers c
    LEFT JOIN transactions t ON c.customer_id = t.customer_id
    GROUP BY c.customer_id
) AS rfm_metrics;

-- ============================================================================
-- 3. CHURN RATE BY SEGMENT
-- ============================================================================

-- Validate churn rates by customer segment
SELECT 
    c.segment,
    COUNT(DISTINCT c.customer_id) AS total_customers,
    COUNT(DISTINCT CASE WHEN days_since_purchase > 90 THEN c.customer_id END) AS churned_count,
    ROUND(
        100.0 * COUNT(DISTINCT CASE WHEN days_since_purchase > 90 THEN c.customer_id END) /
        COUNT(DISTINCT c.customer_id),
        2
    ) AS churn_rate_pct,
    ROUND(AVG(CASE WHEN days_since_purchase <= 90 THEN monetary END), 2) AS active_avg_ltv,
    ROUND(AVG(CASE WHEN days_since_purchase > 90 THEN monetary END), 2) AS churned_avg_ltv
FROM (
    SELECT 
        c.customer_id,
        c.segment,
        CAST('2025-12-31' AS DATE) - CAST(MAX(t.transaction_date) AS DATE) AS days_since_purchase,
        SUM(t.order_value) AS monetary
    FROM customers c
    LEFT JOIN transactions t ON c.customer_id = t.customer_id
    GROUP BY c.customer_id, c.segment
) AS segment_churn
GROUP BY c.segment
ORDER BY churn_rate_pct DESC;

-- ============================================================================
-- 4. COHORT RETENTION ANALYSIS
-- ============================================================================

-- Cohort-based retention: percentage of customers from each cohort making purchases by month
WITH cohorts AS (
    SELECT 
        DATE_TRUNC('month', c.signup_date)::DATE AS cohort_month,
        c.customer_id,
        COUNT(DISTINCT t.transaction_id) AS total_purchases
    FROM customers c
    LEFT JOIN transactions t ON c.customer_id = t.customer_id
    GROUP BY 1, 2
),
cohort_purchase_months AS (
    SELECT 
        cohorts.cohort_month,
        DATE_TRUNC('month', t.transaction_date)::DATE AS purchase_month,
        COUNT(DISTINCT cohorts.customer_id) AS customers_with_purchase
    FROM cohorts
    LEFT JOIN transactions t ON cohorts.customer_id = t.customer_id
    WHERE t.transaction_id IS NOT NULL
    GROUP BY 1, 2
),
cohort_sizes AS (
    SELECT cohort_month, COUNT(DISTINCT customer_id) AS cohort_size
    FROM cohorts
    GROUP BY 1
)
SELECT 
    c.cohort_month,
    cs.cohort_size,
    EXTRACT(MONTH FROM (cpm.purchase_month - c.cohort_month)) AS months_after,
    ROUND(100.0 * cpm.customers_with_purchase / cs.cohort_size, 1) AS retention_pct
FROM cohorts c
CROSS JOIN cohort_sizes cs
LEFT JOIN cohort_purchase_months cpm 
    ON c.cohort_month = cpm.cohort_month AND c.cohort_month = cs.cohort_month
WHERE c.cohort_month = cs.cohort_month
ORDER BY c.cohort_month, months_after;

-- ============================================================================
-- 5. REVENUE IMPACT OF CHURN
-- ============================================================================

-- Calculate revenue contribution by churn status
SELECT 
    CASE 
        WHEN days_since_purchase > 90 THEN 'Churned'
        ELSE 'Active'
    END AS customer_status,
    COUNT(DISTINCT c.customer_id) AS customer_count,
    ROUND(SUM(t.order_value), 2) AS total_revenue,
    ROUND(AVG(t.order_value), 2) AS avg_order_value,
    COUNT(DISTINCT t.transaction_id) AS total_transactions,
    ROUND(SUM(t.order_value) / COUNT(DISTINCT c.customer_id), 2) AS avg_ltv_per_customer
FROM (
    SELECT 
        c.customer_id,
        CAST('2025-12-31' AS DATE) - CAST(MAX(t.transaction_date) AS DATE) AS days_since_purchase
    FROM customers c
    LEFT JOIN transactions t ON c.customer_id = t.customer_id
    GROUP BY c.customer_id
) AS churn_status
JOIN customers c ON churn_status.customer_id = c.customer_id
JOIN transactions t ON c.customer_id = t.customer_id
GROUP BY 1;

-- Revenue impact by segment
SELECT 
    c.segment,
    CASE WHEN days_since_purchase > 90 THEN 'Churned' ELSE 'Active' END AS status,
    COUNT(DISTINCT c.customer_id) AS customers,
    ROUND(SUM(t.order_value), 2) AS total_revenue,
    ROUND(SUM(t.order_value) / COUNT(DISTINCT c.customer_id), 2) AS avg_ltv,
    ROUND(100.0 * SUM(t.order_value) / 
        SUM(SUM(t.order_value)) OVER (PARTITION BY c.segment), 2) AS revenue_share_pct
FROM (
    SELECT 
        c.customer_id,
        c.segment,
        CAST('2025-12-31' AS DATE) - CAST(MAX(t.transaction_date) AS DATE) AS days_since_purchase
    FROM customers c
    LEFT JOIN transactions t ON c.customer_id = t.customer_id
    GROUP BY c.customer_id, c.segment
) AS segment_status
JOIN customers c ON segment_status.customer_id = c.customer_id
JOIN transactions t ON c.customer_id = t.customer_id
GROUP BY 1, 2
ORDER BY c.segment, status DESC;

-- ============================================================================
-- 6. EARLY WARNING SIGNALS - AOV DECLINE ANALYSIS
-- ============================================================================

-- Identify customers with declining AOV (potential churn signal)
WITH customer_transactions_ranked AS (
    SELECT 
        c.customer_id,
        t.transaction_date,
        t.order_value,
        ROW_NUMBER() OVER (PARTITION BY c.customer_id ORDER BY t.transaction_date DESC) AS purchase_rank,
        AVG(t.order_value) OVER (
            PARTITION BY c.customer_id 
            ORDER BY t.transaction_date 
            ROWS BETWEEN UNBOUNDED PRECEDING AND 3 PRECEDING
        ) AS historical_avg_aov,
        AVG(t.order_value) OVER (
            PARTITION BY c.customer_id 
            ORDER BY t.transaction_date 
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ) AS recent_avg_aov
    FROM customers c
    JOIN transactions t ON c.customer_id = t.customer_id
),
aov_metrics AS (
    SELECT 
        customer_id,
        MAX(historical_avg_aov) AS historical_aov,
        MAX(recent_avg_aov) AS recent_aov,
        CASE 
            WHEN MAX(historical_avg_aov) > 0 
            THEN ROUND(100.0 * (MAX(historical_avg_aov) - MAX(recent_avg_aov)) / MAX(historical_avg_aov), 2)
            ELSE 0
        END AS aov_decline_pct
    FROM customer_transactions_ranked
    WHERE purchase_rank <= 5
    GROUP BY customer_id
)
SELECT 
    CASE 
        WHEN aov_decline_pct > 30 THEN 'High Risk (>30% decline)'
        WHEN aov_decline_pct > 15 THEN 'Medium Risk (15-30%)'
        WHEN aov_decline_pct > 0 THEN 'Low Risk (0-15%)'
        ELSE 'No Decline'
    END AS aov_risk_category,
    COUNT(*) AS customer_count,
    ROUND(AVG(aov_decline_pct), 2) AS avg_decline_pct,
    ROUND(AVG(historical_aov), 2) AS avg_historical_aov,
    ROUND(AVG(recent_aov), 2) AS avg_recent_aov
FROM aov_metrics
GROUP BY 1
ORDER BY avg_decline_pct DESC;

-- ============================================================================
-- 7. DEVICE TYPE ANALYSIS
-- ============================================================================

-- Churn by device type
SELECT 
    c.device_type,
    COUNT(DISTINCT c.customer_id) AS total_customers,
    SUM(CASE WHEN days_since_purchase > 90 THEN 1 ELSE 0 END) AS churned_customers,
    ROUND(100.0 * SUM(CASE WHEN days_since_purchase > 90 THEN 1 ELSE 0 END) / COUNT(DISTINCT c.customer_id), 2) AS churn_rate_pct,
    ROUND(AVG(CASE WHEN days_since_purchase <= 90 THEN monetary ELSE NULL END), 2) AS active_avg_ltv
FROM (
    SELECT 
        c.customer_id,
        c.device_type,
        CAST('2025-12-31' AS DATE) - CAST(MAX(t.transaction_date) AS DATE) AS days_since_purchase,
        SUM(t.order_value) AS monetary
    FROM customers c
    LEFT JOIN transactions t ON c.customer_id = t.customer_id
    GROUP BY c.customer_id, c.device_type
) AS device_churn
GROUP BY c.device_type
ORDER BY churn_rate_pct DESC;

-- ============================================================================
-- 8. TOP CHURN DRIVERS (Multi-dimensional)
-- ============================================================================

-- Segment + Frequency analysis
SELECT 
    c.segment,
    CASE 
        WHEN freq_count = 1 THEN '1 Purchase (One-time)'
        WHEN freq_count BETWEEN 2 AND 3 THEN '2-3 Purchases'
        WHEN freq_count BETWEEN 4 AND 6 THEN '4-6 Purchases'
        ELSE '7+ Purchases'
    END AS purchase_frequency,
    COUNT(DISTINCT c.customer_id) AS customers,
    SUM(CASE WHEN days_since_purchase > 90 THEN 1 ELSE 0 END) AS churned,
    ROUND(100.0 * SUM(CASE WHEN days_since_purchase > 90 THEN 1 ELSE 0 END) / COUNT(DISTINCT c.customer_id), 2) AS churn_rate_pct,
    ROUND(AVG(CASE WHEN days_since_purchase <= 90 THEN monetary ELSE NULL END), 2) AS active_ltv
FROM (
    SELECT 
        c.customer_id,
        c.segment,
        COUNT(DISTINCT t.transaction_id) AS freq_count,
        CAST('2025-12-31' AS DATE) - CAST(MAX(t.transaction_date) AS DATE) AS days_since_purchase,
        SUM(t.order_value) AS monetary
    FROM customers c
    LEFT JOIN transactions t ON c.customer_id = t.customer_id
    GROUP BY c.customer_id, c.segment
) AS analysis
GROUP BY 1, 2
ORDER BY c.segment, churn_rate_pct DESC;

-- ============================================================================
-- 9. RECOVERY OPPORTUNITY CALCULATION
-- ============================================================================

-- Estimate recovery opportunity if we recover X% of churned customers
SELECT 
    COUNT(DISTINCT customer_id) AS churned_customers,
    ROUND(AVG(ltv), 2) AS avg_ltv_per_churned,
    ROUND(SUM(ltv), 2) AS total_ltv_lost,
    ROUND(0.20 * COUNT(DISTINCT customer_id) * AVG(ltv), 2) AS recovery_at_20pct,
    ROUND(0.30 * COUNT(DISTINCT customer_id) * AVG(ltv), 2) AS recovery_at_30pct,
    ROUND(0.50 * COUNT(DISTINCT customer_id) * AVG(ltv), 2) AS recovery_at_50pct
FROM (
    SELECT 
        c.customer_id,
        SUM(t.order_value) AS ltv
    FROM customers c
    LEFT JOIN transactions t ON c.customer_id = t.customer_id
    WHERE CAST('2025-12-31' AS DATE) - CAST(MAX(t.transaction_date) AS DATE) > 90
    GROUP BY c.customer_id
) AS churned_analysis;

-- ============================================================================
-- 10. SEASONALITY & TRENDS
-- ============================================================================

-- Monthly churn rate trend
SELECT 
    DATE_TRUNC('month', DATE_ADD(CAST('2025-12-31' AS DATE), INTERVAL -m MONTH))::DATE AS analysis_month,
    COUNT(DISTINCT c.customer_id) AS total_customers,
    SUM(CASE WHEN days_since_purchase > 90 THEN 1 ELSE 0 END) AS churned_customers,
    ROUND(100.0 * SUM(CASE WHEN days_since_purchase > 90 THEN 1 ELSE 0 END) / COUNT(DISTINCT c.customer_id), 2) AS churn_rate_pct
FROM (
    SELECT 
        c.customer_id,
        DATEDIFF('day', MAX(t.transaction_date), DATE_ADD(CAST('2025-12-31' AS DATE), INTERVAL -m MONTH)) AS days_since_purchase
    FROM customers c, GENERATE_SERIES(0, 36) AS m
    LEFT JOIN transactions t ON c.customer_id = t.customer_id 
        AND t.transaction_date < DATE_ADD(CAST('2025-12-31' AS DATE), INTERVAL -m MONTH)
    GROUP BY c.customer_id
) AS trends
GROUP BY 1
ORDER BY analysis_month DESC;

-- =============================================================================
-- END OF VALIDATION QUERIES
-- =============================================================================
