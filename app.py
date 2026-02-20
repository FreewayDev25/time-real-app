from flask import Flask, render_template, request
from core import compute_weekly_time

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None

    values = {
        "sleep_h_per_night": "",
        "work_h_per_week": "",
        "incompressible_h_per_week": "",
        "fixed_constraints_h_per_week": "0",
    }

    if request.method == "POST":
        try:
            sleep = float(request.form.get("sleep_h_per_night", 0))
            work = float(request.form.get("work_h_per_week", 0))
            incompressible = float(request.form.get("incompressible_h_per_week", 0))
            fixed = float(request.form.get("fixed_constraints_h_per_week", 0))

            result = compute_weekly_time(sleep, work, incompressible, fixed)

            values = {
                "sleep_h_per_night": sleep,
                "work_h_per_week": work,
                "incompressible_h_per_week": incompressible,
                "fixed_constraints_h_per_week": fixed,
            }

        except ValueError as e:
            error = str(e)

    return render_template("index.html", result=result, error=error, values=values)


if __name__ == "__main__":
    app.run(debug=False)