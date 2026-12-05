"""
Data Loading, Validation, and Integration Module for EduPro Analytics.
"""
import pandas as pd
import numpy as np


def load_raw_data(filepath: str) -> dict:
    """Load all four Excel sheets from the EduPro dataset."""
    xls = pd.ExcelFile(filepath)
    expected_sheets = ["Users", "Teachers", "Courses", "Transactions"]
    missing = [s for s in expected_sheets if s not in xls.sheet_names]
    if missing:
        raise ValueError(f"Missing required sheets: {missing}")

    return {
        "users": pd.read_excel(xls, "Users"),
        "teachers": pd.read_excel(xls, "Teachers"),
        "courses": pd.read_excel(xls, "Courses"),
        "transactions": pd.read_excel(xls, "Transactions"),
    }


def validate_data(data: dict) -> dict:
    """Perform schema, primary/foreign key, null, duplicate, and range checks."""
    users = data["users"]
    teachers = data["teachers"]
    courses = data["courses"]
    tx = data["transactions"]

    report = {
        "row_counts": {k: len(v) for k, v in data.items()},
        "null_counts": {k: int(v.isnull().sum().sum()) for k, v in data.items()},
        "duplicate_pk": {
            "Users": int(users["UserID"].duplicated().sum()),
            "Teachers": int(teachers["TeacherID"].duplicated().sum()),
            "Courses": int(courses["CourseID"].duplicated().sum()),
            "Transactions": int(tx["TransactionID"].duplicated().sum()),
        },
        "orphaned_fk": {
            "UserID": int((~tx["UserID"].isin(users["UserID"])).sum()),
            "CourseID": int((~tx["CourseID"].isin(courses["CourseID"])).sum()),
            "TeacherID": int((~tx["TeacherID"].isin(teachers["TeacherID"])).sum()),
        },
        "ranges": {
            "UserAge": (int(users["Age"].min()), int(users["Age"].max())),
            "TeacherExp": (int(teachers["YearsOfExperience"].min()), int(teachers["YearsOfExperience"].max())),
            "TeacherRating": (float(teachers["TeacherRating"].min()), float(teachers["TeacherRating"].max())),
            "CoursePrice": (float(courses["CoursePrice"].min()), float(courses["CoursePrice"].max())),
            "CourseDuration": (float(courses["CourseDuration"].min()), float(courses["CourseDuration"].max())),
            "CourseRating": (float(courses["CourseRating"].min()), float(courses["CourseRating"].max())),
            "TransactionDate": (str(tx["TransactionDate"].min().date()), str(tx["TransactionDate"].max().date())),
        },
    }
    return report


def assign_age_group(age_series: pd.Series) -> pd.Series:
    """Segment learners into meaningful age groups reflecting actual data coverage (15-35)."""
    bins = [14, 17, 25, 35]
    labels = ["15-17 (Youth)", "18-25 (Young Adults)", "26-35 (Early Career)"]
    return pd.cut(age_series, bins=bins, labels=labels)


def prepare_integrated_dataset(filepath: str) -> tuple:
    """
    Clean, standardize, and merge Users, Transactions, Courses, and Teachers
    while stripping PII (Email) and preserving exact transaction grain.
    """
    raw = load_raw_data(filepath)
    validation = validate_data(raw)

    users = raw["users"].copy()
    teachers = raw["teachers"].copy()
    courses = raw["courses"].copy()
    tx = raw["transactions"].copy()

    # Standardize categorical text
    for col in ["Gender"]:
        users[col] = users[col].astype(str).str.strip().str.title()
        teachers[col] = teachers[col].astype(str).str.strip().str.title()

    for col in ["CourseCategory", "CourseType", "CourseLevel"]:
        courses[col] = courses[col].astype(str).str.strip()

    teachers["Expertise"] = teachers["Expertise"].astype(str).str.strip()
    tx["PaymentMethod"] = tx["PaymentMethod"].astype(str).str.strip()
    tx["TransactionDate"] = pd.to_datetime(tx["TransactionDate"])

    # Remove PII Email column before integration
    users_clean = users.drop(columns=["Email"]).copy()
    users_clean["AgeGroup"] = assign_age_group(users_clean["Age"])

    # Rename overlapping Age/Gender columns clearly prior to join
    users_clean = users_clean.rename(columns={"Age": "LearnerAge", "Gender": "LearnerGender"})
    teachers_clean = teachers.rename(columns={"Age": "TeacherAge", "Gender": "TeacherGender"})

    # Left joins anchored on Transactions (10,000 rows)
    df = (
        tx.merge(users_clean, on="UserID", how="left")
        .merge(courses, on="CourseID", how="left")
        .merge(teachers_clean, on="TeacherID", how="left")
    )

    if len(df) != len(tx):
        raise AssertionError("Row count changed after join! Check primary key uniqueness.")

    # Temporal features
    df["Year"] = df["TransactionDate"].dt.year
    df["Month"] = df["TransactionDate"].dt.to_period("M").astype(str)
    df["MonthName"] = df["TransactionDate"].dt.strftime("%b %Y")
    df["MonthNum"] = df["TransactionDate"].dt.month
    df["Quarter"] = df["TransactionDate"].dt.to_period("Q").astype(str)

    return df, users_clean, courses, teachers_clean, validation
