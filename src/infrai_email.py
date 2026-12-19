"""Small typed client for the two email calls used by the course workflow."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from typing import Any, Callable
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


@dataclass(frozen=True)
class SendRequest:
    to: str
    subject: str
    html: str

    def as_dict(self) -> dict[str, str]:
        return {"to": self.to, "subject": self.subject, "html": self.html}


class EmailClient:
    def __init__(self, key: str | None = None, opener: Callable[..., Any] = urlopen) -> None:
        self.key = key or os.environ.get("INFRAI_API_KEY", "")
        if not self.key:
            raise ValueError("INFRAI_API_KEY is required")
        self.opener = opener
        self.base_url = "https://api.infrai.cc"

    def _request(
        self,
        method: str,
        path: str,
        payload: dict[str, str] | None = None,
        request_id: str | None = None,
    ) -> dict[str, Any]:
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        request = Request(
            self.base_url + path,
            data=body,
            method=method,
            headers={
                "Authorization": f"Bearer {self.key}",
                "Content-Type": "application/json",
                **({"Idempotency-Key": request_id} if request_id else {}),
            },
        )
        for attempt in range(3):
            try:
                response = self.opener(request, timeout=20)
                status = getattr(response, "status", 200)
                raw = response.read()
                envelope = json.loads(raw.decode("utf-8"))
                if not envelope.get("ok"):
                    error = envelope.get("error", {})
                    raise InfraiError(str(error.get("code", "REQUEST_REJECTED")), error, status)
                return envelope
            except InfraiError:
                raise
            except Exception as exc:
                status = getattr(exc, "code", None)
                if status != 429 or attempt == 2:
                    raise
                time.sleep(2**attempt)
        raise RuntimeError("request did not complete")

    def send(self, message: SendRequest, request_id: str) -> dict[str, Any]:
        return self._request("POST", "/v1/email/send", message.as_dict(), request_id)

    def events(self, message_id: str) -> dict[str, Any]:
        # Canonical capability: email.event.list
        query = urlencode({"message_id": message_id})
        return self._request("GET", f"/v1/email/event/list?{query}")
