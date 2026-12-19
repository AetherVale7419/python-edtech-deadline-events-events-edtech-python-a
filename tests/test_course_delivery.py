from datetime import date

from src.course_delivery import Learner, send_deadline_notice


class RecordingClient:
    def __init__(self) -> None:
        self.calls = []

    def send(self, message, request_id):
        self.calls.append((message, request_id))
        return {"ok": True, "data": {"message_id": "msg_test"}}


def test_expired_learner_is_not_emailed():
    client = RecordingClient()
    learner = Learner("learner@example.edu", "Mina", date(2026, 10, 24))

    result = send_deadline_notice(client, "Algebra", learner, date(2026, 10, 25))

    assert result is None
    assert client.calls == []
