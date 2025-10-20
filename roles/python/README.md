# Python <!-- omit from toc -->

Роль установки и настройки Python N

## Содержание <!-- omit from toc -->

- [Возможности](#возможности)
- [Все переменные](#все-переменные)

## Возможности

* Установка Pyton N

## Все переменные

Полный список переменных и их дефолтных значений можно найти в файле: [defaults/main.yml](defaults/main.yml)

| Переменная                 | Дефолтное значение                         | Описание                                    |
| ---------------------------| -------------------------------------------| --------------------------------------------|
| python2_install            | `True`                                     | Установка Python 2                          |
| python2_package_install    | `[python2, python2-devel, python2-pip]`    | Список устанавливаемых пакетов для Python 2 |
| python3_install            | `False`                                    | Установка Python 3                          |
| python3_package_install    | `[python3, python3-devel, python3-pip]`    | Список устанавливаемых пакетов для Python 3 |
| python_package_install     | `gcc`                                      | Список дополнительных пакетов для установки |
| python_package_remove      | `[python-requests, python3-requests]`      | Список пакетов для удаления                 |
| python_pip_package_install | `[httplib2, requests]`                     | Список устанавливаемых модулей через pip    |
