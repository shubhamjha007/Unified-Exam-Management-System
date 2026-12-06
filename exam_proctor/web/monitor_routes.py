
"""
web/monitor_routes.py
------------------------
Routes for creating an exam session, starting/stopping monitoring, and
streaming the annotated MJPEG video feed to the live monitoring page.
"""

import time

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    current_app,
    Response,
    jsonify,
    session,
    stream_with_context,
)

from web.auth_routes import login_required
from core.monitoring_service import MonitoringService


monitor_bp = Blueprint("monitor", __name__)


@monitor_bp.route("/live", methods=["GET"])
@login_required
def live():
    db = current_app.config["DB"]
    exams = db.fetch_all(
        "SELECT * FROM exams ORDER BY created_at DESC LIMIT 20"
    )

    monitor = current_app.config.get("ACTIVE_MONITOR")

    return render_template(
        "live_monitor.html",
        exams=exams,
        is_running=bool(monitor and monitor.is_running())
    )


@monitor_bp.route("/live/create-exam", methods=["POST"])
@login_required
def create_exam():
    db = current_app.config["DB"]

    exam_id = db.execute(
        """INSERT INTO exams
           (exam_name, subject, room_name, exam_date,
            start_time, end_time, created_by)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            request.form.get("exam_name"),
            request.form.get("subject"),
            request.form.get("room_name"),
            request.form.get("exam_date"),
            request.form.get("start_time"),
            request.form.get("end_time"),
            session.get("user_id"),
        ),
    )

    flash("Exam created. You can now start monitoring.", "success")

    return redirect(url_for("monitor.live", exam_id=exam_id))


@monitor_bp.route("/live/start/<int:exam_id>", methods=["POST"])
@login_required
def start_monitoring(exam_id):
    db = current_app.config["DB"]

    existing = current_app.config.get("ACTIVE_MONITOR")

    if existing and existing.is_running():
        flash(
            "Monitoring is already running for another exam. Stop it first.",
            "warning"
        )
        return redirect(url_for("monitor.live"))

    camera_source = request.form.get("camera_source") or None

    if camera_source is not None:
        try:
            camera_source = int(camera_source)
        except ValueError:
            pass  # Keep as string (URL / RTSP)

    monitor = MonitoringService(
        db,
        exam_id,
        camera_source=camera_source
    )

    if not monitor.start():
        flash(
            "Could not open the camera source. Check the camera settings.",
            "danger"
        )
        return redirect(url_for("monitor.live"))

    current_app.config["ACTIVE_MONITOR"] = monitor

    flash("Monitoring started.", "success")

    return redirect(url_for("monitor.live"))


@monitor_bp.route("/live/stop", methods=["POST"])
@login_required
def stop_monitoring():
    monitor = current_app.config.get("ACTIVE_MONITOR")

    if monitor:
        monitor.stop()
        current_app.config["ACTIVE_MONITOR"] = None
        flash("Monitoring stopped.", "info")

    return redirect(url_for("monitor.live"))


@monitor_bp.route("/live/feed")
@login_required
def video_feed():

    def generate():
        while True:
            monitor = current_app.config.get("ACTIVE_MONITOR")

            if monitor and monitor.is_running():

                frame_bytes = monitor.get_annotated_frame_bytes()

                if frame_bytes:
                    yield (
                        b"--frame\r\n"
                        b"Content-Type: image/jpeg\r\n\r\n"
                        + frame_bytes
                        + b"\r\n"
                    )

            time.sleep(0.05)

    # IMPORTANT:
    # Preserve Flask application/request context while the
    # streaming generator executes.
    return Response(
        stream_with_context(generate()),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


@monitor_bp.route("/live/status")
@login_required
def status():
    monitor = current_app.config.get("ACTIVE_MONITOR")

    return jsonify({
        "running": bool(monitor and monitor.is_running())
    })
