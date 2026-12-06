
"""
web/report_routes.py
-----------------------
Lists exams and generated reports, and triggers new PDF report
generation via reports.report_generator.ReportGenerator.
"""

import os

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    current_app,
    session,
    send_from_directory,
    abort,
)

from web.auth_routes import login_required
from reports.report_generator import ReportGenerator
from config.config import Config

report_bp = Blueprint("report", __name__)


@report_bp.route("/reports")
@login_required
def index():
    db = current_app.config["DB"]

    exams = db.fetch_all(
        "SELECT * FROM exams ORDER BY created_at DESC"
    )

    reports = db.fetch_all(
        """
        SELECT reports.*, exams.exam_name
        FROM reports
        JOIN exams ON reports.exam_id = exams.id
        ORDER BY reports.generated_at DESC
        """
    )

    return render_template(
        "reports.html",
        exams=exams,
        reports=reports
    )


@report_bp.route("/reports/generate/<int:exam_id>", methods=["POST"])
@login_required
def generate(exam_id):
    db = current_app.config["DB"]

    generator = ReportGenerator(db)

    try:
        generator.generate(
            exam_id,
            generated_by=session.get("user_id")
        )

        flash("Report generated successfully.", "success")

    except Exception as exc:
        current_app.logger.exception("Report generation failed")
        flash(f"Failed to generate report: {exc}", "danger")

    return redirect(url_for("report.index"))


@report_bp.route("/reports/download/<path:filename>")
@login_required
def download(filename):
    # Normalize Windows and Unix-style paths.
    filename = os.path.basename(filename.replace("\\", "/"))

    if not filename:
        abort(404)

    report_dir = Config.REPORT_DIR

    # Ensure the reports directory exists.
    os.makedirs(report_dir, exist_ok=True)

    file_path = os.path.join(report_dir, filename)

    if not os.path.isfile(file_path):
        current_app.logger.error(
            "Report file not found: %s",
            file_path
        )
        abort(404)

    return send_from_directory(
        report_dir,
        filename,
        as_attachment=True,
        download_name=filename
    )
