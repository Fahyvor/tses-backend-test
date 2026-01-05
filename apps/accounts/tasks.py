from celery import shared_task
from django.utils.timezone import now
from apps.audit.models import AuditLog
from django.core.mail import send_mail

@shared_task
def send_otp_email(email, otp):
    send_mail(
        subject="Your OTP Code",
        message=f"Your OTP is {otp}",
        from_email="no-reply@tsesabuja.com",
        recipient_list=[email],
    )
    print(f"[EMAIL] Sending OTP {otp} to {email}")

@shared_task
def write_audit_log(event, email, ip, meta=None):
    AuditLog.objects.create(
        event=event,
        email=email,
        ip_address=ip,
        metadata=meta or {}
    )