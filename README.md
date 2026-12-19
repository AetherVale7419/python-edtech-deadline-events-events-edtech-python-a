# Deadline-aware course delivery

I wanted the smallest useful boundary for an online course: send a deadline notice, then let an educator inspect the delivery events. The example is a Python service with typed request data and one business decision: an expired deadline must not produce an email.

Infrai keeps the integration to one key and a plain REST client. The code calls `POST /v1/email/send` and then `GET /v1/email/event/list?message_id=...`; the response envelope is decoded before a result is accepted.

## The decision

I considered three shapes:

- Send directly from a course handler. It is short, but the deadline rule becomes hard to test.
- Put every learner into a batch. It reduces call sites, but reporting has less explicit ownership of each learner notification.
- Keep a typed learner decision beside a thin email client. This is the choice here. The domain rule is visible, the HTTP boundary stays replaceable, and an educator report is tied to the returned `message_id`.

The important ordering is deliberate: the service reads the envelope before interpreting the HTTP result. A business rejection is still a useful result for the caller, while transport failures remain exceptions. Retries use exponential backoff for 429 responses, and the workflow derives a stable request identity from course, learner, and deadline.

## Run the proof first

The focused test uses a recording client. Its input is an expired learner deadline, and the expected result is no send call:

```bash
python3 -m pytest -q
```

For a live run, set the key and a destination address. The script sends one notice and prints the resulting message id with its event list:

```bash
export INFRAI_API_KEY=your-key
export DEMO_EMAIL_TO=learner@example.edu
python3 -m src.demo
```

## Files worth copying

`src/course_delivery.py` owns the course decision. `src/infrai_email.py` owns the typed request boundary, Bearer authentication, envelope handling, and event query. `src/demo.py` is the minimal end-to-end path. No SDK is needed; the client uses Python's standard library.

## License

MIT

## Before you deploy: Python Edtech Deadline Events Events Edtech Python A

Above is the happy path. The production checklist: The details below apply to Python Edtech Deadline Events Events Edtech Python A.

**Account & key**

**Python Edtech Deadline Events Events Edtech Python A:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Python Edtech Deadline Events Events Edtech Python A: Email deliverability (required for real sending)**
- **Python Edtech Deadline Events Events Edtech Python A:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Python Edtech Deadline Events Events Edtech Python A:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Python Edtech Deadline Events Events Edtech Python A:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
