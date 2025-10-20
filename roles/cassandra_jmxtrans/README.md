# cassandra_jmxtrans role ansible

Роль для настройки мониторинга кассандры с использованием jmxtrans

## Возможности

* Настройка конфигурационных файлов для сбора метрик
* Обновление конфигурационных файлов
* Удаление конфигурационных файлов

## Зависимости

Эта роль не может существовать без ролей:

* jmxtrans

jmxtrans вы должны установить самостоятельно, например ролью [jmxtrans](https://git.skbkontur.ru/ansible/jmxtrans)

## Платформы

Эта роль прошла тестирование на следующих платформах

* Centos7

## Использование

Необходимо объявить переменную `jmxtrans_cassandra_clusters`.

### Все переменные

| Имя                          | Тип        | Значение по умолчанию         | Описание                                  |
| ---------------------------- |------------| ------------------------------|-------------------------------------------|
| jmxtrans_cassandra_clusters¹ | Dictionary | `undefined`                   | Словарь с параметрами кластеров кассандры |
| jmxtrans_graphite_relay_host | String     | `graphite-relay.skbkontur.ru` | IP адрес или имя хоста графита            |
| jmxtrans_graphite_relay_port | Number     | `2003`                        | Порт графита                              |

¹ пример определения переменной:

```yaml
jmxtrans_cassandra_clusters:
  - cluster_name: "TestCluster"         # Имя кластера из настроек кассандры
    jmx_port: "7199"                    # JMX порт кластера
    enable_jmxtrans: true               # True — добавление/обновление конфигурации, False ­— удаление
    cassandra_version: "3.X"            # Версия кассандры в формате "N.*"
    hosts: "{{ groups['testing_db'] }}" # Список нод кластера
    jmx_username: ""                    # Имя пользователя JMX
    jmx_password: ""                    # Пароль пльзователя JMX
    graphite_prefix: DB.{{ project_name }}.{{ environment_type }}.Cassandra.{{ cassandra_cluster_monitoring_alias }}
```

### Пример запуска роли

```yaml
- name: example run cassandra_jmxtrans
  hosts: all
  roles:
    - role: jmxtrans
    - role: cassandra_jmxtrans
```

## TODO

* Развивать этут роль не планируем, в свете перехода на тегированные метрики.

## Автор и поддержка

Автор роли: [Анна Яковлева](https://staff.skbkontur.ru/profile/yakovleva.as)

В случае недоступности автора, писать в канал в слаке [#db_support](https://kontur.slack.com/archives/CE5S28Q5N) для дежурного по кассандре `@cassandra_duty`.
