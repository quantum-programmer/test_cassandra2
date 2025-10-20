import functools
import inspect


class Error(Exception):
    def __init__(self, title, **kwargs):
        super().__init__(title)
        self.__dict__.update(kwargs)

class ModuleError(Exception):
    def __init__(self, title, **kwargs):
        super().__init__(title)
        self.title=title
        self.data=kwargs

class OperationError(Exception):
    def __init__(self, operation_name, fail_description, **kwargs):
        title = '{operation_name} is failed - {fail_description}'.format(operation_name=operation_name,
                                                                         fail_description=fail_description)
        super().__init__(title)
        self.__dict__.update(kwargs)


class ErrorInfo(object):
    def __init__(self, error, skip_decorators=True):
        self.type = error.__class__.__name__
        self.title = str(error)
        self.data = vars(error)
        self.stacktrace = self.__get_stacktrace(error, skip_decorators)

    def __get_stacktrace(self, error, skip_decorators):
        frames_inner = inspect.getinnerframes(error.__traceback__.tb_next)
        frames_outer = inspect.getouterframes(error.__traceback__.tb_frame)
        index_main_frame = next((index for index, frame in enumerate(frames_outer) if frame.function == 'main'), 0)
        frames = list(reversed(frames_outer[:min(index_main_frame + 1, len(frames_outer))])) + frames_inner
        stacktrace_items = ['{name}:{line}'.format(name=frame.function, line=frame.lineno)
                            for frame in frames
                            if not skip_decorators or not frame.function.startswith('decorator_wrap_')]
        stacktrace = ' > '.join(stacktrace_items)
        return stacktrace


def wrap_exception_to_operation_error(operation_name=None):
    def decorator(func):
        operation_name_scoped = operation_name

        @functools.wraps(func)
        def decorator_wrap_exception(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except OperationError as e:
                raise
            except Exception as e:
                if operation_name_scoped is not None:
                    operation_name = operation_name_scoped
                else:
                    operation_name = ' '.join(filter(None, func.__name__.split('_'))).capitalize()
                raise OperationError(operation_name=operation_name, fail_description=str(e), **vars(e)).with_traceback(e.__traceback__.tb_next)

        return decorator_wrap_exception

    return decorator