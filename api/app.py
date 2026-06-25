import json
import uuid
from pathlib import Path

from flask import Flask, jsonify, request
from sqlalchemy import select

from db import models
from db.database import Base, SessionLocal, engine
from db.models import Upload, User
from shared_paths import ensure_directories


ensure_directories()
Base.metadata.create_all(bind=engine)

app = Flask(__name__)


def serialize_upload(upload: Upload):
    explanation = None

    if upload.status == "done" and upload.output_path.exists():
        with open(upload.output_path, "r", encoding="utf-8") as file:
            explanation = json.load(file)

    return {
        "uid": str(upload.uid),
        "status": upload.status,
        "filename": upload.filename,
        "timestamp": upload.upload_time.isoformat(),
        "finish_time": upload.finish_time.isoformat() if upload.finish_time else None,
        "error_message": upload.error_message,
        "explanation": explanation,
    }


def get_or_create_user(session, email: str):
    result = session.execute(
        select(User).where(User.email == email)
    )

    user = result.scalar_one_or_none()

    if user is None:
        user = User(email=email)
        session.add(user)
        session.flush()

    return user


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Gemini Explainer API is running"
    })


@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return jsonify({
            "error": "No file was uploaded"
        }), 400

    uploaded_file = request.files["file"]

    if uploaded_file.filename == "":
        return jsonify({
            "error": "Uploaded file has no filename"
        }), 400

    original_filename = Path(uploaded_file.filename).name
    email = request.form.get("email")

    with SessionLocal() as session:
        user = None

        if email:
            user = get_or_create_user(session, email)

        upload = Upload(
            uid=uuid.uuid4(),
            filename=original_filename,
            status="pending",
            user=user,
        )

        session.add(upload)
        session.commit()
        session.refresh(upload)

        uploaded_file.save(str(upload.upload_path))

        return jsonify({
            "uid": str(upload.uid)
        }), 201


@app.route("/status", methods=["GET"])
def get_status():
    uid = request.args.get("uid")
    email = request.args.get("email")
    filename = request.args.get("filename")

    with SessionLocal() as session:
        upload = None

        if uid:
            try:
                uid_value = uuid.UUID(uid)
            except ValueError:
                return jsonify({
                    "error": "Invalid UID"
                }), 400

            result = session.execute(
                select(Upload).where(Upload.uid == uid_value)
            )

            upload = result.scalar_one_or_none()

        elif email and filename:
            result = session.execute(
                select(Upload)
                .join(User)
                .where(User.email == email)
                .where(Upload.filename == filename)
                .order_by(Upload.upload_time.desc())
            )

            upload = result.scalars().first()

        else:
            return jsonify({
                "error": "Send either uid, or email and filename"
            }), 400

        if upload is None:
            return jsonify({
                "status": "not found",
                "filename": filename,
                "timestamp": None,
                "finish_time": None,
                "explanation": None,
            }), 404

        return jsonify(serialize_upload(upload))


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True, port=5000)