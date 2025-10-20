from ansible.module_utils.urls import basic_auth_header

from ansible.module_utils.kontur_converters import from_json
from ansible.module_utils.kontur_httpclient import HttpClient, HttpResponse
from ansible.module_utils.kontur_logger import Logger, trace_function
from ansible.module_utils.kontur_errors import Error, wrap_exception_to_operation_error


class PassportClient(object):
    def __init__(self, base_url: str, logger: Logger):
        self.http_client = HttpClient(base_url=base_url, logger=logger)
        self.logger = logger

    @trace_function('logger')
    @wrap_exception_to_operation_error('Get passport token')
    def get_token(self, client_id: str, client_secret: str, timeout: int = 60) -> str:
        headers = {
            'Content-type': 'application/x-www-form-urlencoded',
            'Authorization': basic_auth_header(client_id, client_secret)
        }
        data = "grant_type=client_credentials"
        response = self.http_client.post(rel_url='/connect/token', headers=headers, data=data, timeout=timeout)

        if response.code != 200 or response.body is None:
            raise Error('bad response', response=response)
        response_body_json = from_json(response.body)
        token = response_body_json.get('access_token', None)
        if token is None:
            raise Error('response body not contains token', response=response)
        return token