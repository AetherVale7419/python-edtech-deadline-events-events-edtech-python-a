"""Course delivery decision: notify only learners who still have a deadline."""

from dataclasses import dataclass
from datetime import date
from typing import Any

from .infrai_email import EmailClient, SendRequest


@dataclass(frozen=True)
class Learner:
    email: str
    name: str
    deadline: date


def send_deadline_notice(client: EmailClient, course: str, learner: Learner, today: date) -> dict[str, Any] | None:
    if learner.deadline < today:
        return None
    message = SendRequest(
        to=learner.email,
        subject=f"{course}: your next deadline",
        html=(
            f"<p>Hello {learner.name},</p>"
            f"<p>Your next {course} deadline is {learner.deadline.isoformat()}.</p>"
        ),
    )
    return client.send(message, request_id=f"{course}:{learner.email}:{learner.deadline.isoformat()}")


def educator_report(client: EmailClient, message_id: str) -> list[dict[str, Any]]:
    envelope = client.events(message_id)
    data = envelope.get("data", [])
    return data if isinstance(data, list) else data.get("events", [])
