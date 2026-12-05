from routes.analysis import analysis_bp
from routes.recommendations import recommendations_bp
from routes.assessment import assessment_bp
from flask import Flask, render_template, jsonify, session
from datetime import date
from config import Config
from db import query_one, query_all
from routes.auth import auth_bp, login_required

# Create Flask application
app = Flask(__name__)

# Load configuration
app.config.from_object(Config)

# Register authentication routes
app.register_blueprint(auth_bp)
app.register_blueprint(assessment_bp)
app.register_blueprint(analysis_bp)
app.register_blueprint(recommendations_bp)
# Home page
@app.route("/")
def home():
    return render_template("base.html")


# Database check
@app.route("/db-check")
def db_check():
    row = query_one("SELECT COUNT(*) AS n FROM recommendations")
    return jsonify(status="ok", recommendations=row["n"])


# User dashboard
@app.route("/dashboard")
@login_required
def dashboard():

    user_id = session["user_id"]

    # Get today's assessment
    today_record = query_one(
        """
        SELECT stress_level, mood, sleep_hours, record_date
        FROM stress_records
        WHERE user_id = %s AND record_date = %s
        """,
        (user_id, date.today())
    )

    # Calculate average stress
    average_data = query_one(
        """
        SELECT ROUND(AVG(stress_level), 1) AS average_stress
        FROM stress_records
        WHERE user_id = %s
        """,
        (user_id,)
    )

    # Get recent assessment history
    recent_records = query_all(
        """
        SELECT record_date, stress_level, mood, sleep_hours
        FROM stress_records
        WHERE user_id = %s
        ORDER BY record_date DESC
        LIMIT 7
        """,
        (user_id,)
    )

    average_stress = average_data["average_stress"]

    return render_template(
        "dashboard.html",
        today_record=today_record,
        average_stress=average_stress,
        recent_records=recent_records
    )


# Display available routes
print(app.url_map)


# Run application
if __name__ == "__main__":
    app.run(debug=True)
