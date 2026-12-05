"""
Sidebar Filter Component for EduPro Streamlit Dashboard.
Supports dynamic multi-select filtering, date range selection, and one-click reset.
"""
import streamlit as st
import pandas as pd


def render_sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.markdown("## 🎓 EduPro Analytics Filters")
    st.sidebar.caption("Filter learner segments, courses, teachers, and transaction dates.")

    age_options = ["15-17 (Youth)", "18-25 (Young Adults)", "26-35 (Early Career)"]
    gender_options = sorted(df["LearnerGender"].unique().tolist())
    category_options = sorted(df["CourseCategory"].unique().tolist())
    level_options = ["Beginner", "Intermediate", "Advanced"]
    type_options = sorted(df["CourseType"].unique().tolist())
    expertise_options = sorted(df["Expertise"].unique().tolist())

    min_date = df["TransactionDate"].min().date()
    max_date = df["TransactionDate"].max().date()

    # Reset button logic
    if st.sidebar.button("🔄 Reset All Filters", use_container_width=True):
        st.session_state["age_filter"] = age_options
        st.session_state["gender_filter"] = gender_options
        st.session_state["cat_filter"] = category_options
        st.session_state["lvl_filter"] = level_options
        st.session_state["type_filter"] = type_options
        st.session_state["exp_filter"] = expertise_options
        st.session_state["date_filter"] = (min_date, max_date)

    selected_ages = st.sidebar.multiselect(
        "Age Group", options=age_options, default=age_options, key="age_filter"
    )
    selected_genders = st.sidebar.multiselect(
        "Learner Gender", options=gender_options, default=gender_options, key="gender_filter"
    )
    selected_categories = st.sidebar.multiselect(
        "Course Category", options=category_options, default=category_options, key="cat_filter"
    )
    selected_levels = st.sidebar.multiselect(
        "Course Level", options=level_options, default=level_options, key="lvl_filter"
    )
    selected_types = st.sidebar.multiselect(
        "Course Type (Free / Paid)", options=type_options, default=type_options, key="type_filter"
    )
    selected_expertise = st.sidebar.multiselect(
        "Teacher Expertise", options=expertise_options, default=expertise_options, key="exp_filter"
    )
    selected_dates = st.sidebar.date_input(
        "Transaction Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="date_filter",
    )

    if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
        start_date, end_date = selected_dates
    else:
        start_date, end_date = min_date, max_date

    filtered = df[
        (df["AgeGroup"].isin(selected_ages))
        & (df["LearnerGender"].isin(selected_genders))
        & (df["CourseCategory"].isin(selected_categories))
        & (df["CourseLevel"].isin(selected_levels))
        & (df["CourseType"].isin(selected_types))
        & (df["Expertise"].isin(selected_expertise))
        & (df["TransactionDate"].dt.date >= start_date)
        & (df["TransactionDate"].dt.date <= end_date)
    ].copy()

    return filtered
