import pandas as pd
import numpy as np
from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.analytics import analytics_bp
from app.models import Task


@analytics_bp.route("/summary", methods=["GET"])
@jwt_required()
def summary():
    user_id = int(get_jwt_identity())
    tasks = Task.query.filter_by(user_id=user_id).all()

    if not tasks:
        return jsonify({
            "total_tasks": 0,
            "completed_tasks": 0,
            "pending_tasks": 0,
            "in_progress_tasks": 0,
            "completion_percentage": 0.0,
            "priority_breakdown": {"low": 0, "medium": 0, "high": 0},
            "status_breakdown": {"pending": 0, "in_progress": 0, "completed": 0},
            "avg_tasks_per_day": 0.0,
            "most_common_priority": "N/A",
        }), 200

    # ── Build DataFrame ────────────────────────────────────────────────────────
    df = pd.DataFrame([t.to_dict() for t in tasks])
    df["created_at"] = pd.to_datetime(df["created_at"])

    # ── Core counts ───────────────────────────────────────────────────────────
    total = len(df)
    status_counts = df["status"].value_counts()
    completed = int(status_counts.get("completed", 0))
    pending = int(status_counts.get("pending", 0))
    in_progress = int(status_counts.get("in_progress", 0))

    completion_pct = float(np.round((completed / total) * 100, 2))

    # ── Priority breakdown ─────────────────────────────────────────────────────
    priority_counts = df["priority"].value_counts().to_dict()
    priority_breakdown = {
        "low": int(priority_counts.get("low", 0)),
        "medium": int(priority_counts.get("medium", 0)),
        "high": int(priority_counts.get("high", 0)),
    }

    # ── Status breakdown ──────────────────────────────────────────────────────
    status_breakdown = {
        "pending": pending,
        "in_progress": in_progress,
        "completed": completed,
    }

    # ── Tasks per day (NumPy mean) ─────────────────────────────────────────────
    daily_counts = df.groupby(df["created_at"].dt.date).size().values
    avg_per_day = float(np.round(np.mean(daily_counts), 2))

    # ── Most common priority ───────────────────────────────────────────────────
    most_common_priority = df["priority"].mode()[0] if not df.empty else "N/A"

    # ── Tasks created in last 7 days ───────────────────────────────────────────
    now = pd.Timestamp.utcnow().tz_localize(None)
    week_ago = now - pd.Timedelta(days=7)
    recent_tasks = int(df[df["created_at"].dt.tz_localize(None) >= week_ago].shape[0])

    return jsonify({
        "total_tasks": total,
        "completed_tasks": completed,
        "pending_tasks": pending,
        "in_progress_tasks": in_progress,
        "completion_percentage": completion_pct,
        "priority_breakdown": priority_breakdown,
        "status_breakdown": status_breakdown,
        "avg_tasks_per_day": avg_per_day,
        "most_common_priority": most_common_priority,
        "tasks_last_7_days": recent_tasks,
    }), 200

@analytics_bp.route("/insights", methods=["GET"])
@jwt_required()
def insights():
    user_id = int(get_jwt_identity())
    tasks = Task.query.filter_by(user_id=user_id).all()
    
    if not tasks:
        return jsonify({
            "velocity": 0,
            "longest_streak": 0,
            "overdue_count": 0,
            "tips": ["Add some tasks to get insights!"]
        }), 200

    df = pd.DataFrame([t.to_dict() for t in tasks])
    
    now = pd.Timestamp.utcnow().tz_localize(None)
    overdue_count = 0
    if "due_date" in df.columns:
        df["due_date"] = pd.to_datetime(df["due_date"])
        overdue_df = df[(df["status"] != "completed") & (df["due_date"].notna()) & (df["due_date"] < now)]
        overdue_count = len(overdue_df)

    week_ago = now - pd.Timedelta(days=7)
    df["updated_at"] = pd.to_datetime(df["updated_at"])
    velocity = len(df[(df["status"] == "completed") & (df["updated_at"] >= week_ago)])
    
    completed_df = df[df["status"] == "completed"].copy()
    longest_streak = 0
    if not completed_df.empty:
        completed_df["date"] = completed_df["updated_at"].dt.date
        unique_dates = completed_df["date"].drop_duplicates().sort_values().tolist()
        
        current_streak = 1
        max_streak = 1
        for i in range(1, len(unique_dates)):
            if (unique_dates[i] - unique_dates[i-1]).days == 1:
                current_streak += 1
                max_streak = max(max_streak, current_streak)
            else:
                current_streak = 1
        longest_streak = max_streak

    tips = []
    if overdue_count > 0:
        tips.append(f"You have {overdue_count} overdue task(s). Try tackling them first!")
    if velocity > 5:
        tips.append("Great job! You have a high task completion velocity this week.")
    elif velocity == 0:
        tips.append("You haven't completed any tasks recently. Let's get started!")
    if longest_streak >= 3:
        tips.append(f"You are on fire! Your longest streak is {longest_streak} days.")
    
    if not tips:
        tips.append("Keep up the good work! You are staying on top of your tasks.")

    return jsonify({
        "velocity": velocity,
        "longest_streak": longest_streak,
        "overdue_count": overdue_count,
        "tips": tips
    }), 200
