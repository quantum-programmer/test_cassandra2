# repo role ansible

Устанавливает Kontur repo на любой дистрибутив linux. Поддерживает установку Nexus на все дистрибутивы.

Также поддерживает repo.skbkontur.ru на CentOS, возможна установка конкретного репозитория через теги (см описание тегов)

Заменяет оригинальный mirror-list на контуровский, в котором будут только доступные из наших сетей зеркала.

Также добавляет настройки в CentOS репозиториях:

* mirrorlist_expire=1h (Время, по истечении которого локально кэшированный список зеркал истечет)

## Возможности

* Установка repo на CentOS / Ubuntu / Debian

* Назначение приоритета репозитория для CentOS

* Изменяет официальный репозиторий на получение списока репозиториев

## Зависимости

* Нет

## Платформы

Эта роль прошла тестирование на следующих платформах

* AlmaLinux 8
* AlmaLinux 9
* CentOS7
* CentOS8
* Debian 9    (_не устанавливает контуровский mirror list при repo_original=False_)
* Debian 10   (_не устанавливает контуровский mirror list при repo_original=False_)
* Ubuntu 1804
* Ubuntu 2004
* Ubuntu 2204
* Ubuntu 2404

И вроде должна работать на Ubuntu 16.04

## Использование

### Обязательные переменные

* Нет

Пример запуска роли может выглядеть следующим образом

```yaml
- name: example run repo
  hosts: all
  roles:
    - role: repo
```

### Все переменные

| Имя                   |   Тип            | Дефолтное значение  | Описание                   |
| --------------------- |------------------| --------------------|----------------------------|
| repo_gpgcheck_nexus   |    Boolean       |  `False`              |  Включить/выключить проверку gpg на репозитории  (только CentOS) nexus не подписывает пакеты! Включать только, если знаете что делаете. |
| repo_gpgcheck_repo    |    Boolean       |  `True`               |  Включить/выключить проверку gpg на репозитории  (только CentOS). Repo подписывает пакеты по умолчанию, поэтому переменная включена.  |
| repo_update_cache     |    Boolean       |  `True`               |  Обновлять ли данные после добавления репозитория (только Ubuntu/Debian) Отрицательное значение разрешает добавлять нерабочие репы! |
| repo_delete           |    Boolean       |  `False`              | Удаляет установленную репу |
| repo_kontur_nexus_priority | string      |  `1`                  | Приоритет репозитория kontur-nexus |
| repo_kontur_repo_priority | string       |  `2`                  | Приоритет репозитория kontur-repo |
| repo_original              | Boolean      |  `False`              | Установка оригинальных_репозиториев(True)/получение списка репозиториев(False) |
| repo_centos_mirror_original| string       | `mirrorlist.centos.org`        | Оригинальный URL списка зеркал CentOS  |
| repo_centos_mirror_kontur  | string       | `mirrorlist-centos.kontur.host`| URL контур сервера списка зеркал CentOS |
| repo_centos7_preferences    | string       | `mirrorlist_expire=1h`         | настройка для CentOS 7. Время, на которое локально кешируется список зеркал (mirrorlist) |
| repo_centos_path           | string       | `/etc/yum.repos.d/`            | путь, где находятся настройки репозиториев CentOS |
| repo_ubuntu_sources_before_ubuntu24_path | string | `/etc/apt/sources.list`        | путь, где находятся настройки репозиториев для Ubuntu 22 и ниже |
| repo_ubuntu_sources_after_ubuntu24_path  | string | `/etc/apt/sources.list.d/ubuntu.sources` | путь, где находятся настройки репозиториев для Ubuntu 24 и выше|
| repo_debian_sources_before_debian12_path | string | `/etc/apt/sources.list`        | путь, где находятся настройки репозиториев для Debian 11 и ниже |
| repo_debian_sources_after_debian12_path  | string | `/etc/apt/sources.list.d/debian.sources` | путь, где находятся настройки репозиториев для Debian 12 и выше|
| repo_deprecated_params_for_centos8_and_later | list | `mirrorlist_expire` | список параметров, которые были удалены из dnf |

## Теги

| Имя тега |   Описание                     |
| ---------| -------------------------------|
| nexus    | Раскатывает только Nexus репозиторий |
| repo     | Раскатывает только Repo (только на CentOS) |

## TODO

* Не работает repo.skbkontur.ru на Debian/Ubuntu (физически нет возможности, там простое ftp)
* добавить список зеркал для Debian
* добавить список зеркал для Epel

## Автор и поддержка

Автор роли - @lila

В случае недоступности автора, писать в канал в слаке [#ansible_support](https://kontur.slack.com/archives/C011J3T7E2H)
