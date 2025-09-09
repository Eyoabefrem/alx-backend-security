from django.http import JsonResponse
from ratelimit.decorators import ratelimit

@ratelimit(key="ip", rate="10/m", method="ALL", block=True)
def authenticated_view(request):
    return JsonResponse({"message": "Hello, authenticated user"})

@ratelimit(key="ip", rate="5/m", method="ALL", block=True)
def anonymous_view(request):
    return JsonResponse({"message": "Hello, guest"})
