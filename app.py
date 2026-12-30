"""Lost & Found Management Platform. Start with:  python app.py"""
import hmac
import secrets
from datetime import date, timedelta

import pyodbc
from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for

import config
import db
from routes import admin, auth, claims, inquiries, items, main

app = Flask(__name__)
app.config.update(
    SECRET_KEY=config.get_secret_key(),
    MAX_CONTENT_LENGTH=config.MAX_CONTENT_LENGTH,
    PERMANENT_SESSION_LIFETIME=timedelta(days=7),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)
app.teardown_appcontext(db.close_db)

for module in (main, auth, items, claims, inquiries, admin):
    app.register_blueprint(module.bp)


@app.before_request
def load_user():
    """Find the logged-in user before every page."""
    g.user = None
    if request.endpoint == "static":
        return
    if "user_id" in session:
        g.user = db.query_one(
            "SELECT UserID, Name, Email, Role, CreatedAt FROM dbo.Users "
            "WHERE UserID = ? AND AccountStatus = ?", session["user_id"], "Active")
        if g.user is None:
            session.clear()


@app.before_request
def check_csrf():
    """Every form must send the secret token that we put on the page."""
    if request.method == "POST":
        sent = request.form.get("csrf_token", "")
        if not hmac.compare_digest(sent.encode(), session.get("csrf_token", "").encode()) or not sent:
            abort(400)


@app.context_processor
def template_values():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    unread = 0
    if g.get("user"):
        unread = db.query_one(
            "SELECT COUNT(*) AS Total FROM dbo.Notifications WHERE UserID = ? AND IsRead = 0",
            g.user["UserID"])["Total"]
    return {"csrf_token": session["csrf_token"], "unread": unread, "today": date.today().isoformat()}


@app.template_filter("day")
def format_day(value):
    return f"{value.day} {value:%b %Y}" if value else ""


@app.template_filter("moment")
def format_moment(value):
    return f"{value.day} {value:%b %Y, %I:%M %p}" if value else ""


def error_page(code, title, text):
    return render_template("error.html", code=code, title=title, text=text), code


@app.errorhandler(400)
def bad_request(_error):
    return error_page(400, "This form has expired", "Go back, refresh the page and try again.")


@app.errorhandler(403)
def forbidden(_error):
    return error_page(403, "You cannot open this page", "Your account does not have access to it.")


@app.errorhandler(404)
def not_found(_error):
    return error_page(404, "Page not found", "The item may have been deleted, or the link is wrong.")


@app.errorhandler(413)
def too_large(_error):
    flash("The image is too large. The limit is 5 MB.", "danger")
    return redirect(request.path if request.endpoint in ("items.create", "items.edit") else url_for("main.home"))


@app.errorhandler(db.DatabaseUnavailable)
def database_down(error):
    app.logger.error("Database connection failed: %s", error)
    # A plain page: the normal layout needs the database
    return render_template("db_error.html"), 503


@app.errorhandler(pyodbc.Error)
def database_error(error):
    app.logger.error("Database error: %s", error)
    return render_template("db_error.html"), 500


if __name__ == "__main__":
    app.run(debug=False)
