# Zippto Night Delivery: Business & Experiment Analysis

An end-to-end data analytics project investigating the profitability of midnight grocery delivery and the impact of free delivery incentives.

**Live Dashboard:** https://zippto-night-delivery.streamlit.app/

**GitHub Repository:** https://github.com/Rishabsawlani/zippto-night-delivery

**[View Full Project Report (PDF)](Zippto_Night_Delivery_Final_Report.pdf)**

---

## 1. Business Problem

Zippto, a 10-minute grocery delivery platform, launched a midnight-to-4 AM delivery service across four Indian cities.

The service had been operating for eight weeks when the business question arose:

- Is night delivery financially sustainable?
- Does free delivery encourage customers to order more frequently?
- Does the additional order volume compensate for the lost delivery revenue?
- Should Zippto expand the service, change its pricing, or target incentives more selectively?

The analysis evaluates these questions using operational, financial, and randomized experiment data.

## 2. Project Objectives

The project addresses seven major deliverables:

1. **Data Quality Audit:** Identify and resolve duplicate orders, inconsistent timestamps, city inconsistencies, test orders, and refund records.
2. **Unit Economics:** Calculate contribution margins across operating hours, cities, and day/night periods.
3. **Business Questions:** Investigate 12 business questions covering demand, revenue, profitability, customer behaviour, and operations.
4. **Experiment Analysis:** Evaluate the impact of free delivery using randomized customer assignment and statistical testing.
5. **Interactive Dashboard:** Build a Streamlit dashboard for business performance monitoring and exploration.
6. **CFO Report:** Summarize financial findings and business recommendations.
7. **Analytical Judgment:** Distinguish statistically supported conclusions from descriptive observations and limitations.

## 3. Key Findings

### Night Delivery Economics

| Metric | Day | Night |
|---|---:|---:|
| Delivered Orders | 144,383 | 29,343 |
| Average Order Value | ₹575.30 | ₹475.08 |
| On-Time Delivery | 66.58% | 80.31% |
| Contribution Margin / Order (fully loaded) | ₹97.17 | -₹21.52 |

**Key observation:** Night delivery generated positive variable contribution margin, but the additional fixed store operating costs made the overall night operation unprofitable during the analysis period.

- Night variable contribution margin: ₹1,429,286.57
- Night fixed store costs: ₹2,060,800
- Night fully loaded contribution margin: **-₹631,513.43**

### Free Delivery Experiment

The experiment included 42,000 randomly assigned customers:

- Control group: 20,902 customers
- Free delivery group: 21,098 customers

| Metric | Control | Free Delivery |
|---|---:|---:|
| Night Orders per Assigned User | 0.6501 | 0.7467 |
| Contribution Margin per User | ₹40.30 | ₹27.82 |
| Conversion Rate | 21.18% | 21.53% |

**Key observations:**
- The increase in night-order frequency declined over the eight-week experiment, with the effect no longer statistically         significant in the final weeks.
- Weekly analysis used Holm correction to account for multiple comparisons.
- Free delivery increased night orders per assigned user by approximately **14.86%**.
- The increase in conversion rate was not statistically significant.
- Contribution margin per assigned user decreased by approximately **₹12.48**.
- The additional order volume was insufficient to offset the lost delivery-fee revenue, resulting in lower contribution margin per assigned user.

**Business recommendation:** Avoid a blanket free-delivery rollout. Consider targeted incentives, minimum-order thresholds, and more selective customer segments.

*Experiment contribution margin represents variable contribution margin and excludes shared fixed store costs.*

## 4. Data Quality and Methodology

The analysis began with approximately 340,000 raw order records spanning 16 weeks.

Major data preparation steps included:

- Identifying and removing 3,702 duplicate order IDs.
- Standardizing timestamps to Indian Standard Time (IST).
- Excluding 900 test orders.
- Recovering 96,114 city values using store-level information.
- Retaining refund records in the cleaned dataset while excluding refunded orders from delivered-order metrics where appropriate.
- Preserving negative GMV records as refund-related transactions rather than treating them as ordinary delivered orders.
- Creating a cleaned business dataset for downstream analysis.

The final business dataset contained **335,647 order records**.

### Unit Economics

Net revenue was calculated as:

`0.22 × (GMV − Discount) + Delivery Fee`

Variable contribution margin accounted for:

- Rider costs by operating hour.
- Packaging costs of ₹7 per order.

Fully loaded night contribution margin additionally accounted for fixed store operating costs of ₹2,300 per store-night.

### Experiment Methodology

The free-delivery experiment was evaluated using:

- Random assignment balance checks.
- City distribution checks.
- Customer tenure comparisons.
- Conversion-rate testing.
- Customer-level order frequency comparisons.
- Welch's t-tests and confidence intervals.
- Regression adjustment for city and customer tenure.
- Weekly treatment-effect analysis with Holm multiple-testing correction.

## 5. Interactive Dashboard

Explore the deployed dashboard:

**[Open Zippto Night Delivery Dashboard](https://zippto-night-delivery.streamlit.app/)**

The dashboard contains three main sections:

- **Business Overview:** Orders, GMV, AOV, contribution margin, customer repeat rate, and delivery performance.
- **Unit Economics:** Profitability across operating hours, cities, and day/night periods.
- **Experiment Analysis:** Control versus free-delivery performance, customer-level outcomes, and weekly experiment results.

Global filters support interactive exploration by city, operating hour, experiment week, and experiment group, with filtered KPI summaries and order-level records.

## 6. Final Project Report

**[View Full Project Report (PDF)](Zippto_Night_Delivery_Final_Report.pdf)**

The 19-page report documents the complete project, including:

- Data quality audit and cleaning decisions.
- Business performance and unit economics.
- Day versus night profitability.
- Analysis of the 12 business questions.
- Randomized free-delivery experiment and statistical validation.
- Key findings, limitations, and business recommendations.

## 7. Technology Stack

| Area | Tools |
|---|---|
| Programming | Python |
| Data Manipulation | Pandas, NumPy |
| Statistical Analysis | SciPy, Statsmodels |
| SQL Analysis | DuckDB |
| Visualization | Plotly |
| Interactive Dashboard | Streamlit |
| Analysis Environment | Jupyter Notebook |
| Version Control | Git, GitHub |

## 8. Repository Structure

```text
zippto-night-delivery/
│
├── dashboard/
│   ├── app.py
│   └── utils.py
│
├── data/
│   └── cleaned/
│       ├── city_profitability.csv
│       ├── day_night_profitability.csv
│       ├── experiment_customer_level.csv
│       ├── experiment_summary.csv
│       ├── hourly_profitability.csv
│       ├── orders_business_cleaned.csv
│       ├── weekly_experiment_summary.csv
│       └── weekly_experiment_tests.csv
│
├── notebooks/
│   ├── 01_data_audit_cleaning.ipynb
│   ├── 02_business_analysis.ipynb
│   └── 03_experiment_analysis.ipynb
│
├── .gitignore
├── README.md
├── requirements.txt
└── Zippto_Night_Delivery_Final_Report.pdf
```

## 9. Run Locally

Clone the repository:

```bash
git clone https://github.com/Rishabsawlani/zippto-night-delivery.git
cd zippto-night-delivery
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Launch the dashboard:

```bash
streamlit run dashboard/app.py
```

The dashboard uses the cleaned CSV exports included in the repository.

## 10. Reports and Deliverables

The project includes:

- Three Jupyter notebooks covering data cleaning, business analysis, and experiment evaluation.
- An interactive Streamlit dashboard.
- A final PDF report documenting the findings, methodology, and recommendations.

---

## Final Takeaway

The analysis highlights an important distinction between **growth and profitable growth**.

Free delivery successfully increased night-order frequency, but the resulting contribution margin per customer declined. Meanwhile, night delivery generated positive variable margins but remained unprofitable after fixed store costs.

The evidence supports a more selective approach to night operations and promotional incentives rather than an unconditional expansion or blanket free-delivery strategy.

---

**Project:** Zippto Night Delivery Analytics  
**Author:** Rishab Sawlani  
**GitHub:** https://github.com/Rishabsawlani/zippto-night-delivery  
**Dashboard:** https://zippto-night-delivery.streamlit.app/