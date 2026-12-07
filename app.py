"""
EduPro – Data-Driven Learner Intelligence and Course Preference Analysis
Interactive Streamlit Dashboard Application.
"""
import os
import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.filters import render_sidebar_filters
from src.charts import (
    chart_01_age_histogram,
    chart_02_gender_donut,
    chart_03_age_group_enrollments,
    chart_04_category_popularity,
    chart_05_course_level_dist,
    chart_06_age_category_heatmap,
    chart_07_gender_course_level,
    chart_08_free_vs_paid,
    chart_09_monthly_trend,
    chart_10_rating_vs_enrollment,
    chart_11_teacher_expertise,
    chart_12_teacher_exp_vs_rating,
)
from src.data_loader import prepare_integrated_dataset
from src.kpis import compute_kpis
from src.retention_model import simulate_second_course_lift, train_retention_model

st.set_page_config(
    page_title="EduPro – Learner Intelligence Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Clean White & Blue Theme CSS
st.markdown(
    """
    <style>
        .main { background-color: #FFFFFF; color: #0F172A; }
        div[data-testid="stMetric"] label,
        div[data-testid="stMetric"] label > div,
        div[data-testid="stMetric"] [data-testid="stMetricLabel"] {
            color: #475569 !important;
            font-weight: 600 !important;
            white-space: normal !important;
            overflow: visible !important;
            text-overflow: clip !important;
            line-height: 1.25 !important;
        }
        div[data-testid="stMetricValue"],
        div[data-testid="stMetricValue"] > div {
            color: #0F4C81 !important;
            font-weight: 700 !important;
            font-size: 1.15rem !important;
            white-space: normal !important;
            overflow: visible !important;
            text-overflow: clip !important;
            line-height: 1.25 !important;
            word-break: break-word !important;
        }
        h1, h2, h3 { color: #0F4C81; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def get_data():
    filepath = (
        "data/EduPro Online Platform.xlsx"
        if os.path.exists("data/EduPro Online Platform.xlsx")
        else "EduPro Online Platform.xlsx"
    )
    return prepare_integrated_dataset(filepath)


def render_clean_kpi_card(title: str, value: str, subtitle: str = "") -> None:
    """Render full-text KPI cards without ellipsis truncation."""
    st.markdown(
        f"""
        <div style="
            background:#F8FAFC;
            border:1px solid #CBD5E1;
            border-left:4px solid #1B6CA8;
            border-radius:8px;
            padding:12px 16px;
            min-height:105px;
        ">
            <div style="font-size:12px;color:#475569;font-weight:600;margin-bottom:4px;">{title}</div>
            <div style="font-size:20px;color:#0F4C81;font-weight:700;line-height:1.25;word-break:break-word;">{value}</div>
            <div style="font-size:11.5px;color:#64748B;margin-top:4px;">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


df, users_df, courses_df, teachers_df, val_report = get_data()

# Sidebar Filters & Navigation
filtered_df = render_sidebar_filters(df)

st.sidebar.divider()
section = st.sidebar.radio(
    "📑 Dashboard Navigation",
    [
        "1. Executive Overview",
        "2. Learner Demographics",
        "3. Enrollment Intelligence",
        "4. Course Preference Analysis",
        "5. Teacher Insights",
        "6. Time-Based Trends",
        "7. Detailed Data Explorer",
        "8. Key Findings and Recommendations",
    ],
)

# Header Banner
st.title("🎓 EduPro – Data-Driven Learner Intelligence & Course Preference Analysis")
st.caption("Descriptive & Diagnostic Educational Analytics Platform | Unified Dataset: 3,000 Learners • 60 Courses • 60 Teachers • 10,000 Enrollments")

if len(filtered_df) == 0:
    st.warning("⚠️ No enrollment transactions match the current sidebar filter selections. Click **Reset All Filters** in the sidebar to restore data.")
    st.stop()

kpis = compute_kpis(filtered_df, users_df, courses_df, teachers_df)

# 10 Required KPIs displayed in two structured rows
r1c1, r1c2, r1c3, r1c4, r1c5 = st.columns(5)
r1c1.metric("Total Registered Learners", f"{kpis['total_registered_learners']:,}", help="Unique registered users in Users table (N=3,000)")
r1c2.metric("Total Enrollment Transactions", f"{kpis['total_transactions']:,}", help="Filtered enrollment transaction records")
r1c3.metric("Total Available Courses", f"{kpis['total_available_courses']:,}", help="Unique courses in Courses catalog (N=60)")
r1c4.metric("Total Available Teachers", f"{kpis['total_available_teachers']:,}", help="Unique instructors in Teachers catalog (N=60)")
r1c5.metric("Avg Courses per Learner", f"{kpis['avg_courses_per_learner']:.2f}", help="Filtered Enrollments / Active Learners in Selection")

r2c1, r2c2, r2c3, r2c4, r2c5 = st.columns(5)
r2c1.metric("Most Popular Category", kpis["most_popular_category"], help="Category with highest enrollment count in selection")
r2c2.metric("Most Preferred Level", kpis["most_preferred_level"], help="Difficulty level with highest enrollment count")
r2c3.metric("Free vs. Paid Ratio", kpis["free_paid_ratio"], help="Share of Free vs. Paid enrollment transactions")
r2c4.metric("Average Course Rating", f"{kpis['avg_course_rating']:.2f} / 5.0", help="Mean rating across 60 catalog courses")
r2c5.metric("Average Teacher Rating", f"{kpis['avg_teacher_rating']:.2f} / 5.0", help="Mean rating across 60 catalog instructors")

st.divider()

if section == "1. Executive Overview":
    st.subheader("Executive Overview")
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(chart_03_age_group_enrollments(filtered_df), use_container_width=True, theme=None)
    with c2:
        st.plotly_chart(chart_02_gender_donut(filtered_df), use_container_width=True, theme=None)
    c3, c4 = st.columns(2)
    with c3:
        st.plotly_chart(chart_04_category_popularity(filtered_df), use_container_width=True, theme=None)
    with c4:
        st.plotly_chart(chart_09_monthly_trend(filtered_df), use_container_width=True, theme=None)

elif section == "2. Learner Demographics":
    st.subheader("Learner Demographic Profile")
    st.info("Dataset Coverage Note: Registered learners span ages **15 to 35** (Mean: 24.97, Median: 25.0). No learners aged 36+ exist in the source dataset.")
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(chart_01_age_histogram(users_df), use_container_width=True, theme=None)
    with c2:
        st.plotly_chart(chart_02_gender_donut(filtered_df), use_container_width=True, theme=None)

    st.markdown("### Gender Distribution Within Age Groups (Registered Users)")
    ct_demo = pd.crosstab(users_df["AgeGroup"], users_df["LearnerGender"], margins=True)
    st.dataframe(ct_demo, use_container_width=True)

elif section == "3. Enrollment Intelligence":
    st.subheader("Enrollment Participation & Learner Activity Depth")
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(chart_03_age_group_enrollments(filtered_df), use_container_width=True, theme=None)
    with c2:
        user_freq = filtered_df.groupby("UserID").size().value_counts().sort_index().reset_index()
        user_freq.columns = ["CoursesEnrolled", "LearnerCount"]
        fig_freq = px.bar(
            user_freq,
            x="CoursesEnrolled",
            y="LearnerCount",
            text_auto=True,
            color_discrete_sequence=["#1B6CA8"],
            title="Enrollment Frequency Distribution (Courses Taken per Learner)",
        )
        fig_freq.update_layout(
            template="plotly_white",
            plot_bgcolor="white",
            paper_bgcolor="white",
            font=dict(color="#0F172A"),
            title_font=dict(color="#0F4C81", size=16),
            legend=dict(font=dict(color="#0F172A")),
            xaxis=dict(tickfont=dict(color="#1E293B"), title_font=dict(color="#0F172A")),
            yaxis=dict(tickfont=dict(color="#1E293B"), title_font=dict(color="#0F172A")),
        )
        st.plotly_chart(fig_freq, use_container_width=True, theme=None)

    st.markdown("### Top 10 Most Active Learners (Filtered Selection)")
    top_users = (
        filtered_df.groupby(["UserID", "UserName", "LearnerAge", "LearnerGender", "AgeGroup"], observed=True)
        .size()
        .reset_index(name="TotalEnrollments")
        .sort_values("TotalEnrollments", ascending=False)
        .head(10)
    )
    st.dataframe(top_users, use_container_width=True, hide_index=True)

elif section == "4. Course Preference Analysis":
    st.subheader("Course Category, Difficulty Level & Pricing Preferences")
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(chart_04_category_popularity(filtered_df), use_container_width=True, theme=None)
    with c2:
        st.plotly_chart(chart_05_course_level_dist(filtered_df), use_container_width=True, theme=None)

    st.plotly_chart(chart_06_age_category_heatmap(filtered_df), use_container_width=True, theme=None)

    c3, c4 = st.columns(2)
    with c3:
        st.plotly_chart(chart_07_gender_course_level(filtered_df), use_container_width=True, theme=None)
    with c4:
        st.plotly_chart(chart_08_free_vs_paid(filtered_df), use_container_width=True, theme=None)

    st.plotly_chart(chart_10_rating_vs_enrollment(filtered_df, courses_df), use_container_width=True, theme=None)

elif section == "5. Teacher Insights":
    st.subheader("Teacher Expertise, Experience & Rating Associations")
    st.caption("Note: Metrics represent descriptive associations across catalog teachers and associated enrollments, not causal measures of instructional effectiveness.")
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(chart_11_teacher_expertise(teachers_df, filtered_df), use_container_width=True, theme=None)
    with c2:
        st.plotly_chart(chart_12_teacher_exp_vs_rating(teachers_df, filtered_df), use_container_width=True, theme=None)

    t_summary = (
        filtered_df.groupby(["TeacherID", "TeacherName", "Expertise", "YearsOfExperience", "TeacherRating"])
        .size()
        .reset_index(name="AssociatedEnrollments")
        .sort_values("AssociatedEnrollments", ascending=False)
    )
    st.markdown("### Teacher Directory & Associated Enrollment Volume")
    st.dataframe(t_summary, use_container_width=True, hide_index=True)

elif section == "6. Time-Based Trends":
    st.subheader("Temporal Enrollment Trends (2025)")
    st.plotly_chart(chart_09_monthly_trend(filtered_df), use_container_width=True, theme=None)

    c1, c2 = st.columns(2)
    with c1:
        q_df = filtered_df.groupby("Quarter").size().reset_index(name="Enrollments")
        fig_q = px.bar(q_df, x="Quarter", y="Enrollments", text_auto=True, color_discrete_sequence=["#0F4C81"], title="Quarterly Enrollment Volume")
        fig_q.update_layout(
            template="plotly_white",
            plot_bgcolor="white",
            paper_bgcolor="white",
            font=dict(color="#0F172A"),
            title_font=dict(color="#0F4C81", size=16),
            legend=dict(font=dict(color="#0F172A")),
            xaxis=dict(tickfont=dict(color="#1E293B"), title_font=dict(color="#0F172A")),
            yaxis=dict(tickfont=dict(color="#1E293B"), title_font=dict(color="#0F172A")),
        )
        st.plotly_chart(fig_q, use_container_width=True, theme=None)
    with c2:
        cat_month = filtered_df.groupby(["Month", "CourseCategory"]).size().reset_index(name="Enrollments")
        fig_cm = px.line(cat_month, x="Month", y="Enrollments", color="CourseCategory", title="Monthly Enrollments by Course Category")
        fig_cm.update_layout(
            template="plotly_white",
            plot_bgcolor="white",
            paper_bgcolor="white",
            font=dict(color="#0F172A"),
            title_font=dict(color="#0F4C81", size=16),
            legend=dict(font=dict(color="#0F172A")),
            xaxis=dict(tickfont=dict(color="#1E293B"), title_font=dict(color="#0F172A")),
            yaxis=dict(tickfont=dict(color="#1E293B"), title_font=dict(color="#0F172A")),
        )
        st.plotly_chart(fig_cm, use_container_width=True, theme=None)

elif section == "7. Detailed Data Explorer":
    st.subheader("Consolidated Analytical Dataset Explorer (PII Redacted)")
    st.write(f"Showing **{len(filtered_df):,}** filtered enrollment records (Email addresses excluded for privacy).")
    st.dataframe(filtered_df.head(500), use_container_width=True, hide_index=True)
    csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Filtered Dataset (CSV)",
        data=csv_bytes,
        file_name="edupro_filtered_enrollments.csv",
        mime="text/csv",
    )

elif section == "8. Key Findings and Recommendations":
    st.subheader("Key Analytical Findings & Evidence-Based Recommendations")
    st.markdown(
        """
        ### Major Descriptive Findings
1. **Early-Career & Young Adult Dominance:** Learners aged **26–35** represent **48.20%** of users (1,446) and **47.99%** of enrollments (4,799), followed by **18–25** at **37.37%** of users (3,732 enrollments). No learners aged 36+ appear in the platform dataset.
2. **Balanced Gender Participation:** Female learners account for **50.67%** of registered users (50.78% of enrollments) and Male learners **49.33%** (49.22% of enrollments), demonstrating consistent gender parity across difficulty levels and subjects.
3. **Bimodal Engagement Depth:** While the mean is **3.33 courses per learner**, the median is **1.0**—54.0% of users (1,620) took exactly 1 course, whereas the top 20% power learners (9–16 courses) generated **66.52%** of all enrollments. Zero duplicate `(UserID, CourseID)` re-enrollments exist.
4. **Free Course Accessibility:** Free courses drive **64.03%** (6,403) of total enrollments compared to **35.97%** (3,597) for Paid courses (mean paid transaction amount: **$253.36**).
5. **Category & Difficulty Preferences:** **Data Science (916)** and **Finance (864)** lead enrollment volume, while **Beginner (3,573)** is the most popular difficulty level. Course rating exhibits a weak-to-moderate positive correlation with enrollment count ($r = 0.29$).
6. **Teacher Experience & Rating Association:** Teacher experience correlates positively with teacher rating ($r = 0.60$, $p < 0.001$). Associated enrollments are heavily concentrated among senior instructors such as Yolanda Levine (3,061) and Kimberly Miller (3,025).
7. **Stable Monthly Seasonality:** Enrollments remain steady across 2025 (762–899/month), peaking in **June 2025 (899)** and dipping in **October 2025 (762)**.

        ### Evidence-Based Educational Recommendations
- **Structured Progression Pathways:** Introduce guided multi-course learning tracks to transition the 1,620 single-course learners into second and third enrollments.
- **Catalog Balance Across Difficulty Tiers:** Expand Beginner modules in **Marketing** (currently 0 Beginner enrollments) and Advanced modules in **Programming** and **Artificial Intelligence** (currently 0 Advanced enrollments) to close curriculum gaps.
- **Inclusive Outreach Expansion:** Design targeted community outreach programs for adult learners aged **36+** who are currently unrepresented on the platform.
- **Faculty Mentorship Pairing:** Pair early-career teachers (1–3 years experience) with veteran faculty (15+ years) to share pedagogical practices associated with higher learner ratings.
        """
    )

    st.divider()
    st.subheader("Repeat-Enrollment Baseline & What-If Retention Simulator")
    if filtered_df["UserID"].nunique() >= 10:
        ret_metrics = train_retention_model(filtered_df)
        m1, m2, m3 = st.columns(3)
        with m1:
            render_clean_kpi_card(
                "Single-Course Learners",
                f"{ret_metrics['single_course_users']:,}",
                f"Out of {ret_metrics['total_users']:,} learners",
            )
        with m2:
            render_clean_kpi_card(
                "Baseline Classifier Accuracy",
                f"{ret_metrics['accuracy']}%",
                f"Test ROC-AUC: {ret_metrics['roc_auc']}",
            )
        with m3:
            render_clean_kpi_card(
                "Repeat Learners (>1 Course)",
                f"{ret_metrics['repeat_users']:,}",
                "Multi-course engaged users",
            )

        conv_rate = st.slider(
            "Target % of Single-Course Learners Enrolling in a 2nd Course",
            min_value=5,
            max_value=50,
            value=15,
            step=5,
        )
        sim = simulate_second_course_lift(
            single_course_users=ret_metrics["single_course_users"],
            base_enrollments=len(filtered_df),
            conversion_pct=conv_rate,
        )
        st.success(
            f"At **{conv_rate}% conversion**, **+{sim['additional_enrollments']:,}** new enrollments are projected "
            f"(**+{sim['lift_pct']}%** lift), bringing total enrollments from **{len(filtered_df):,}** to "
            f"**{sim['projected_total_enrollments']:,}**."
        )
    else:
        st.info("Select broader filters with at least 10 unique learners to run the retention model and what-if simulator.")