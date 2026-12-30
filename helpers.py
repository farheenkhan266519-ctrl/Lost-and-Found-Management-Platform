"""Small functions shared by all features."""
import uuid
from datetime import date
from functools import wraps

from flask import abort, flash, g, redirect, request, url_for

import config


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash("Please log in to continue.", "warning")
            target = request.full_path.rstrip("?") if request.method == "GET" else None
            return redirect(url_for("auth.login", next=target))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if g.user["Role"] != "Admin":
            abort(403)
        return view(*args, **kwargs)
    return wrapped


def clean(name):
    return request.form.get(name, "").strip()


def check_text(errors, field, value, label, maximum, minimum=1):
    """Add a message to errors when a text field is empty, short or too long."""
    if not value:
        errors[field] = f"{label} is required."
    elif len(value) < minimum:
        errors[field] = f"{label} must have at least {minimum} characters."
    elif len(value) > maximum:
        errors[field] = f"{label} can have at most {maximum} characters."


def to_date(value):
    try:
        return date.fromisoformat(value or "")
    except ValueError:
        return None


def to_int(value):
    """Return a valid SQL Server INT, or None."""
    try:
        number = int(value)
    except (TypeError, ValueError):
        return None
    return number if 0 < number < 2**31 else None


def save_image(file):
    """Save an uploaded image and return its new name, or None if it is not
    a real JPG, PNG or WEBP. The first bytes are checked, not just the name."""
    head = file.stream.read(12)
    file.stream.seek(0)
    if head.startswith(b"\xff\xd8\xff"):
        extension = "jpg"
    elif head.startswith(b"\x89PNG\r\n\x1a\n"):
        extension = "png"
    elif head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        extension = "webp"
    else:
        return None
    name = f"{uuid.uuid4().hex}.{extension}"
    config.UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    file.save(config.UPLOAD_FOLDER / name)
    return name


def delete_image(name):
    if name:
        (config.UPLOAD_FOLDER / name).unlink(missing_ok=True)
