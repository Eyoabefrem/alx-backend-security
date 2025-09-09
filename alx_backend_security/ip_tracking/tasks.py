from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from .models import RequestLog, SuspiciousIP

SENSITIVE_PATHS = ["/admin", "/login"]

@shared_task
def detect_anomalies():
    one_hour_ago = timezone.now() - timedelta(hours=1)
    logs = RequestLog.objects.filter(timestamp__gte=one_hour_ago)

    # Rule 1: more than 100 requests/hour
    ip_counts = logs.values("ip_address").annotate(count=models.Count("id"))
    for entry in ip_counts:
        if entry["count"] > 100:
            SuspiciousIP.objects.get_or_create(
                ip_address=entry["ip_address"],
                reason="Excessive requests (>100/hour)"
            )

    # Rule 2: accessing sensitive paths
    for log in logs.filter(path__in=SENSITIVE_PATHS):
        SuspiciousIP.objects.get_or_create(
            ip_address=log.ip_address,
            reason=f"Accessed sensitive path {log.path}"
        )
