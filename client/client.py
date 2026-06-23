from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

import requests


@dataclass
class Status:
    status: str
    filename: Optional[str]
    timestamp: Optional[datetime]
    finish_time: Optional[datetime]
    explanation: Any
    uid: Optional[str] = None
    error_message: Optional[str] = None

    def is_done(self) -> bool:
        return self.status == "done"


class GeminiExplainerClient:
    def __init__(self, base_url: str = "http://127.0.0.1:5000"):
        self.base_url = base_url.rstrip("/")

    def upload(self, file_path: str, email: Optional[str] = None) -> str:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        with open(path, "rb") as file:
            files = {
                "file": (path.name, file)
            }

            data = {}
            if email:
                data["email"] = email

            response = requests.post(
                f"{self.base_url}/upload",
                files=files,
                data=data,
            )

        response.raise_for_status()
        result = response.json()
        return result["uid"]

    def status(
        self,
        uid: Optional[str] = None,
        email: Optional[str] = None,
        filename: Optional[str] = None,
    ) -> Status:
        params = {}

        if uid:
            params["uid"] = uid
        elif email and filename:
            params["email"] = email
            params["filename"] = filename
        else:
            raise ValueError("Send either uid, or email and filename.")

        response = requests.get(
            f"{self.base_url}/status",
            params=params,
        )

        response.raise_for_status()
        result = response.json()

        timestamp = None
        if result.get("timestamp"):
            timestamp = datetime.fromisoformat(result["timestamp"])

        finish_time = None
        if result.get("finish_time"):
            finish_time = datetime.fromisoformat(result["finish_time"])

        return Status(
            uid=result.get("uid"),
            status=result.get("status"),
            filename=result.get("filename"),
            timestamp=timestamp,
            finish_time=finish_time,
            explanation=result.get("explanation"),
            error_message=result.get("error_message"),
        )