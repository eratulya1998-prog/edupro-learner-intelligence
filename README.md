# 🎓 EduPro – Data-Driven Learner Intelligence & Course Preference Analysis

An end-to-end educational analytics and interactive decision-support dashboard built using **Python, pandas, Plotly, scikit-learn, and Streamlit**. The project unifies learner, course, instructor, and enrollment data to uncover engagement patterns, curriculum gaps, and repeat-enrollment opportunities.

---

## 📌 Project Overview

- **Dataset Scale:** 3,000 registered learners, 60 courses, 60 instructors, and 10,000 enrollment transactions across 4 relational sheets (`Users`, `Courses`, `Teachers`, `Transactions`).
- **Core Capabilities:**
  - Automated relational data integration, validation, and feature engineering (`AgeGroup`, `Quarter`, `Month`).
  - 10 real-time executive KPIs with dynamic multi-attribute filtering.
  - 8-section interactive Streamlit dashboard covering demographics, enrollment depth, course preferences, teacher insights, seasonality, data exploration, and recommendations.
  - Baseline repeat-enrollment classifier (`RandomForestClassifier`) and an interactive **What-If Retention Simulator** to quantify second-course conversion lift.
- **Live Dashboard:** `[Add your deployed Streamlit Cloud URL here]`

---

## 🔍 Key Analytical Findings

1. **Young Adult Learner Concentration:** Learners aged **26–35** account for **48.20%** of users (1,446) and **47.99%** of enrollments (4,799), followed by **18–25** at **37.37%** of users (3,732 enrollments). No learners aged 36+ appear in the source dataset.
2. **Gender Parity:** Female learners represent **50.67%** of users (50.78% of enrollments) and Male learners **49.33%** (49.22% of enrollments), showing balanced participation across subjects and difficulty levels.
3. **Bimodal Engagement Depth:** Average courses per learner is **3.33**, while the median is **1.0**—**54.0%** of learners (1,620) enrolled in only one course, whereas the top 20% power learners (9–16 courses) generated **66.52%** of all enrollments.
4. **Pricing Mix:** Free courses account for **64.03%** (6,403) of enrollments compared to **35.97%** (3,597) for Paid courses.
5. **Subject & Level Preferences:** **Data Science (916)** and **Finance (864)** lead category enrollments, while **Beginner (3,573)** is the most popular difficulty level.
6. **Instructor Experience & Ratings:** Teacher experience shows a moderate-to-strong positive correlation with teacher rating ($r = 0.60, p < 0.001$), with enrollment volume heavily concentrated among senior instructors.
7. **Quantified Retention Opportunity:** Converting **10% to 25%** of the 1,620 single-course learners into a second enrollment projects **+162 to +405 additional enrollments** (**+1.62% to +4.05%** total enrollment lift).

---

## 🛠️ Tech Stack

- **Language:** Python 3.10+
- **Data Processing & Analysis:** `pandas`, `numpy`, `openpyxl`
- **Machine Learning:** `scikit-learn`
- **Visualization & UI:** `plotly`, `streamlit`

---

## 📂 Repository Structure

```text
edupro-learner-intelligence/
├── app.py                     # Main Streamlit dashboard application
├── requirements.txt           # Python dependencies
├── README.md                  # Project documentation
├── data/
│   └── EduPro Online Platform.xlsx
├── dashboard/
│   └── filters.py             # Interactive sidebar filter controls
└── src/
    ├── data_loader.py         # Data loading, cleaning, and relational merging
    ├── kpis.py                # KPI computation module
    ├── charts.py              # Plotly analytical visualizations
    └── retention_model.py     # Repeat-enrollment baseline model & what-if simulator
