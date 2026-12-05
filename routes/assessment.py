
from datetime import date
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session
)

from db import execute, query_one, query_all
from routes.auth import login_required, check_csrf

assessment_bp = Blueprint("assessment", __name__)


@assessment_bp.route("/assessment", methods=["GET", "POST"])
@login_required
def assessment():

    user_id = session["user_id"]
    today = date.today()

    if request.method == "POST":

        check_csrf()

        stress_level = request.form.get("stress_level", type=int)
        mood = request.form.get("mood", "").strip()
        sleep_hours = request.form.get("sleep_hours", type=float)
        triggers = request.form.getlist("triggers")
        notes = request.form.get("notes", "").strip()

        # Validate form data
        if (
            stress_level is None
            or not 1 <= stress_level <= 10
            or mood not in ["Happy", "Calm", "Neutral", "Sad", "Anxious"]
            or sleep_hours is None
            or not 0 <= sleep_hours <= 24
        ):
            flash("Please enter valid assessment details.", "error")
            return redirect(url_for("assessment.assessment"))

        # Find today's existing assessment
        existing_record = query_one(
            """
            SELECT id
            FROM stress_records
            WHERE user_id = %s AND record_date = %s
            """,
            (user_id, today)
        )

        if existing_record:

            # Update existing assessment
            record_id = existing_record["id"]

            execute(
                """
                UPDATE stress_records
                SET stress_level = %s,
                    mood = %s,
                    sleep_hours = %s,
                    notes = %s
                WHERE id = %s AND user_id = %s
                """,
                (
                    stress_level,
                    mood,
                    sleep_hours,
                    notes or None,
                    record_id,
                    user_id
                )
            )

            # Remove old triggers
            execute(
                "DELETE FROM stress_triggers WHERE record_id = %s",
                (record_id,)
            )

            flash("Assessment updated successfully!", "success")

        else:

            # Save a new assessment
            record_id = execute(
                """
                INSERT INTO stress_records
                (user_id, record_date, stress_level, mood, sleep_hours, notes)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    user_id,
                    today,
                    stress_level,
                    mood,
                    sleep_hours,
                    notes or None
                )
            )

            flash("Assessment saved successfully!", "success")

        # Save selected triggers
        allowed_triggers = [
            "Studies", "Work", "Family",
            "Relationships", "Sleep", "Other"
        ]

        for trigger in triggers:
            if trigger in allowed_triggers:
                execute(
                    """
                    INSERT INTO stress_triggers
                    (record_id, trigger_name)
                    VALUES (%s, %s)
                    """,
                    (record_id, trigger)
                )

        return redirect(url_for("dashboard"))

    # Load today's assessment for editing
    record = query_one(
        """
        SELECT id, stress_level, mood, sleep_hours, notes
        FROM stress_records
        WHERE user_id = %s AND record_date = %s
        """,
        (user_id, today)
    )

    selected_triggers = []

    if record:
        trigger_rows = query_all(
            """
            SELECT trigger_name
            FROM stress_triggers
            WHERE record_id = %s
            """,
            (record["id"],)
        )

        selected_triggers = [
            row["trigger_name"] for row in trigger_rows
        ]

    return render_template(
        "assessment.html",
        record=record,
        selected_triggers=selected_triggers
    )
