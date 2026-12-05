
from flask import Blueprint, render_template, session

from db import query_one, query_all
from routes.auth import login_required

recommendations_bp = Blueprint(
    "recommendations",
    __name__
)


@recommendations_bp.route("/recommendations")
@login_required
def recommendations():

    user_id = session["user_id"]

    # 1. Get the latest assessment
    latest_record = query_one(
        """
        SELECT id, record_date, stress_level, mood, sleep_hours
        FROM stress_records
        WHERE user_id = %s
        ORDER BY record_date DESC, id DESC
        LIMIT 1
        """,
        (user_id,)
    )

    # If the user has not submitted an assessment
    if not latest_record:
        return render_template(
            "recommendations.html",
            record=None,
            recommendations=[],
            selected_triggers=[]
        )

    # 2. Get triggers from the latest assessment
    trigger_rows = query_all(
        """
        SELECT trigger_name
        FROM stress_triggers
        WHERE record_id = %s
        """,
        (latest_record["id"],)
    )

    selected_triggers = [
        row["trigger_name"]
        for row in trigger_rows
    ]

    # 3. Get all recommendations from MySQL
    all_recommendations = query_all(
        """
        SELECT id, title, description, category,
               min_level, max_level, trigger_name,
               duration_min
        FROM recommendations
        """,
    )

    stress_level = latest_record["stress_level"]
    sleep_hours = float(latest_record["sleep_hours"])
    mood = latest_record["mood"]

    matched_recommendations = []

    # 4. Match recommendations with assessment data
    for item in all_recommendations:

        category = item["category"].lower()
        trigger = item["trigger_name"]

        # Trigger-based recommendations
        if trigger:
            if trigger in selected_triggers:
                matched_recommendations.append(item)

        # Sleep-based recommendations
        elif category == "sleep":
            if sleep_hours < 7:
                matched_recommendations.append(item)

        # Mood-based recommendations
        elif category == "mood":
            if mood in ["Sad", "Anxious"]:
                matched_recommendations.append(item)

        # Stress-level-based recommendations
        elif (
            item["min_level"]
            <= stress_level
            <= item["max_level"]
        ):
            matched_recommendations.append(item)

    # 5. Display recommendations
    return render_template(
        "recommendations.html",
        record=latest_record,
        recommendations=matched_recommendations,
        selected_triggers=selected_triggers
    )
