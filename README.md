# Zippto Night Owl

## Are late-night orders making or losing money?

**By:** Kandula Sravani  
**Track:** Data Analyst (Gen AI) - Build  
**Dashboard:** https://zippto-night-owl-sravani.streamlit.app/  
**Report:** [report/zippto_report.md](report/zippto_report.md)

## Main answer

Customers are using night delivery, but it is losing money today.

Night orders lose **Rs 24.36 per order** after including the fixed cost of keeping stores open at night. Day orders earn **Rs 94.88 per order**.

My recommendation is: **do not expand night delivery now. First reduce the night cost or increase night order volume.**

## What I did

- Cleaned the order data before calculating answers.
- Removed **3,702 duplicate rows**.
- Converted **102,224 legacy UTC rows** to IST.
- Corrected city spelling mistakes.
- Removed test orders.
- Attached refunds to the original orders.
- Answered the 12 business questions in Python and SQL.
- Checked unit economics by city and hour band.
- Checked the free-delivery experiment with conversion, frequency, AOV, margin, confidence intervals and weekly novelty.
- Built a Streamlit dashboard with filters and drill-down.

## Important results

- Final delivered orders: **316,981**
- Since-launch delivered orders: **173,726**
- Night share since launch: **16.89%**
- Night AOV: **Rs 475.08**
- Day AOV: **Rs 575.30**
- Night on-time: **80.31%**
- Day on-time: **66.58%**
- Night margin: **-Rs 24.36 per order**
- Day margin: **+Rs 94.88 per order**
- Free-delivery lift: **+14.85%** night orders per assigned user
- Free-delivery margin change: **-Rs 12.73 per assigned user**

Free delivery increased orders, but it did not clearly bring new night users, AOV was almost the same, and the lift faded to almost 0% by week 8. So I would not continue free delivery for everyone.

## Files in this project

- `notebooks/zippto_analysis.ipynb` - main Python analysis notebook
- `sql/zippto_queries.sql` - SQL queries for the 12 questions
- `dashboard/app.py` - Streamlit dashboard code
- `report/zippto_report.md` - full report with CFO memo and AI judgment
- `outputs/` - answer tables, experiment tables, charts and dashboard summary data
- `requirements.txt` - Python libraries needed for the dashboard

## How to run the dashboard locally

Install the libraries: `pip install -r requirements.txt`

Run the dashboard: `streamlit run dashboard/app.py`

## Data note

The raw data files are not uploaded to GitHub. The dashboard uses `outputs/dashboard_data.csv`, a small summary file created from the cleaned since-launch orders. It has **384 rows** and **173,726 orders**, matching the notebook total.
## Bonus checks

I also checked for a day halo and made a simple four-week night-order forecast.

- Night users and non-night users both made **3.44 day orders per user**, so I did not find a clear day halo.
- Night orders are falling by about **51.6 orders per week**. The forecast is **3,436 orders** in the week starting 23 Nov 2026 and **3,281 orders** in the week starting 14 Dec 2026.
- At **-Rs 24.36 margin per night order**, these forecast orders would still lose money.
- Bonus files: `outputs/bonus_day_halo.csv`, `outputs/bonus_forecast.csv` and `outputs/bonus_forecast.png`.

## Final recommendation

Pause expansion, reduce fixed night store cost, open fewer stores where night volume is low, and test free delivery only for selected users or with a minimum order value. Night delivery should grow only after margin per order comes close to zero or becomes positive.