from flask import Blueprint, render_template, session, redirect, url_for
from app.db import get_db
from app.services import model_metrics, feature_importance

dashboard_bp = Blueprint("dashboard", __name__)
def login_required():
    return session.get("user")

@dashboard_bp.route("/dashboard")
def home():
    if not login_required(): return redirect(url_for("auth.login"))
    uid = session["user"]["id"]
    db = get_db()
    rows = db.execute("SELECT * FROM predictions WHERE user_id=? ORDER BY id DESC LIMIT 8",(uid,)).fetchall()
    stats = db.execute("""SELECT COUNT(*) total,
      SUM(CASE WHEN health='Critical' THEN 1 ELSE 0 END) critical,
      AVG(rul) avg_rul FROM predictions WHERE user_id=?""",(uid,)).fetchone()
    metrics = model_metrics()
    importance = feature_importance()
    return render_template("dashboard.html", rows=rows, stats=stats, metrics=metrics, importance=importance)
