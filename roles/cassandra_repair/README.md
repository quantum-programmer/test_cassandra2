# cassandra_repair role ansible

Добавление кластера CassandraDB в Reaper. Ответственные [DBaaS](https://staff.skbkontur.ru/department/3232)

## Возможности

* Добавление кластера Cassandra в Reaper
* Добавление кластера Cassandra с портом JMX отличным от значения по умолчанию в Reaper
* Добавление кластера Cassandra при включенной аутентификации на JMX в Reaper (поддерживается Reaper 2.1+)

## Зависимости

У этой роли нет зависимостей. Нужны лишь доступный по JMX кластер Cassandra и доступный по HTTP без аутентификации Reaper.

## Платформы

Эта роль прошла тестирование на следующих платформах

* Centos7
* ~~Centos8~~
* ~~Debian 9~~
* ~~Debian 10~~
* ~~Ubuntu 1804~~
* ~~Ubuntu 2004~~

## Использование

#### Обязательные переменные

Для минимальной установки необходимо указать значения следующих переменных.

| Имя                           | Тип    | Описание                     |
|-------------------------------|--------|------------------------------|
| cassandra_repair_cluster_name | String | Имя кластера Cassandra, как в конфигурации кластера. Будет приведено к нижнему регистру внутри роли |
| cassandra_repair_reaper_host  | String | Имя хоста, на котором работает Reaper |

Пример запуска роли может выглядеть следующим образом

```yaml
- name: example run cassandra_repair
  hosts: cassandra
  roles:
    - role: cassandra_repair
      cassandra_repair_reaper_host: reaper.example
      cassandra_repair_cluster_name: cluster_name
```

#### Все остальные переменные

Эти переменные при необходимости можно переопределить.

| Имя                                   | Тип    | Значение по умолчанию | Описание |
| --------------------------------------|--------| ----------------------|----------|
| cassandra_repair_cluster_jmx_port     | Number | 7199                  | Номер JMX порта кластера Cassandra                  |
| cassandra_repair_cluster_jmx_username | String | undefined             | Имя пользователя для подключения к кластеру Cassandra по JMX (поддерживается Reaper 2.1+) |
| cassandra_repair_cluster_jmx_password | String | undefined             | Пароль для подключения к кластеру Cassandra по JMX (поддерживается Reaper 2.1+) |
| cassandra_repair_reaper_protocol      | String | 'http'                | Протокол `http` или `https`, по которому доступен reaper|
| cassandra_repair_reaper_port          | Number | 8080                  | Номер порта Reaper |

#### Теги

В роли не используются теги.

### TODO

* Влить эту роль в роль `cassandra`.


### Автор и поддержка

Автор роли - [izalozhnih](https://staff.skbkontur.ru/profile/izalozhnih)

В случае недоступности автора писать в канал в слаке [#db_support](https://kontur.slack.com/archives/CE5S28Q5N)
