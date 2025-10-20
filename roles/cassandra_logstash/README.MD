# Cassandra-logstash

Роль для установки пропатченого Logstash, умеющего отправлять логи на шлюз Hercules.
Логи полетят в кибану и Sentry (в Sentry отобразятся только логи уровня ERROR и FATAL).
Внимание!! Версия логстеша 6.6.1 не работает под Java 11!

## Что делает роль

* устанавливает и обновляет java
* устанавливает Logstash выбранной версии из Nexus
* настраивает параметры запуска Logstash в качестве сервиса
* добавляет необходимые файлы и библиотеки для отправки на шлюз Hercules (hercules.yml)
* устанавливает плагины к Logstash (plugins.yml)
* генерирует конфигируционные файлы (config.yml)
* исключает попадание логов logstash в `/var/log/messages`

## Описание конфигурационных файлов

### Input: Задает лог для отправки

Пример:

```ruby
input {
  file {
    path => "/var/log/cassandra{{ cassandra_logstash_relocatable_suffix }}/gc.log.*.current"
    tags => ["cassandra_gc{{ cassandra_logstash_relocatable_suffix }}"]
  }
}
```

### Filter: Задает правила фильтрации лога

Можно использовать плагины logstash

### Output: Правила отправки логов

Если надо отправить значение в графит:

```ruby
output {
  if "cassandra_gc_stoptheworld{{ cassandra_logstash_relocatable_suffix }}" in [tags] {
    statsd {
      namespace => "{{ cassandra_gc_graphite_prefix }}.{{ cassandra_cluster_monitoring_alias }}"
      timing => {
        "GC.StopTheWorld" => "%{duration}"
      }
      host => "{{ cassandra_logstash_graphite_relay_host }}"
      port => 8125
    }
  }
}
```

Если отправляем в кибану:

```ruby
output {
  if "cassandra_system_log{{ cassandra_logstash_relocatable_suffix }}" in [tags] {
    http {
      url => "{{ logstash_hercules_url }}"
      http_method => "post"
      index => "{{ logstash_cassandra_hercules_index }}"
      headers => ["apiKey", "{{ hercules_api_key }}"]
      connect_timeout => "60"
      socket_timeout => "65"
      keepalive => "true"
      request_timeout => "60"
      automatic_retries => "5"
      retry_non_idempotent => "true"
    }
  }
}
```

## Добавление роли

Чтобы подключить роль, добавляем в `requirements.yml`

```yaml
- name: cassandra_logstash
  src: git@git.skbkontur.ru:ansible/cassandra_logstash.git
  scm: git
```

## Используемые переменные

### Logstash

```yaml
#!!необходимо задать в переменных окружения
logstash_hercules_stream: "{{ logs_dbaas_cloud|logs_dbaas_prod }}" #(в зависимости от окружения)
hercules_api_key: "{{ hercules_api_key_cloud|hercules_api_key_prod }}" #(в зависимости от окружения)
#!!апи-ключи прописываем в секрете в формате
hercules_api_key_cloud: "XXX"
hercules_api_key_prod: "XXX"
# Уровень отправляемых в Геркулес логов можно понизить
cassandra_logstash_log_level: debug
```
