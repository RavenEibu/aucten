"""Send private request bodies and credentials only to the configured endpoint."""
from urllib.request import HTTPRedirectHandler, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def open_direct(request, timeout):
    send = build_opener(NoRedirect()).open
    return send(request, timeout=timeout)
