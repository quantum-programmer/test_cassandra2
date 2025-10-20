# Vector

[Vector](https://vector.dev/) - это легкий и сверхбыстрый инструмент с открытым исходным кодом для сбора, преобразования и направления логов, метрик и трассировок любым сервисам для дальнейшей обработки их.

Vector написан на языке программирования **Rust**.

[Rust regex syntax](https://docs.rs/regex/latest/regex/#syntax)

[Rustexp expression editor and tester](https://rustexp.lpil.uk/)

[Strptime](https://docs.rs/chrono/latest/chrono/format/strftime/index.html#specifiers)

## Примечание

На данный момент Vector не умеет отправлять метрики протоколом Graphite - [issues](https://github.com/vectordotdev/vector/issues/674).

Метрики можно отправлять использую протокол **StatsD** (TCP + UDP): **graphite-relay.skbkontur.ru:8125**

## Переменные

Полный список переменных и их дефолтных значений можно найти в файле: [defaults/main.yml](defaults/main.yml)

Для использования роли, необходимо объявить следующие переменные:

| Переменная                 | Дефолтное значение | Описание                                                    |
| ---------------------------| -------------------| ------------------------------------------------------------|
| vector_data_dir            | `/var/lib/vector`  | Каталог для созхранения состояния вектора                   |
| vector_config_type         | `toml`             | Тип файлов конфигураций                                     |
| vector_config_override     | `{}`               | Словарь с глобальными переменными Vector                    |
| vector_components_override | `{}`               | Словарь с параметрами компонетов (sources|transforms|sinks) |

> Для установки используются тестовые данные!
>
> Если указать **vector_components_override**, то тестовые данные не будут установлены!
>
> Роль не умеет удалять неактуальные добавленные компоненты, их нужно удалить самостоятельно!

## Пример использования

Роль можно использовать через плейбук:

```yaml
- hosts: all
  become: yes
  roles:
    - vector
```
### Отправка метрик на основе логов

```yaml
...
graphite_relay_host: graphite-relay.skbkontur.ru
graphite_relay_statsd_port: 8125
...
```

Добавляем **sources** и настариваем **multiline**:

```yaml
vector_components_override:
  sources:
    - name: kafka_log
      config:
        type: file
        include:
          - "/var/log/kafka-clustertesting-i0/server.log"
        read_from: "end"
        multiline:
          start_pattern: '^\[\d+-\d+-\d+ \d+:\d+:\d+,\d+\]'
          mode: "halt_before"
          condition_pattern: '^\[\d+-\d+-\d+ \d+:\d+:\d+,\d+\]'
          timeout_ms: 1000
  ...
```

Добавляем **transforms**:

```yaml
vector_components_override:
  ...
  transforms:
    - name: kafka_log_remap
      config:
        type: "remap"
        inputs:
          - kafka_log
        source: |
          . = parse_regex!(.message, r'(?m)^\[(?P<timestamp>.*?)\] (?P<level>\w+) (?P<message>(.|\n)*)')
          .timestamp = replace(.timestamp, ",", ".")
          .@timestamp = parse_timestamp!(.timestamp, format: "%F %T%.3f")
          del(.timestamp)

    - name: kafka_log_filter
      config:
        type: "filter"
        inputs:
          - kafka_log_remap
        condition: |
          .level == "ERROR"

    - name: kafka_log_error_total
      config:
        type: "log_to_metric"
        inputs:
          - kafka_log_filter
        metrics:
          - type: "counter"
            field: "level"
            name: "error_total"
            namespace: "{{ kafka_monitoring_metrics_prefix }}.{{ ansible_host }}"

    - name: kafka_log_to_metric
      config:
        type: "aggregate"
        inputs:
          - kafka_log_error_total
        interval_ms: 10_000
  ...
```

Добавялем **sinks**:

```yaml
vector_components_override:
  ...
  sinks:
    - name: kafka_statsd
      config:
        type: statsd
        inputs:
          - kafka_log_to_metric
        address: "{{ graphite_relay_host }}:{{ graphite_relay_statsd_port }}"
        default_namespace: "{{ kafka_monitoring_metrics_prefix }}.{{ ansible_host }}"
        mode: "tcp"
```

## Отправка логов

```yaml
secret.yml
...
vector_elk_relay_authorization_key_staging: "..."
vector_elk_relay_authorization_key_production: "..."
...
```

> Используем **sources** и **transforms** из прошлого примера

Добавялем **sinks**:

```yaml
vector_components_override:
  ...
  sinks:
    ...
    - name: kafka_http
      config:
        type: http
        inputs:
          - kafka_log_filter
        uri: "https://elk-relay3.skbkontur.ru:443/logs/INDEX_NAME"
        method: "post"
        compression: "none"
        encoding.codec: "json"
        framing.method: "newline_delimited"

        request.headers:
          Authorization: "{{ vector_elk_relay_authorization_key_staging }}"
```
