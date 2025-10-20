# cassandra-restart - ansible role

Выполняет перезапуск Cassandra на целевой машине.

## Уведомления

Для работы уведомлений `cassandra_restart_notifications_on` должна быть `true` и должны быть объявлены переменные

* `cassandra_restart_mm_notification_channel_dba` | `cassandra_restart_mm_notification_channel_client`
* `cassandra_restart_mm_notification_channel_dba` канал для уведомления ДБА и СДИ
* `cassandra_restart_mm_notification_channel_client` канал для уведомления клиентов, для отправки уведомлений бот должен быть добавлен в канал отправляемого сообщения

Уведомление прийдёт в каналы, которые указаны в списках: `cassandra_restart_mm_notification_channel_dba` и `cassandra_restart_mm_notification_channel_client`

```
cassandra_restart_mm_notification_channel: 
 - "dbaas_automation"
 - "dbaas_sdi"
 - "@personal_channel" 
```

## Теги

* `restart` — перезапуск, нужно делать с `serial: 1`
* `stop` — остановка
* `start` — запуск
* `disable` — остановка и отключение сервиса cassandra
