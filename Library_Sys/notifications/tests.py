from django.test import TestCase
from unittest.mock import patch
from notifications.tasks import (
    send_reservation_expired_email,
    send_reservation_confirmation_email,
    send_overdue_notification_email,
    send_due_date_reminder_email,
    send_borrowing_confirmation_email
)

class NotificationTests(TestCase):
    @patch("notifications.tasks.send_mail")
    def test_send_reservation_expired_email(self, mock_send_mail):
        send_reservation_expired_email(
            "test@example.com", 
            "Test Book"
        )
        mock_send_mail.assert_called_once()
        
    @patch("notifications.tasks.send_mail")
    def test_send_reservation_confirmation_email(self, mock_send_mail):
        send_reservation_confirmation_email(
            "test@example.com", 
            "Test Book"
        )
        mock_send_mail.assert_called_once()
        
    @patch("notifications.tasks.send_mail")
    def test_send_overdue_notification_email(self, mock_send_mail):
        send_overdue_notification_email(
            "test@example.com", 
            "Test Book",
            "2026-05-01"
        )
        mock_send_mail.assert_called_once()
        
    @patch("notifications.tasks.send_mail")
    def test_send_due_date_reminder_email(self, mock_send_mail):
        send_due_date_reminder_email(
            "test@example.com", 
            "Test Book",
            "2026-05-01"
        )
        self.assertTrue(mock_send_mail.called)
        
    @patch("notifications.tasks.send_mail")
    def test_send_borrowing_confirmation_email(self, mock_send_mail):
        send_borrowing_confirmation_email(
            "test@example.com", 
            "Test Book",
            "2026-05-01"
        )
        mock_send_mail.assert_called_once()
        