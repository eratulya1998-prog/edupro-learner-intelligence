import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder


def train_retention_model(df: pd.DataFrame) -> dict:
    """Train a baseline repeat-enrollment (>1 course) model from merged EduPro data."""
    user_df = (
        df.sort_values("TransactionDate")
        .groupby("UserID", as_index=False)
        .agg(
            n_courses=("CourseID", "count"),
            age=("LearnerAge", "first"),
            gender=("LearnerGender", "first"),
            first_category=("CourseCategory", "first"),
            first_type=("CourseType", "first"),
            first_level=("CourseLevel", "first"),
        )
    )
    user_df["is_repeat"] = (user_df["n_courses"] > 1).astype(int)

    features = ["age", "gender", "first_category", "first_type", "first_level"]
    X = user_df[features]
    y = user_df["is_repeat"]

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore"),
                ["gender", "first_category", "first_type", "first_level"],
            ),
            ("num", "passthrough", ["age"]),
        ]
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=150, max_depth=6, random_state=42
    )
    model.fit(preprocessor.fit_transform(X_train), y_train)

    probs = model.predict_proba(preprocessor.transform(X_test))[:, 1]
    preds = (probs >= 0.5).astype(int)

    return {
        "total_users": int(len(user_df)),
        "single_course_users": int((user_df["n_courses"] == 1).sum()),
        "repeat_users": int((user_df["n_courses"] > 1).sum()),
        "accuracy": round(float(accuracy_score(y_test, preds)) * 100, 1),
        "roc_auc": round(float(roc_auc_score(y_test, probs)), 3),
    }


def simulate_second_course_lift(single_course_users: int, base_enrollments: int, conversion_pct: float) -> dict:
    """Estimate additional enrollments if a given % of single-course learners take a 2nd course."""
    converted_learners = round(single_course_users * (conversion_pct / 100.0))
    projected_total = base_enrollments + converted_learners
    lift_pct = (converted_learners / base_enrollments * 100.0) if base_enrollments else 0.0
    return {
        "converted_learners": int(converted_learners),
        "additional_enrollments": int(converted_learners),
        "projected_total_enrollments": int(projected_total),
        "lift_pct": round(float(lift_pct), 2),
    }