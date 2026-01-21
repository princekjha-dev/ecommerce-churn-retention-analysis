# Power BI Dashboard Structure - Customer Churn & Retention Analysis

## Dashboard Overview
This document describes the structure and pages for a Power BI dashboard built from the churn analysis data.

---

## Dashboard Pages & KPIs

### **Page 1: Executive Dashboard**
**Purpose**: High-level overview for C-suite executives

**Key Visuals:**
1. **KPI Cards** (Top Section)
   - Total Customers (5,000)
   - Churn Rate (19.74%)
   - Monthly Revenue ($XXX,XXX)
   - Avg Customer LTV ($95)
   - YoY Churn Trend (↓ 2%)

2. **Churn Trend Chart** (Time Series)
   - Line chart: Monthly churn rate (2023-2025)
   - Highlight seasonal patterns
   - Include 3-month moving average

3. **Segment Performance Matrix** (4x4 Grid)
   - X-axis: Churn Rate (0-100%)
   - Y-axis: Avg LTV ($0-$150)
   - Bubble size: Customer count
   - Color: Segment name
   - Segments: Premium, Standard, Budget

4. **Revenue Impact Gauge**
   - Current revenue from active customers
   - Revenue lost from churn
   - Target revenue (with retention improvement)

**Filters:**
- Date range picker (start/end)
- Segment filter (multiselect)
- Country filter

---

### **Page 2: Retention Heatmap & Cohort Analysis**
**Purpose**: Deep dive into cohort retention patterns

**Key Visuals:**
1. **Retention Heatmap** (Main Visual)
   - Rows: Cohorts (signup month)
   - Columns: Months after signup (0-36)
   - Color intensity: Retention % (Red = 0%, Green = 100%)
   - Interactive: Hover for exact retention %

2. **Cohort Retention Curve** (Line Chart)
   - X-axis: Months after signup
   - Y-axis: Retention % (0-100%)
   - Multiple lines: Best / Average / Worst cohorts
   - Highlight typical drop-off points

3. **Cohort Size & Performance** (Table)
   - Columns: Cohort Month, Size, M1%, M3%, M6%, M12%
   - Sorting: By retention or size
   - Conditional formatting: Red (bad) to Green (good)

4. **Retention by Segment** (Bar Chart)
   - Groups: Premium, Standard, Budget
   - Bars: M1, M3, M6, M12 retention
   - Target line: Industry benchmark (40%)

**Interactivity:**
- Click cohort row → filter Page 3 to that cohort
- Highlight cohorts by performance tier

---

### **Page 3: Churn Risk & Segmentation**
**Purpose**: Identify at-risk customers and segments

**Key Visuals:**
1. **Risk Distribution** (Donut Chart)
   - Categories: Low, Medium, High, Critical
   - Display: Customer counts + percentages
   - Color code: Green → Yellow → Orange → Red

2. **Risk Score Distribution** (Histogram)
   - X-axis: Churn Risk Score (0-100)
   - Y-axis: Customer count
   - Overlay: Bell curve of normal distribution
   - Interactive: Brushing to explore specific risk ranges

3. **RFM Segmentation** (Scatter Plot)
   - X-axis: Recency (days)
   - Y-axis: Frequency (purchases)
   - Bubble size: Monetary value
   - Color: RFM Segment (Champions, Loyal, At-Risk, Lost)
   - Quadrant labels

4. **At-Risk Customers Table** (Top 50)
   - Columns: Customer ID, Risk Score, Segment, Days Inactive, AOV Decline %
   - Sorting: By risk score (descending)
   - Drill-through: Click customer → Page 4 (Customer Detail)

**Filters:**
- Risk category (multiselect)
- RFM segment
- Date range

---

### **Page 4: Customer Detail Drill-Through**
**Purpose**: Single customer deep-dive

**Triggered by:**
- Clicking a customer name on Page 3

**Key Visuals:**
1. **Customer Summary Card**
   - Name, ID, Segment, Status (Active/Churned)
   - Join date, Total purchases, LTV
   - Last purchase date, Days inactive

2. **Purchase Timeline** (Timeline/Scatter)
   - X-axis: Date
   - Y-axis: Order value
   - Points: Individual transactions
   - Color: AOV trend (red = declining)
   - Trend line: AOV over time

3. **AOV & Purchase Frequency Trend**
   - Left axis: AOV ($)
   - Right axis: Purchases/month
   - Both as area/line chart
   - Highlight decline points

4. **Customer Engagement Metrics**
   - Key dates table: Signup, 1st purchase, Last purchase, Next scheduled
   - Product categories purchased (list)
   - Device types used (distribution)
   - Payment method preference

---

### **Page 5: Channel & Device Performance**
**Purpose**: Multi-channel churn analysis

**Key Visuals:**
1. **Churn by Device Type** (Bar Chart)
   - X-axis: Device (Mobile, Desktop, App)
   - Y-axis: Churn rate (%)
   - Secondary Y-axis: Customer count (line)
   - Target line: Overall average churn

2. **Device Usage Trends** (Area Chart)
   - X-axis: Month
   - Y-axis: Transaction count
   - Stacked: Mobile, Desktop, App
   - Show device preference shifts

3. **Mobile vs Desktop Funnel** (Funnel Chart)
   - Stages: Signup → 1st Purchase → Repeat (6m) → Repeat (12m) → Active
   - Series: Mobile vs Desktop
   - Show drop-off rates by stage

4. **Device Performance Table**
   - Columns: Device, Customers, Churn %, Avg AOV, Avg LTV
   - Conditional formatting: Churn rates

---

### **Page 6: Geographic & Product Analysis**
**Purpose**: Geographic and product-level churn drivers

**Key Visuals:**
1. **Churn by Country** (Map)
   - Country color: Red (high churn) to Green (low churn)
   - Bubble size: Customer count
   - Tooltip: Country, Churn %, Revenue, Avg LTV

2. **Top/Bottom Markets** (Bar Chart)
   - Horizontal bars: Countries sorted by churn
   - Display: Top 5 highest, Top 5 lowest
   - Labels: Churn % + customer count

3. **Product Category Performance** (Stacked Bar)
   - X-axis: Product category
   - Bars: Churn % vs Retention %
   - Overlay: Revenue ($) on secondary axis

4. **Category Affinity** (Matrix/Heatmap)
   - Rows: Product categories
   - Columns: Customer segments
   - Values: Avg LTV (color-coded)
   - Identify segment-category fits

**Filters:**
- Country (multiselect)
- Product category

---

### **Page 7: Discount & Retention Strategy**
**Purpose**: A/B testing and strategy ROI tracking

**Key Visuals:**
1. **Discount Impact Analysis** (Line Chart)
   - X-axis: Discount % (0%, 10%, 15%, 20%, 25%)
   - Y-axis: Retention rate (%)
   - Series: By segment
   - Show optimal discount point per segment

2. **Retention Improvement Scenarios** (Gauge/KPI)
   - Current churn rate: 19.74%
   - Target churn rate: 15%
   - Potential revenue recovery: $XXX,XXX
   - Achievability score: XX%

3. **Campaign Performance** (Table)
   - Columns: Campaign name, Target segment, Start date, Participants, Retention lift, ROI
   - Sorting: By ROI
   - Status badges: Running, Completed, Planned

4. **A/B Test Results** (Test Results Visual)
   - Control vs Variant retention rates
   - Significance indicator (✓ or ✗)
   - Recommended action

**Interactivity:**
- Input field: Adjust discount % → see impact
- Toggle scenarios: Current vs Target state

---

### **Page 8: Predictive & Automation**
**Purpose**: Advanced analytics and automation readiness

**Key Visuals:**
1. **Churn Prediction Model Performance** (Confusion Matrix)
   - Accuracy %, Precision %, Recall %
   - Shows model reliability

2. **Predicted Churn Next 30/60/90 Days** (KPI + Trend)
   - Predicted churners: XXX customers
   - Confidence score: XX%
   - Trend: vs. historical prediction accuracy

3. **Early Warning Signal Effectiveness** (Waterfall Chart)
   - Showing combination of signals → churn probability
   - Key drivers: AOV decline, longer gaps, etc.

4. **Automation Readiness Dashboard** (Scorecard)
   - Email automation readiness: XX%
   - CRM integration: ✓ Live
   - Real-time scoring: ✓ Active
   - A/B testing framework: ✓ Enabled

---

## Data Flow (Power BI Architecture)

```
Data Sources:
├── CSV Files (customers.csv, transactions.csv)
├── SQL Server (for live refresh)
└── Python script (monthly churn updates)
      ↓
Data Model:
├── Customers table (dim)
├── Transactions table (fact)
├── RFM calculations (calculated table)
└── Risk scoring (calculated column)
      ↓
Dashboard:
└── 8 interactive pages with cross-filtering
```

---

## Navigation Flow

```
Page 1 (Executive) 
  ↓ Click segment
Page 3 (Risk) 
  ↓ Click customer
Page 4 (Customer Detail)

Alternative:
Page 1 → Click timeframe → Page 2 (Cohort Retention)
Page 1 → Click country → Page 6 (Geography)
```

---

## Refresh & Automation

**Data Refresh Schedule:**
- Daily: Transaction updates (last 7 days)
- Weekly: Full refresh (Fridays 6 AM)
- Monthly: Cohort recalculation (1st of month)

**Alerts:**
- Email if churn rate > 22% (threshold alert)
- Slack notification if critical customer at-risk

---

## Recommendations for Power BI Implementation

1. **Use DirectQuery** for transactions table (large volume)
2. **Use Import Mode** for dimension tables
3. **Implement row-level security (RLS)** by region
4. **Enable Q&A feature** for ad-hoc exploration
5. **Create mobile layout** for executive dashboards
6. **Set up automatic refresh** via service principal
7. **Use bookmarks** for preset filter combinations

---

## KPIs to Monitor (Publish to Executive Scorecard)

- Churn Rate (Current Month)
- Cohort Retention (M6)
- Revenue at Risk
- NPS Score (if available)
- Reactivation Rate
- Customer Acquisition Cost (CAC)
- Customer Lifetime Value (CLV)
- Repeat Purchase Rate
