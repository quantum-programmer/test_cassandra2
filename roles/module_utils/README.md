# module_utils

Полезные хелперы для написания своих ansible модулей.

## Требования
 - Python 3.6+
 - Ansible 2.8+
 - requests (python module)

## Зависимости
Нет.

## Использование
1. Добавить в `meta/main.yml` целевого модуля:
```
dependencies:
  - name: module_utils
    src: git@git.skbkontur.ru:ansible/module_utils.git
    scm: git
```
2. Добавить в `tasks/main.yml` целевого модуля:
```
- import_role:
    name: module_utils
```
3. В скрипте целевого модуля добавить импорт и использовать:
```
from ansible.module_utils.logger import Logger

...

logger = Logger(module.params['output']['trace'])
```

## Список хелперов в наборе
### converters.py
Функции:
 - to_json - превратить объект в json, переваривает кастомные типы (в отличие от дефолтного)
 - from_json - превратить json в словарь (не отличается от дефолтного)
 - to_dict - превратить объект в словарь, переваривает кастомные типы
 - to_yaml - превратить объект в yaml
 - to_base64 - превратить строку в строку base64
 - to_short_hostname - вернуть имя хоста из FQDN

### errors.py
Классы:
 - Error - базовая ошибка, обычно конвертируется в OperationError c помощью декоратора
 - OperationError - ошибка с сообщением в формате `{operation_name} is failed - {fail_description}`
 - ModuleError - ожидаемая ошибка, обычно используется при проверках на верхнем уровне
 - ErrorInfo - обертка над ошибками, чтобы вытащить из них полезную информацию

Функции:
 - wrap_exception_to_operation_error - декоратор, для автоматического формирования OperationError из прочих исключений в декорируемой функции

### httpclient.py
Классы:
 - HttpClient - простенький клиентик для выполнения запросов
 - HttpResponse - результат работы клиента

### logger.py
Классы:
 - Logger - простенький логгер, который хранит сообщения в памяти

Функции:
 - trace_function - декоратор, который логирует ввод и вывод декорируемых функций

## Примеры
 - [sdapi](https://git.skbkontur.ru/ansible/sdapi)
 - [vmsapi](https://git.skbkontur.ru/ansible/vmsapi)