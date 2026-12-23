import csv, io
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from app.db import get_db
from app.services import FEATURES, predict_rul, demo_frame
engines_bp = Blueprint("engines", __name__)

def guard():
    return session.get("user")

@engines_bp.route("/predict", methods=["GET","POST"])
def predict():
    if not guard(): return redirect(url_for("auth.login"))
    result = None
    if request.method == "POST":
        try:
            values = [float(request.form.get(f, 0)) for f in FEATURES]
            rul, health, model = predict_rul(values)
            name = request.form.get("engine_name","Engine-001").strip()[:60] or "Engine-001"
            get_db().execute("INSERT INTO predictions(user_id,engine_name,rul,health,model_name) VALUES(?,?,?,?,?)",
                             (session["user"]["id"],name,rul,health,model))
            get_db().commit()
            result = {"rul":round(rul,1),"health":health,"model":model,"engine":name}
        except Exception as e:
            flash(f"Prediction could not be completed: {e}","error")
    defaults = {f:100 for f in FEATURES}
    return render_template("predict.html", features=FEATURES, defaults=defaults, result=result)

@engines_bp.route("/history")
def history():
    if not guard(): return redirect(url_for("auth.login"))
    rows = get_db().execute("SELECT * FROM predictions WHERE user_id=? ORDER BY id DESC",
                            (session["user"]["id"],)).fetchall()
    return render_template("history.html", rows=rows)

@engines_bp.route("/sample")
def sample():
    if not guard(): return redirect(url_for("auth.login"))
    df = demo_frame(n_engines=1,cycles=75)
    row = df.iloc[-1]
    values = {f:float(row[f]) for f in FEATURES}
    return render_template("predict.html", features=FEATURES, defaults=values, result=None, sample_mode=True)
