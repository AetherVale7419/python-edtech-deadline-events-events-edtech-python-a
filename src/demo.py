from datetime import date, timedelta

from .course_delivery import Learner, educator_report, send_deadline_notice
from .infrai_email import EmailClient


def main() -> None:
    recipient = __import__("os").environ.get("DEMO_EMAIL_TO")
    if not recipient:
        raise SystemExit("DEMO_EMAIL_TO is required")
    client = EmailClient()
    learner = Learner(recipient, "Ari", date.today() + timedelta(days=7))
    envelope = send_deadline_notice(client, "Intro to Biology", learner, date.today())
    message_id = envelope["data"]["message_id"]
    print({"message_id": message_id, "events": educator_report(client, message_id)})


if __name__ == "__main__":
    main()
