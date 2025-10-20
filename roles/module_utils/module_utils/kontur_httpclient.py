import requests

from ansible.module_utils.kontur_logger import Logger, trace_function

class HttpResponse(object):
    def __init__(self, url: str, code: int, status: str, body: str, traceid: str = None):
        self.url = url
        self.code = code
        self.status = status
        self.body = body
        self.traceid = traceid

    @staticmethod
    def from_response(response: requests.models.Response):
        return HttpResponse(
            url=response.url, 
            code=response.status_code, 
            status=response.reason, 
            body=response.text,
            traceid=response.headers.get('X-Kontur-Trace-Id', None)
        )


class HttpClient(object):
    def __init__(self, base_url: str, base_headers: dict = None, logger: Logger = None):
        self.base_url = base_url.rstrip('/')
        self.base_headers = base_headers
        self.logger = logger

    @trace_function(logger_name='logger', sanitize_fields=['Authorization'])    
    def get(self, rel_url: str, headers: dict = None, timeout: int = None) -> HttpResponse:
        response = requests.get(
            url=self.to_abs_url(rel_url),
            headers=self.__resolve_headers(headers),
            timeout=timeout
        )
        return HttpResponse.from_response(response)

    @trace_function(logger_name='logger', sanitize_fields=['Authorization'])    
    def post(
            self, rel_url: str, data: str = None, json: dict = None, headers: dict = None,
            timeout: int = None
    ) -> HttpResponse:
        response = requests.post(
            url=self.to_abs_url(rel_url),
            headers=self.__resolve_headers(headers),
            data=data,
            json=json,
            timeout=timeout
        )
        return HttpResponse.from_response(response)

    @trace_function(logger_name='logger', sanitize_fields=['Authorization'])    
    def patch(
            self, rel_url: str, data: str = None, json: dict = None, headers: dict = None,
            timeout: int = None
    ) -> HttpResponse:
        response = requests.patch(
            url=self.to_abs_url(rel_url),
            headers=self.__resolve_headers(headers),
            data=data,
            json=json,
            timeout=timeout
        )
        return HttpResponse.from_response(response)

    @trace_function(logger_name='logger', sanitize_fields=['Authorization'])    
    def put(
            self, rel_url: str, data: str = None, json: dict = None, headers: dict = None,
            timeout: int = None
    ) -> HttpResponse:
        response = requests.put(
            url=self.to_abs_url(rel_url),
            headers=self.__resolve_headers(headers),
            data=data,
            json=json,
            timeout=timeout
        )
        return HttpResponse.from_response(response)

    @trace_function(logger_name='logger', sanitize_fields=['Authorization'])    
    def delete(
            self, rel_url: str, data: str = None, json: dict = None, headers: dict = None,
            timeout: int = None
    ) -> HttpResponse:
        response = requests.delete(
            url=self.to_abs_url(rel_url),
            headers=self.__resolve_headers(headers),
            data=data,
            json=json,
            timeout=timeout
        )
        return HttpResponse.from_response(response)

    def to_abs_url(self, rel_url: str) -> str:
        rel_url_with_slash = rel_url if rel_url.startswith('/') else f'/{rel_url}'
        abs_url = f'{self.base_url}{rel_url_with_slash}'
        return abs_url

    def __resolve_headers(self, headers: dict) -> dict:
        return {**(self.base_headers or {}), **(headers or {})}
