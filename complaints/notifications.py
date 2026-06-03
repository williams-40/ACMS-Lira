from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone

def send_notification(notification):
    """
    Send email (and optionally SMS) for a given Notification object.
    Then mark it as sent.
    """
    subject = f'Lira City ACMS: {notification.message[:50]}'
    message = notification.message
    recipient_email = notification.user.email

    # 1. Send email
    email_sent = False
    if recipient_email:
        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [recipient_email],
                fail_silently=False,
            )
            email_sent = True
        except Exception as e:
            print(f"[EMAIL ERROR] Could not send to {recipient_email}: {e}")

    # 2. Send SMS (optional – you can implement later)
    # If you have an SMS gateway (e.g., Africa's Talking), uncomment and adapt:
    # sms_sent = send_sms(notification.user.phone_number, message)
    sms_sent = False

    # 3. Mark as sent if at least one channel succeeded (or both)
    if email_sent or sms_sent:
        notification.is_sent = True
        notification.sent_at = timezone.now()
        notification.save(update_fields=['is_sent', 'sent_at'])