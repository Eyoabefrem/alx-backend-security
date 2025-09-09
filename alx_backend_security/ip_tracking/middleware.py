from django.utils import timezone
from .models import RequestLog

class IPLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Get IP and path
        ip_address = self.get_client_ip(request)
        path = request.path
        timestamp = timezone.now()

        # Save to database
        RequestLog.objects.create(
            ip_address=ip_address,
            timestamp=timestamp,
            path=path
        )

        # Continue processing request
        response = self.get_response(request)
        return response

    def get_client_ip(self, request):
        """Handles proxy/load balancer headers"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

from django.http import HttpResponseForbidden
from .models import RequestLog, BlockedIP

class IPLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        ip_address = self.get_client_ip(request)

        # 🚫 Block blacklisted IPs
        if BlockedIP.objects.filter(ip_address=ip_address).exists():
            return HttpResponseForbidden("Your IP has been blocked.")

        RequestLog.objects.create(
            ip_address=ip_address,
            timestamp=timezone.now(),
            path=request.path
        )
        return self.get_response(request)

from ipgeolocation import geolocator
from django.core.cache import cache

class IPLoggingMiddleware:
    ...

    def __call__(self, request):
        ip_address = self.get_client_ip(request)

        if BlockedIP.objects.filter(ip_address=ip_address).exists():
            return HttpResponseForbidden("Your IP has been blocked.")

        # 🌍 Geolocation (cached 24h)
        cache_key = f"geo_{ip_address}"
        geo_data = cache.get(cache_key)
        if not geo_data:
            geo = geolocator.GeoLocator()
            try:
                data = geo.get_geolocation(ip_address)
                geo_data = {
                    "country": data.get("country_name"),
                    "city": data.get("city")
                }
            except Exception:
                geo_data = {"country": None, "city": None}
            cache.set(cache_key, geo_data, 60 * 60 * 24)

        RequestLog.objects.create(
            ip_address=ip_address,
            timestamp=timezone.now(),
            path=request.path,
            country=geo_data.get("country"),
            city=geo_data.get("city"),
        )

        return self.get_response(request)
