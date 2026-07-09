# Task-10-superstore-streamlit-dashboard
Interactive Streamlit BI dashboard for the Global Superstore dataset — filterable by Region, Category, Sub-Category &amp; Segment, with live KPIs (Sales, Profit, Orders) and Top 5 Customers analysis. 

# Interactive Business Dashboard in Streamlit
## Objective
Develop an interactive dashboard for analyzing sales, profit, and segment-wise 
performance, so business stakeholders can self-serve answers by filtering the data 
themselves instead of waiting on one-off analyst reports.

## Dataset
Global Superstore Dataset — order-level records for a global retailer spanning 
multiple markets (US, APAC, EU, LATAM, EMEA, Africa, Canada), with sales, profit, 
discount, and shipping details for every order line (2011–2014).

## Approach
- Loaded and explored the dataset, checking data types, missing values, and 
  duplicate rows
- Cleaned the data: removed duplicates, filled missing `Ship Mode` values, filtered 
  out invalid (zero/negative) sales rows
- Derived analysis-ready columns: `Year`, `YearMonth` (for trend charts), and 
  `Profit Margin`
- Performed exploratory analysis in the notebook (monthly trend, sales by region, 
  profit by sub-category, segment performance, top 5 customers, discount-vs-margin) 
  to inform the dashboard's design
- Built a full **Streamlit dashboard** (`app.py`) with:
  - **Sidebar filters:** Region, Category, Sub-Category (dynamically scoped to the 
    selected Category), plus Segment and Year Range
  - **KPI cards:** Total Sales, Total Profit (with margin %), Total Orders, 
    Avg Discount
  - **Charts:** monthly Sales & Profit trend, Sales by Region (donut), Profit by 
    Sub-Category, Sales & Profit by Segment, and **Top 5 Customers by Sales**
  - **Extras:** a discount-vs-profit-margin insight chart, reset-filters button, 
    expandable raw data view with CSV download

## Results & Findings
- Sales and profit both show a clear multi-year upward trend with visible seasonal 
  peaks
- Profitability varies sharply by sub-category — some sub-categories carry strong 
  sales volume but weak or negative margins
- **Deep discounts erode margin non-linearly:** average profit margin drops sharply 
  once discounts exceed ~30%, often turning profitable orders into losses — the 
  single most actionable insight the dashboard surfaces

## Business Recommendations
- Use the dashboard in regional/category review meetings for self-serve analysis
- Flag sub-categories or discount bands with consistently negative margin for a 
  pricing policy review
- Track the Top 5 Customers list over time to catch early signs of a key account's 
  declining spend

## Tools & Libraries
Python · pandas · numpy · matplotlib · seaborn (notebook/EDA) · Streamlit · Plotly 
(dashboard)

## Repository Structure
├── Task10_Superstore_Dashboard_Streamlit.ipynb   # Data cleaning + exploratory analysis notebook
├── app.py                             # Streamlit dashboard application
├── Global_Superstore.csv              # Dataset
├── requirements.txt
└── README.md

## How to Run

**Notebook (data prep & analysis):**
```bash
jupyter notebook Task10_Superstore_Dashboard_Streamlit.ipynb
```

**Dashboard (the actual interactive app):**
```bash
pip install -r requirements.txt
streamlit run app.py
```
This opens the dashboard in your browser at `http://localhost:8501`.

## Skills Demonstrated
Business Intelligence (BI) dashboarding · data storytelling · user interactivity 
with Streamlit · visual KPI analysis

## Author

**Samaa Shafqat**

Data Science & Analytics Internship Project
