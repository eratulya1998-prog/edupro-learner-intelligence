"""
Generates high-resolution static Matplotlib/Seaborn charts into outputs/charts/
for use in the Research Paper and Executive Summary.
"""
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from src.data_loader import prepare_integrated_dataset

os.makedirs("outputs/charts", exist_ok=True)
df, users_df, courses_df, teachers_df, _ = prepare_integrated_dataset("data/EduPro Online Platform.xlsx")

sns.set_theme(style="whitegrid", palette=["#0F4C81", "#1B6CA8", "#3282B8", "#5FA8D3", "#2A9D8F"])
plt.rcParams["figure.dpi"] = 180
order_age = ["15-17 (Youth)", "18-25 (Young Adults)", "26-35 (Early Career)"]

# 1. Age Group Enrollments
fig, ax = plt.subplots(figsize=(7, 4))
age_c = df["AgeGroup"].value_counts().reindex(order_age)
bars = ax.bar(age_c.index, age_c.values, color=["#5FA8D3", "#1B6CA8", "#0F4C81"])
ax.bar_label(bars, padding=3, fontsize=9)
ax.set_title("Enrollment Transactions by Learner Age Group", fontweight="bold", color="#0F4C81")
ax.set_ylabel("Enrollments")
plt.tight_layout()
plt.savefig("outputs/charts/01_age_group_enrollments.png")
plt.close()

# 2. Category Popularity
fig, ax = plt.subplots(figsize=(8, 4.5))
cat_c = df["CourseCategory"].value_counts().sort_values()
bars = ax.barh(cat_c.index, cat_c.values, color="#1B6CA8")
ax.bar_label(bars, padding=3, fontsize=8)
ax.set_title("Course Category Popularity Ranking (N = 10,000)", fontweight="bold", color="#0F4C81")
ax.set_xlabel("Enrollments")
plt.tight_layout()
plt.savefig("outputs/charts/02_category_popularity.png")
plt.close()

# 3. Age Group vs Course Category Heatmap
fig, ax = plt.subplots(figsize=(10, 4))
ct = pd.crosstab(df["AgeGroup"], df["CourseCategory"]).reindex(order_age)
sns.heatmap(ct, annot=True, fmt="d", cmap="Blues", ax=ax)
ax.set_title("Age Group vs. Course Category Enrollment Heatmap", fontweight="bold", color="#0F4C81")
plt.xticks(rotation=35, ha="right")
plt.tight_layout()
plt.savefig("outputs/charts/03_age_category_heatmap.png")
plt.close()

# 4. Monthly Trend
fig, ax = plt.subplots(figsize=(9, 4))
m_c = df.groupby("Month").size().sort_index()
ax.plot(m_c.index, m_c.values, marker="o", linewidth=2.5, color="#0F4C81")
for x, y in zip(m_c.index, m_c.values):
    ax.annotate(str(y), (x, y), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=8)
ax.set_title("Monthly Enrollment Trend (Jan – Dec 2025)", fontweight="bold", color="#0F4C81")
ax.set_ylabel("Enrollments")
plt.xticks(rotation=35)
plt.tight_layout()
plt.savefig("outputs/charts/04_monthly_trend.png")
plt.close()

# 5. Teacher Experience vs Rating
fig, ax = plt.subplots(figsize=(7.5, 4.5))
t_enr = df.groupby("TeacherID").size().reset_index(name="Enrollments")
t_m = teachers_df.merge(t_enr, on="TeacherID", how="left")
ax.scatter(t_m["YearsOfExperience"], t_m["TeacherRating"], s=t_m["Enrollments"]/8 + 30, alpha=0.75, color="#1B6CA8", edgecolors="#0F4C81")
ax.set_title("Teacher Experience vs. Rating (Bubble Size = Enrollments)", fontweight="bold", color="#0F4C81")
ax.set_xlabel("Years of Experience")
ax.set_ylabel("Teacher Rating (1–5)")
plt.tight_layout()
plt.savefig("outputs/charts/05_teacher_exp_rating.png")
plt.close()

print("All 5 high-resolution charts exported to outputs/charts/!")