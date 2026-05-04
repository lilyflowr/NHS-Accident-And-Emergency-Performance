🏥 NHS A&E Performance & Patient Wait Time Analysis
## Dashboard Preview
![Dashboard Summary](outputs/charts/09_dashboard_summary.png)

📋 Project Overview
An exploratory data analysis of 24 months of NHS England Accident & Emergency (A&E) data, examining the 4-hour wait time target performance across all NHS trusts. This project identifies seasonal patterns, underperforming trusts, and provides actionable recommendations for resource allocation.

Author: Ibinabo Adiela
Date: 2026
Domain: Healthcare Analytics

❓ Business Questions
Is the NHS consistently meeting the 4-hour A&E target? (Spoiler: No)
Do winter months really cause worse performance? (Winter pressures hypothesis)
Which trusts are consistently underperforming — and why?
Is there a relationship between attendance volume and performance?
What actionable recommendations can be made?
📊 Key Findings

* National average 4-hour performance was 74.4%, well below the 95% target and below the 78% new standard.
* Only 0 out of 24 months nationally met the 95% target.
* Winter pressures confirmed: performance drops 2.7pp (Winter: 73.0% vs Summer: 75.7%).
* 14,163,863 patients breached the 4-hour target over the analysis period.
* Only 68 out of 207 trusts (33%) averaged ≥95%.
* 1,103,382 patients waited >12 hours from decision-to-admit — a critical patient safety concern.
🛠️ Tools & Technologies
Tool	Purpose
Python	Data cleaning, analysis, and visualization
Pandas / NumPy	Data manipulation and statistical analysis
Matplotlib / Seaborn	Publication-quality visualizations
Tableau / Power BI	Interactive dashboard (link below)
Git / GitHub	Version control and portfolio hosting
📁 Project Structure
text

project_1_nhs_ae_eda/
│
├── 01_load_and_inspect.py
├── 02_clean_data.py
├── 03_descriptive_stats.pys
├── 04_visualize.py     
├── README.md    
│
├── data/
│   ├── raw/
│   │   └── monthly/
│   └── processed/
│       ├── 01_combined_raw.csv
│       ├── 02_clean_trust_data.csv
│       ├── 02_clean_national_summary.csv
│       ├── 03_trust_summary.csv
│       └── 03_key_findings.txt
│
└── outputs/
    └── charts/
        ├── 01_performance_trend.png
        ├── 02_attendance_trend.png
        ├── 03_seasonal_heatmap.png
        ├── 04_trust_distribution.png
        ├── 05_top_bottom_trusts.png
        ├── 06_scatter_volume_performance.png
        ├── 07_seasonal_comparison.png
        ├── 08_long_waits_trend.png
        └── 09_dashboard_summary.png
📈 Visualizations
1. National Performance Trend
Performance Trend

2. Seasonal Heatmap
Seasonal Heatmap

3. Trust Performance Distribution
Trust Distribution

4. Volume vs Performance
Scatter Plot

💡 Recommendations
Pre-allocate resources in October to prepare for the winter surge (Dec-Feb)
Focus improvement efforts on the bottom 10 underperforming trusts
Investigate high-volume, low-performance trusts for capacity vs demand mismatch
Consider the 78% target as an interim milestone before reaching 95%
🔗 Data Source
NHS England — A&E Attendances and Emergency Admissions

## 📥 Data Source & Reproduction

Data was sourced from [NHS England A&E Statistics](https://www.england.nhs.uk/statistics/statistical-work-areas/ae-waiting-times-and-activity/).

To reproduce this analysis:
1. Download the 24 monthly "AE-by-provider" XLS files (April 2024 – March 2026)
2. Place them in the `data/` folder
3. Run the scripts in order:

📬 Contact
Email: ibadiela@gmail.com
LinkedIn: Ibinabo Adiela
Portfolio: [[YOUR_PORTFOLIO_URL](https://ibinaboadiela.vercel.app/case-studies.htm)]