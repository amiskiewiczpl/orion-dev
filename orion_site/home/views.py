import logging

from django.db import DatabaseError, connection
from django.http import JsonResponse
from django.views.decorators.http import require_GET

logger = logging.getLogger(__name__)


@require_GET
def healthz(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except DatabaseError as error:
        logger.error(
            "Kontrola gotowości nie połączyła się z bazą danych (%s).",
            type(error).__name__,
        )
        return JsonResponse({"status": "unavailable"}, status=503)

    response = JsonResponse({"status": "ok"})
    response["Cache-Control"] = "no-store"
    return response
