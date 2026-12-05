"""
Key Performance Indicator (KPI) Calculation Module for EduPro Analytics.
Ensures exact denominators, clear metric definitions, and safe handling of empty subsets.
"""
import pandas as pd


def compute_kpis(df_filtered: pd.DataFrame, users_df: pd.DataFrame, courses_df: pd.DataFrame, teachers_df: pd.DataFrame) -> dict:
    """
    Compute all 10 required KPIs with accurate denominators:
    - Catalog metrics (Total Available Courses, Total Available Teachers, Avg Course Rating, Avg Teacher Rating)
      use unique entities from filtered or master catalogs as appropriate.
    - Transaction metrics use filtered enrollment transactions.
    """
    total_registered_learners = int(users_df["UserID"].nunique())
    total_available_courses = int(courses_df["CourseID"].nunique())
    total_available_teachers = int(teachers_df["TeacherID"].nunique())
    avg_course_rating = float(courses_df["CourseRating"].mean()) if len(courses_df) > 0 else 0.0
    avg_teacher_rating = float(teachers_df["TeacherRating"].mean()) if len(teachers_df) > 0 else 0.0

    total_transactions = int(len(df_filtered))
    active_learners = int(df_filtered["UserID"].nunique()) if total_transactions > 0 else 0

    if total_transactions > 0:
        avg_courses_per_learner = total_transactions / active_learners
        most_popular_category = df_filtered["CourseCategory"].mode().iloc[0]
        most_preferred_level = df_filtered["CourseLevel"].mode().iloc[0]
        free_count = int((df_filtered["CourseType"] == "Free").sum())
        paid_count = int((df_filtered["CourseType"] == "Paid").sum())
        free_pct = (free_count / total_transactions) * 100
        paid_pct = (paid_count / total_transactions) * 100
        free_paid_ratio = f"{free_pct:.1f}% Free / {paid_pct:.1f}% Paid"
    else:
        avg_courses_per_learner = 0.0
        most_popular_category = "N/A"
        most_preferred_level = "N/A"
        free_count = 0
        paid_count = 0
        free_paid_ratio = "0.0% / 0.0%"

    return {
        "total_registered_learners": total_registered_learners,
        "total_transactions": total_transactions,
        "active_learners": active_learners,
        "total_available_courses": total_available_courses,
        "total_available_teachers": total_available_teachers,
        "avg_courses_per_learner": round(avg_courses_per_learner, 2),
        "most_popular_category": most_popular_category,
        "most_preferred_level": most_preferred_level,
        "free_paid_ratio": free_paid_ratio,
        "free_count": free_count,
        "paid_count": paid_count,
        "avg_course_rating": round(avg_course_rating, 2),
        "avg_teacher_rating": round(avg_teacher_rating, 2),
    }

"""
Plotly Analytical Visualizations Module for EduPro Dashboard.
Contains all 12 core visualizations with consistent white & blue styling.
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

BLUE_PALETTE = ["#0F4C81", "#1B6CA8", "#3282B8", "#5FA8D3", "#8ECAE6", "#BBE1FA"]
PRIMARY_BLUE = "#1B6CA8"
DARK_NAVY = "#0F4C81"
ACCENT_TEAL = "#2A9D8F"


def _apply_layout(fig, title: str, xaxis_title: str = "", yaxis_title: str = ""):
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color="#0F4C81")),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(family="Inter, sans-serif", color="#1E293B"),
        xaxis=dict(title=xaxis_title, showgrid=False, linecolor="#CBD5E1"),
        yaxis=dict(title=yaxis_title, gridcolor="#F1F5F9", linecolor="#CBD5E1"),
        margin=dict(l=40, r=30, t=55, b=40),
    )
    return fig


def chart_01_age_histogram(users_df: pd.DataFrame):
    fig = px.histogram(
        users_df,
        x="LearnerAge",
        nbins=21,
        color_discrete_sequence=[PRIMARY_BLUE],
        labels={"LearnerAge": "Learner Age (Years)"},
    )
    fig.update_traces(marker_line_color="white", marker_line_width=1)
    return _apply_layout(fig, "1. Registered Learner Age Distribution (Ages 15–35)", "Age (Years)", "Number of Registered Learners")


def chart_02_gender_donut(df: pd.DataFrame):
    counts = df["LearnerGender"].value_counts().reset_index()
    counts.columns = ["Gender", "Enrollments"]
    fig = px.pie(
        counts,
        names="Gender",
        values="Enrollments",
        hole=0.5,
        color="Gender",
        color_discrete_map={"Female": DARK_NAVY, "Male": "#5FA8D3"},
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    return _apply_layout(fig, "2. Enrollment Participation by Gender")


def chart_03_age_group_enrollments(df: pd.DataFrame):
    order = ["15-17 (Youth)", "18-25 (Young Adults)", "26-35 (Early Career)"]
    counts = df["AgeGroup"].value_counts().reindex(order).dropna().reset_index()
    counts.columns = ["AgeGroup", "Enrollments"]
    fig = px.bar(
        counts,
        x="AgeGroup",
        y="Enrollments",
        text_auto=True,
        color="AgeGroup",
        color_discrete_sequence=[DARK_NAVY, PRIMARY_BLUE, "#5FA8D3"],
    )
    fig.update_layout(showlegend=False)
    return _apply_layout(fig, "3. Enrollment Transactions by Learner Age Group", "Learner Age Group", "Enrollment Transactions")


def chart_04_category_popularity(df: pd.DataFrame):
    counts = df["CourseCategory"].value_counts().reset_index()
    counts.columns = ["CourseCategory", "Enrollments"]
    fig = px.bar(
        counts,
        x="Enrollments",
        y="CourseCategory",
        orientation="h",
        text_auto=True,
        color="Enrollments",
        color_continuous_scale="Blues",
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"}, coloraxis_showscale=False)
    return _apply_layout(fig, "4. Course Category Popularity Ranking", "Enrollment Transactions", "Course Category")


def chart_05_course_level_dist(df: pd.DataFrame):
    order = ["Beginner", "Intermediate", "Advanced"]
    counts = df["CourseLevel"].value_counts().reindex(order).dropna().reset_index()
    counts.columns = ["CourseLevel", "Enrollments"]
    fig = px.bar(
        counts,
        x="CourseLevel",
        y="Enrollments",
        text_auto=True,
        color="CourseLevel",
        color_discrete_sequence=[ACCENT_TEAL, PRIMARY_BLUE, DARK_NAVY],
    )
    fig.update_layout(showlegend=False)
    return _apply_layout(fig, "5. Enrollment Distribution by Course Difficulty Level", "Course Level", "Enrollment Transactions")


def chart_06_age_category_heatmap(df: pd.DataFrame):
    order = ["15-17 (Youth)", "18-25 (Young Adults)", "26-35 (Early Career)"]
    ct = pd.crosstab(df["AgeGroup"], df["CourseCategory"]).reindex(order).dropna(how="all")
    fig = px.imshow(
        ct,
        text_auto=True,
        aspect="auto",
        color_continuous_scale="Blues",
        labels=dict(x="Course Category", y="Age Group", color="Enrollments"),
    )
    return _apply_layout(fig, "6. Age Group vs. Course Category Enrollment Heatmap", "Course Category", "Age Group")


def chart_07_gender_course_level(df: pd.DataFrame):
    order = ["Beginner", "Intermediate", "Advanced"]
    ct = df.groupby(["LearnerGender", "CourseLevel"]).size().reset_index(name="Enrollments")
    fig = px.bar(
        ct,
        x="CourseLevel",
        y="Enrollments",
        color="LearnerGender",
        barmode="group",
        text_auto=True,
        category_orders={"CourseLevel": order},
        color_discrete_map={"Female": DARK_NAVY, "Male": "#5FA8D3"},
    )
    return _apply_layout(fig, "7. Gender Comparison Across Course Difficulty Levels", "Course Level", "Enrollment Transactions")


def chart_08_free_vs_paid(df: pd.DataFrame):
    ct = df.groupby(["CourseCategory", "CourseType"]).size().reset_index(name="Enrollments")
    fig = px.bar(
        ct,
        x="CourseCategory",
        y="Enrollments",
        color="CourseType",
        barmode="stack",
        color_discrete_map={"Free": "#5FA8D3", "Paid": DARK_NAVY},
    )
    fig.update_xaxes(tickangle=-35)
    return _apply_layout(fig, "8. Free vs. Paid Enrollment Split Across Course Categories", "Course Category", "Enrollment Transactions")


def chart_09_monthly_trend(df: pd.DataFrame):
    monthly = df.groupby(["Month", "MonthName"]).size().reset_index(name="Enrollments").sort_values("Month")
    fig = px.line(
        monthly,
        x="MonthName",
        y="Enrollments",
        markers=True,
        text="Enrollments",
        color_discrete_sequence=[DARK_NAVY],
    )
    fig.update_traces(textposition="top center", line=dict(width=3))
    return _apply_layout(fig, "9. Monthly Enrollment Trend (Jan – Dec 2025)", "Month", "Enrollment Transactions")


def chart_10_rating_vs_enrollment(df: pd.DataFrame, courses_df: pd.DataFrame):
    enr = df.groupby("CourseID").size().reset_index(name="Enrollments")
    merged = courses_df.merge(enr, on="CourseID", how="inner")
    fig = px.scatter(
        merged,
        x="CourseRating",
        y="Enrollments",
        color="CourseType",
        size="CourseDuration",
        hover_data=["CourseName", "CourseCategory", "CourseLevel", "CoursePrice"],
        color_discrete_map={"Free": "#3282B8", "Paid": DARK_NAVY},
    )
    return _apply_layout(fig, "10. Course Rating vs. Enrollment Popularity (Sized by Duration)", "Course Rating (1–5)", "Enrollment Transactions")


def chart_11_teacher_expertise(teachers_df: pd.DataFrame, df: pd.DataFrame):
    t_counts = teachers_df["Expertise"].value_counts().reset_index()
    t_counts.columns = ["Expertise", "TeacherCount"]
    enr_counts = df.groupby("Expertise").size().reset_index(name="TotalEnrollments")
    merged = t_counts.merge(enr_counts, on="Expertise", how="left").fillna(0)
    fig = px.bar(
        merged.sort_values("TeacherCount", ascending=True),
        x="TeacherCount",
        y="Expertise",
        orientation="h",
        text_auto=True,
        hover_data=["TotalEnrollments"],
        color="TeacherCount",
        color_continuous_scale="Blues",
    )
    fig.update_layout(coloraxis_showscale=False)
    return _apply_layout(fig, "11. Teacher Distribution by Subject Expertise", "Number of Teachers", "Expertise Domain")


def chart_12_teacher_exp_vs_rating(teachers_df: pd.DataFrame, df: pd.DataFrame):
    enr = df.groupby("TeacherID").size().reset_index(name="Enrollments")
    merged = teachers_df.merge(enr, on="TeacherID", how="left").fillna({"Enrollments": 0})
    fig = px.scatter(
        merged,
        x="YearsOfExperience",
        y="TeacherRating",
        size="Enrollments",
        color="Expertise",
        hover_data=["TeacherName", "Enrollments"],
    )
    return _apply_layout(fig, "12. Teacher Experience vs. Rating (Bubble Size = Associated Enrollments)", "Years of Experience", "Teacher Rating (1–5)")
