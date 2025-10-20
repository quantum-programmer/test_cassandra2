# sd_daemon role ansible

Роль для хранения и актуализации топологии сервиса в Service Discovery.

[Исходники маячка](https://git.skbkontur.ru/KE.Infra/sd-daemon).

## Возможности

* Установка sd_daemon
* Обновление
* Удаление
* Установка нескольких инстансов на машину

## Зависимости

Эта роль не может существовать без ролей:

* repo
* java

## Платформы

Эта роль прошла тестирование на следующих платформах

* Centos7

## Использование

### Обязательные переменные

Для минимальной установки необходимо указать значения переменным:

| Имя                            | Тип     | Описание                     |
|--------------------------------|---------|------------------------------|
| sd_daemon_array                | Array   | Массив словарей состоящий из названия сервиса в SD, номера порта сервиса и названия зоны в SD |
| sd_daemon_array.zone           | String  | Название зоны в SD, в которую будет записан сервис¹ |
| sd_daemon_array.name           | String  | Название сервиса в SD²       |
| sd_daemon_array.port           | Number  | Номер порта сервиса          |
| sd_daemon_service_monitor_name | String  | Название сервиса в systemd   |

### Все переменные

| Имя                            | Тип     | Значение по умолчанию | Описание                      |
|--------------------------------|---------|-----------------------|-------------------------------|
| sd_daemon_array                | Array   | *Undefined*           | Массив словарей состоящий из названия сервиса в SD, номера порта сервиса и названия зоны в SD |
| sd_daemon_array.zone           | String  | *Undefined*             | Название зоны в SD, в которую будет записан сервис¹ |
| sd_daemon_array.name           | String  | *Undefined*             | Название сервиса в SD²        |
| sd_daemon_array.port           | Number  | *Undefined*             | Номер порта сервиса           |
| sd_daemon_service_monitor_name | String  | cassandra{{ sd_daemon_relocatable_suffix }}.service | Название сервиса в systemd   |
| sd_daemon_install              | Boolean | true                  | Флаг для установки sd_daemon  |
| sd_daemon_delete               | Boolean | false                 | Флаг для удаления sd_daemon   |
| sd_daemon_version              | Number  | 1.2                   | Верися sd-daemon              |
| sd_daemon_url                  | String  | `https://nexus.kontur.host/repository/kontur-yum/centos/zip/sd-daemon-{{ sd_daemon_version }}.jar.tgz` | Адрес пакета `sd-daemon` в Nexus |
| sd_daemon_relocatable_suffix   | String  | ""                    | Суффикс сервиса sd_daemon³    |
| sd_daemon_user                 | String  | sd_daemon             | Учетная запись, из-под которой работает сервис маячка |
| sd_daemon_group                | String  | sd_daemon             | Группа учетной записи, из-под которой работает сервис маячка |
| sd_daemon_max_heap_size        | String  | 80m                   | Максимальный размер heap для маячка |
| ansible_state_path             | String  | /home/ansible/state   | Временный каталог для ansible |

¹ — Зона должна существовать заранее

² — Для cassandra соответствует значению переменной `{{ cassandra_cluster_monitoring_alias }}_{CQL|Thrift}`, в зависимости от протокола

³ — Необходим, если на одном хосте живут больше одного инстанса сервиса. Для cassandra соответствует значению переменной `{{ cassandra_relocatable_suffix }}`

### Пример использования

```yaml
- name: example run sd_daemon
  hosts: all
  pre_tasks:
    - name: set vars for test role
      set_fact:
        sd_daemon_array:
          - name: "test_cql"
            port: "9042"
            zone: "default_cql"
          - name: "test_thrift"
            port: "9160"
            zone: "default_thrift"
  roles:
    - role: sd_daemon
```

### Теги

| Имя тега | Описание                           |
|----------|------------------------------------|
| config   | Только настройка сервиса sd_daemon |

### TODO

*

## Автор и поддержка

Автор роли — [Анна Яковлева](https://staff.skbkontur.ru/profile/yakovleva.as)

В случае недоступности автора, писать в Slack канал [#db_support](https://kontur.slack.com/archives/CE5S28Q5N)
