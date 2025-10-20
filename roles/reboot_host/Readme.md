# Перезагрузка хостов после обновления ОС

Пример плейбука для перезагрузки

```yaml
- hosts: all
  serial: 1
  tasks:
  - name:
    set_fact:
      current_hostname: "{{ ansible_ssh_host }}"

- hosts: all
  serial: 1
  become: yes
  vars_files:
    - secret.yml
  roles:
    - reboot_host
```

Для перезагрузки, даже если она не требуется для применения обновлений, нужно определить переменную `reboot_host_force: true`.

Для аннотаций должна быть определена переменая `reboot_host_triggered_by`

Для возможности отправки уведомлений в MM должна быть определена переменная `cassandra_restart_mm_incoming_webhook` — веб-хук для нужного канала в Slack.

```yaml
slack_incoming_webhook:
  - slack/webhook/value1
  - slack/webhook/value2
```

## Теги

| Тег    | Выполняемые действия                                  |
|--------|-------------------------------------------------------|
| all    | Остановка всех БД, перезагрузка хоста, запуск всех БД |
| stop   | Остановка всех БД                                     |
| reboot | Перезагрузка хоста, не использовать без `stop`        |
| start  | Запуск всех БД                                        |

## Для Cassandra

Должны быть определены

* `cassandra_cluster_monitoring_alias` — для отправки аннотаций и уведомлений в Slack
* `cassandra_restart_notifications_on: true` — для включения уведомлений в Slack
* `cassandra_restart_mm_notification_channel_dba` - Каенал для уведомления DBA
* `cassandra_restart_mm_notification_channel_client` - Канал для уведомлдения Клиеннтов, для работы уведомления необходимо добавить бота в канал. 

Уведомление прийдёт в каналы, которые указаны в списках: `cassandra_restart_mm_notification_channel_dba` и `cassandra_restart_mm_notification_channel_client`
