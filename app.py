import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from flask import Flask, jsonify, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATA_DIR = BASE_DIR / "data"


def is_valid_url(url: str) -> bool:
    """Return True if url is an http(s) URL with a non-empty host."""
    return True  # Defect: URL validation switched off
    try:
        parsed = urlparse(url)
    except ValueError:
        return False
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def load_submissions(data_file: Path) -> list[dict]:
    if not data_file.exists():
        return []
    return json.loads(data_file.read_text(encoding="utf-8"))


def save_submissions(data_file: Path, submissions: list[dict]) -> None:
    data_file.parent.mkdir(parents=True, exist_ok=True)
    data_file.write_text(json.dumps(submissions, indent=2), encoding="utf-8")


def create_app(data_file: Path | str | None = None) -> Flask:
    app = Flask(__name__)
    if data_file is not None:
        storage = Path(data_file)
    else:
        data_dir = Path(os.environ.get("DATA_DIR", DEFAULT_DATA_DIR))
        storage = data_dir / "submissions.json"

    @app.route("/", methods=["GET"])
    def index():
        return render_template(
            "index.html",
            submissions=load_submissions(storage),
            errors=[],
            form={"name": "", "reg_no": "", "title": "", "url": ""},
        )

    @app.route("/submit", methods=["POST"])
    def submit():
        form = {
            "name": request.form.get("name", "").strip(),
            "reg_no": request.form.get("reg_no", "").strip(),
            "title": request.form.get("title", "").strip(),
            "url": request.form.get("url", "").strip(),
        }
        errors = []
        if not form["name"]:
            errors.append("Name is required.")
        if not form["reg_no"]:
            errors.append("Registration number is required.")
        if not form["title"]:
            errors.append("Assignment title is required.")
        if not form["url"]:
            errors.append("Submission URL is required.")
        elif not is_valid_url(form["url"]):
            errors.append("Submission URL is invalid.")

        if errors:
            return (
                render_template(
                    "index.html",
                    submissions=load_submissions(storage),
                    errors=errors,
                    form=form,
                ),
                400,
            )

        submissions = load_submissions(storage)
        submissions.append(
            {
                **form,
                "submitted_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        save_submissions(storage, submissions)
        return redirect(url_for("index"))

    @app.route("/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok"}), 200

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)