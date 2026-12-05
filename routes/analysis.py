
from flask import Blueprint, render_template, session

from db import query_all
from routes.auth import login_required

analysis_bp = Blueprint("analysis", __name__)


@analysis_bp.route("/analysis")
@login_required
def analysis():

    user_id = session["user_id"]

    # 1. Get stress history
    stress_records = query_all(
        """
        SELECT record_date, stress_level, mood, sleep_hours
        FROM stress_records
        WHERE user_id = %s
        ORDER BY record_date ASC
        """,
        (user_id,)
    )

    # 2. Get common stress triggers
    trigger_data = query_all(
        """
        SELECT st.trigger_name, COUNT(*) AS total
        FROM stress_triggers st
        JOIN stress_records sr
        ON st.record_id = sr.id
        WHERE sr.user_id = %s
        GROUP BY st.trigger_name
        ORDER BY total DESC
        """,
        (user_id,)
    )

    # 3. Prepare data for charts
    chart_dates = [
        str(record["record_date"])
        for record in stress_records
    ]

    stress_values = [
        record["stress_level"]
        for record in stress_records
    ]

    sleep_values = [
        float(record["sleep_hours"])
        for record in stress_records
    ]

    trigger_labels = [
        trigger["trigger_name"]
        for trigger in trigger_data
    ]

    trigger_values = [
        trigger["total"]
        for trigger in trigger_data
    ]

    # 4. Send data to HTML
    return render_template(
        "analysis.html",
        stress_records=stress_records,
        trigger_data=trigger_data,
        chart_dates=chart_dates,
        stress_values=stress_values,
        sleep_values=sleep_values,
        trigger_labels=trigger_labels,
        trigger_values=trigger_values
    )
