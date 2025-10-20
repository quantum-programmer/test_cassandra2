import functools

from ansible.module_utils.kontur_errors import ErrorInfo
from ansible.module_utils.kontur_converters import to_json


class Logger(object):
    def __init__(self, toggle: str = 'disable'):
        self.enable = toggle in ['enable', 'onerror']
        self.append_to_failure = toggle in ['enable', 'onerror']
        self.append_to_success = toggle == 'enable'
        self.storage = list()

    def log_message(self, message: str, sanitize_fields: list = None, **kwargs) -> None:
        if self.enable:
            if len(kwargs) == 0:
                self.__log(message)
            else:
                try:
                    data = to_json(self.__sanitize_recursive(kwargs, sanitize_fields))
                except Exception:
                    data = '<non-serializable data>'
                self.__log('{message}: {data}'.format(message=message, data=data))

    def append_log_on_success(self, result: dict, key: str = 'trace') -> None:
        if self.append_to_success:
            result[key] = self.storage

    def append_log_on_failure(self, result: dict, key: str = 'trace') -> None:
        if self.append_to_failure:
            result[key] = self.storage

    def __sanitize_recursive(self, obj, fields: list):
        if fields is None:
            return obj
        if not isinstance(obj, (dict, list)):
            return obj
        if isinstance(obj, list):
            return [self.__sanitize_recursive(v, fields) for v in obj]
        return {k: ('********' if k in fields else self.__sanitize_recursive(v, fields)) for k, v in obj.items()}

    def __log(self, text: str) -> None:
        self.storage.append(text)


def trace_function(logger_name = 'logger', sanitize_fields: list = None):
    def decorator(func):
        func_name = func.__name__
        logger_name_scoped = logger_name
        sanitize_fields_scoped = sanitize_fields

        @functools.wraps(func)
        def decorator_wrap_trace(*args, **kwargs):
            if len(args) > 0 and hasattr(args[0], logger_name_scoped):
                logger = getattr(args[0], logger_name_scoped)
                logger.log_message('start function', sanitize_fields_scoped, name=func_name, args=args[1:], kwargs=kwargs)
                try:
                    result = func(*args, **kwargs)
                    logger.log_message('complete function', sanitize_fields_scoped, name=func_name, result=result)
                    return result
                except Exception as e:
                    logger.log_message('failed function', sanitize_fields_scoped, name=func_name, error=ErrorInfo(e))
                    raise
            else:
                return func(*args, **kwargs)

        return decorator_wrap_trace

    return decorator