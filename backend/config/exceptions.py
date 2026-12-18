"""Consistent JSON error shape: {"detail": "...", "errors": {...}}."""
from rest_framework.response import Response
from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None
    data = response.data
    if isinstance(data, dict) and "detail" in data and len(data) == 1:
        return response
    if isinstance(data, dict):
        first = next(iter(data.values()), "")
        if isinstance(first, (list, tuple)) and first:
            first = first[0]
        detail = str(first) if not isinstance(first, dict) else "Please check the highlighted fields."
        return Response({"detail": detail, "errors": data}, status=response.status_code)
    return Response({"detail": str(data[0]) if data else "Request failed."}, status=response.status_code)
