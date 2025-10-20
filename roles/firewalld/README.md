Firewalld
=========

Роль устанвливает и настраивает firewalld.

Отдельная роль существует для того, что бы не нагружать другие роли настройкой firewalld. На пример, не тестировать настройку фаервола в роли настройки БД.

Возможности
-----------

- перманентно открывать и закрывать список портов
- перманентно добавлять и удалять правила написанные на [firewalld.richlanguage](https://firewalld.org/documentation/man-pages/firewalld.richlanguage.html)
- остановить и выключить сервис firewalld
- настраивать разрешения firewalld при выключенном сервисе
- изменения в портах вступают в силу только если сервис firewalld включен
- Управление зонами, а именно, добавление и удаление интейрфейсов (пока только дефолтные зоны)
- Управление сервисами [firewalld.services](https://firewalld.org/documentation/service/)

Requirements
------------

Роль обязательно устанавливает пакет firewalld. Без этого нельзя настроить порты firewalld.

Dependencies
------------

Зависимостей нет

Role Variables
--------------

Обязательных переменных нет

| Имя | Тип | Значение по умолчанию | Описание |
|-----|-----|-----------------------|----------|
| firewalld_enable| bool| true | Позволяет остановить и выключить сервис firewalld |
| firewalld_allow_ports | list | 22/tcp | Список открытых портов (Будет удалена в следующих релизах) |
| firewalld_reject_ports | list | None | Список закрытых портов (Будет удалена в следующих релизах) |
| firewalld_add_rich_rule | list | None | Список добавляемых правил (Будет удалена в следующих релизах) |
| firewalld_del_rich_rule | list | None | Список удаляемых правил (Будет удалена в следующих релизах) |
| firewalld_manage_ports | dictionary | None | Словарь портов и их состояние, а также зона zone: block/dmz/drop/external/home/internal/public/trusted/work - port: 22/tcp - state: enabled/disabled |
| firewalld_manage_rich_rule | dictionary | None | Словарь rich_rule и их состояние, а также зона zone: block/dmz/drop/external/home/internal/public/trusted/work - rich_rule: правило - state: enabled/disabled |
| firewalld_manage_interface_for_zone | dictionary | None | Словарь управления интерфейсами в зонах zone: block/dmz/drop/external/home/internal/public/trusted/work - interface: eth0/eth2 - state: enabled/disabled |
| firewalld_manage_service | dictionary | None | Словарь сервисов и их состояние, а также зона состоит zone: block/dmz/drop/external/home/internal/public/trusted/work - service: ssh - state: enabled/disabled |
| firewalld_manage_zones | dictionary | None | Словарь управления зонами. zone: %имя зоны%; sources - список словарей, в которых source - строка (подсеть с маской или конкретный ip), state - состояние сурса в зоне (enabled, disabled)

Example Playbook
----------------

Управление портами:

```yml
---
- name: manage ports
  hosts: all
  roles:
    - firewalld

  vars:
    firewalld_manage_ports:
      # Добавление
      - zone: public #Зона public подставляется как дефолт
        port: 22/tcp
        state: enabled
      # Удаление
      - zone: public
        port: 53/udp
        state: disabled
```

Управление сервисами:

```yml
---
- name: manage service
  hosts: all
  roles:
    - firewalld

  vars:
    firewalld_manage_service:
      # Добавление
      - zone: public #Зона public подставляется как дефолт
        service: ssh
        state: enabled
      # Удаление
      - zone: public
        service: ntp
        state: disabled
```

Управление зонами и портами в них:

```yml
- name: Manage ports and zones
  hosts: all
  roles:
    - firewalld

  vars:
    firewalld_manage_zones:
      # Добавление кастомной зоны
      - zone: team_nets
        sources:
        # Список сетей которым будут открыты порты и сервисы в зоне
        # Также сюда можно вписать конкретный адрес, а не всю подсеть
          - source: 10.219.77.0/24
            state: enabled
          - source: 10.219.78.0/24
            state: enabled
          - source: 10.219.79.0/24
            state: enabled
    # Добавление портов в зону
    firewalld_manage_ports:
      - zone: team_nets
        port: 8300/tcp
        state: enabled

      - zone: team_nets
        port: 8301/tcp
        state: enabled
```

Отключить firewalld:

```yml
---
- name: Disable firewalld
  hosts: all
  roles:
    - firewalld

  vars:
    firewalld_enable: false
```

Отключить firewalld и управление портами:

```yml
---
- name: Disable firewalld
  hosts: all
  roles:
    - firewalld

  vars:
    firewalld_enable: false
    firewalld_manage_ports:
    # Добавление
      - zone: public #Зона public подставляется как дефолт
        port: 22/tcp
        state: enabled
    # Удаление
      - zone: public
        port: 53/udp
        state: disabled
```
Управление rich rule:

```yml
---
- name:  Rich rule
  hosts: all
  roles:
    - role: firewalld
      vars:
        # Добавление
        firewalld_manage_rich_rule:
          - zone: public
            rich_rule: rule family=ipv4 source address=3.3.3.3 port port=9252 protocol=tcp accept
            state: enabled
        # Удаление
          - zone: public
            rich_rule: rule family=ipv4 source address=3.3.3.3 port port=53 protocol=udp accept
            state: disabled
```

Добавить или удалить интерфейс в зону:

```yml
---
- name: Managing the interface for zones
  hosts: all
  roles:
    - role: firewalld
      vars:
        firewalld_manage_interface_for_zone:
        # Добавление
          - zone: public
            interface: eth0
            state: enabled
        # Удаление
          - zone: trusted
            interface: lo
            state: disabled
```
Tags
----

Нет тегов


Tests
-----

Сценарий default включает firewalld, открывает порты, закрывает порты.

Сценарий disable-firewalld выключает firewalld, открывает порты, закрывает порты.


TODO
----

Change log
----------

Author Information
------------------

Автор роли - [a.kuznetsov](https://staff.skbkontur.ru/profile/a.kuznetsov)
В случае недоступности автора писать в канал в слаке [#db_support](https://kontur.slack.com/archives/CE5S28Q5N)
