from django.http import HttpResponseNotAllowed


class PublicReadOnlyMiddleware:
    safe_methods = {"GET", "HEAD", "OPTIONS"}
    staff_prefixes = ("/admin/", "/django-admin/")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        is_staff_route = request.path.startswith(self.staff_prefixes)
        if not is_staff_route and request.method not in self.safe_methods:
            response = HttpResponseNotAllowed(sorted(self.safe_methods))
        else:
            response = self.get_response(request)

        response["X-Robots-Tag"] = "noindex, nofollow"
        return response
