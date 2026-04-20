from __future__ import annotations

from unittest import mock

from photonic_paper_push.email_sender import EmailSender


def test_email_sender_is_available() -> None:
    sender = EmailSender(
        smtp_host="smtp.example.com",
        smtp_port=587,
        smtp_username="user",
        smtp_password="pass",
        smtp_use_starttls=True,
        smtp_use_ssl=False,
        email_from="sender@example.com",
        email_to=["receiver@example.com"],
    )
    assert sender.is_available() is True


@mock.patch("photonic_paper_push.email_sender.smtplib.SMTP")
def test_email_sender_sends_with_starttls(mock_smtp: mock.Mock) -> None:
    smtp_instance = mock_smtp.return_value.__enter__.return_value
    sender = EmailSender(
        smtp_host="smtp.example.com",
        smtp_port=587,
        smtp_username="user",
        smtp_password="pass",
        smtp_use_starttls=True,
        smtp_use_ssl=False,
        email_from="sender@example.com",
        email_to=["receiver@example.com"],
    )

    result = sender.send("body", "subject")

    assert result is True
    smtp_instance.starttls.assert_called_once()
    smtp_instance.login.assert_called_once_with("user", "pass")
    smtp_instance.send_message.assert_called_once()
