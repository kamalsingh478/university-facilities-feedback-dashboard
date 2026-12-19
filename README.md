# University Facilities Feedback & Satisfaction Analysis System

Introduction to Data Science Lab - Project

**Group members:** Mohit Mehrani (02-134241-022), Kamal Singh (02-134241-034)

## Overview
A descriptive data analytics project that organizes student feedback about university facilities,
calculates facility-wise average ratings and satisfaction percentages, and presents the results in an
interactive Streamlit dashboard.

## Live dashboard
https://university-facilities-feedback-dashboard-fevfpwkmd7fwcq459mcuv.streamlit.app/

## Data
- Ratings use a five-point scale (1 = Very Dissatisfied, 5 = Very Satisfied).
- **Satisfaction %** = share of valid ratings of 4 or 5.
- No names or other direct identifiers are stored; responses use a Response ID only.
- **Data note:** the dataset in this repository is a **demonstration dataset**. Semester, study year and
  university values are synthetic, and the ratings come from a different university's survey. It is
  **not** actual Bahria University survey data. *(Remove this note only after replacing the file with real responses.)*
- `Unidentified Facility` is a column whose meaning is not confirmed; the dashboard excludes it by default.

## Files
| File | Purpose |
|---|---|
| `Facilities_Feedback_Analysis_Colab.ipynb` | Data understanding, cleaning, analysis and charts |
| `cleaned_feedback.csv` | Cleaned dataset used by the dashboard |
| `app.py` | Streamlit dashboard |
| `requirements.txt` | Python packages needed to run the app |

## Methodology
1. Load and inspect the data (rows, columns, types, missing values)
2. Clean: trim text, standardize categories, validate ratings (1-5), remove exact duplicates
3. Calculate counts, average ratings and satisfaction % per facility
4. Compare facilities and student groups (groups under 30 responses are hidden)
5. Build and deploy the Streamlit dashboard

## Run locally
```
pip install -r requirements.txt
streamlit run app.py
```

## Tools
Python, Pandas, NumPy, Plotly, Streamlit, Google Colab, GitHub, Streamlit Community Cloud.

## Limitations
Results describe the collected responses only and do not prove cause and effect.
