# Apache Cassandra <!-- omit from toc -->

Роль установки и настройки Apache Cassandra

## Содержание <!-- omit from toc -->

- [Возможности](#возможности)
- [Зависимости](#зависимости)
- [Все переменные](#все-переменные)
  - [Переменные настройки ОС](#переменные-настройки-ос)
  - [Дополнительные переменные](#дополнительные-переменные)
  - [Настройки server.properties](#настройки-serverproperties)
    - [Дефолтные параметры server.properties](#дефолтные-параметры-serverproperties)
  - [Настройка cassandra-env.sh](#настройка-cassandra-envsh)
    - [Дефолтные параметры cassandra-env.sh](#дефолтные-параметры-cassandra-envsh)
- [Пример запуска playbook](#пример-запуска-playbook)
  - [Один брокер на сервер](#один-брокер-на-сервер)
  - [Несколько брокеров на сервер](#несколько-брокеров-на-сервер)
- [Аутентификация](#аутентификация)
  - [SASL](#sasl)
    - [SASL/PLAIN](#saslplain)
      - [Пример конфигурации](#пример-конфигурации)
    - [SASL/Kerberos](#saslkerberos)
      - [Пример конфигурации](#пример-конфигурации-1)
    - [SASL/PLAIN and SASL/Kerberos](#saslplain-and-saslkerberos)
      - [Пример конфигурации](#пример-конфигурации-2)
  - [TLS(SSL)](#tlsssl)
    - [Пример конфигурации](#пример-конфигурации-3)
  - [TLS(SSL) and SASL/PLAIN](#tlsssl-and-saslplain)
    - [Пример конфигурации](#пример-конфигурации-4)
  - [TLS(SSL) and SASL/Kerberos](#tlsssl-and-saslkerberos)
    - [Пример конфигурации](#пример-конфигурации-5)
  - [TLS(SSL) and SASL/PLAIN and SASL/Kerberos](#tlsssl-and-saslplain-and-saslkerberos)
    - [Пример конфигурации](#пример-конфигурации-6)
- [Авторизация](#авторизация)
  - [ACL](#acl)

## Возможности

* Установка Apache Cassandra версий 2.1, 3.11, 4.1
* Настройка Apache Cassandra всех указанных версий

## Зависимости

| Роль      | Репозиторий                                            | Версия |
| ----------| -------------------------------------------------------| -------|
| Repo      | git@git.skbkontur.ru:ansible/repo.git                  | master |
| Java      | git@git.skbkontur.ru:ansible/java.git                  | master |

## Все переменные

Список переменных и их дефолтных значений можно найти в файле: [defaults/main.yml](defaults/main.yml)

| Переменная | Дефолтное значение | Возможные значения | Описание |
| --- | --- | --- | --- |
| cassandra_version\*\* | `-` | 2\.1<br />3\.11<br />4\.1 | Устанавливаемая версия Apache Cassandra |
| cassandra_download_url\*\* | `-` | <https://nexus.kontur.host/repository/kontur-yum/centos/zip/apache-cassandra-4.1.3-bin.tar.gz> | Ссылка для загрузки архива дистрибутива Cassandra |
| cassandra_download_checksum\*\* | `-` | sha256:da014999723f4e1e2c15775dac6aaa9ff69a48f6df6465740fcd52ca9d19ea88 | Чексумма для проверки целостности архива |
| cassandra_cluster_name\*\* | `-` | \- | Имя кластера кассандры. Обрати внимание, что изменить имя кластера после создания с сохранением данных - сложно и только с простоем. |
| cassandra_num_tokens\*\* | `-` | 16<br />64<br />256 | Количество токенов в кольце кассандры. Начиная с 4 версии рекомендуемое значение от 16 до 64. Обрати внимание, что после создания кластера изменить количество токенов в кластере невозможно! |
| cassandra_relocatable_suffix | `-` | _blob<br />_meta и тп | Суффикс, который будет добавлен к названию сервиса, утилитам nodetool, cqlsh, путям размещения кассандры и тп. Он нужен, чтобы установить несколько экземпляров разных кластеров кассандры на одном сервере. |
| cassandra_node_dc | `dc1` | dc1/dc2/dc3/dc0 и тп | Название логического дата-центра в кассандре. |
| cassandra_node_rack | `rack1` |  | Название логической стойки в кассандре. На практике все стойки называем одинаково и не используем распределение по стойкам, тк этот механизм не дает профита в размещении данных. |
| cassandra_endpoint_snitch | `SimpleSnitch` | SimpleSnitch<br />GossipingPropertyFileSnitch | Используемый Snitch. Обрати внимание, что SimpleSnitch ничего не знает про логические ДЦ, можно использовать в тестовых средах. Если надо распределить кластер по дата-центрам, то стоит использовать GossipingPropertyFileSnitch. |
| cassandra_partitioner | `org.apache.cassandra.dht.RandomPartitioner` | org.apache.cassandra.dht.Murmur3Partitioner <br />org.apache.cassandra.dht.RandomPartitioner | Указываем алгоритм, по которому данные будут распределяться по токенам. RandomPartitioner - устаревший алгоритм, который дает неравномерное распределение, рекомендуется использовать Murmur3Partitioner. |
| cassandra_data_file_directories | `/var/lib/cassandra/data` | /cassandra{{ cassandra_relocatable_suffix }}/data | Каталог хранения данных Apache Cassandra. |
| cassandra_commitlog_directory | `/var/lib/cassandra/commitlog` | /cassandra{{ cassandra_relocatable_suffix }}/commitlog | Каталог хранения коммитлогов Apache Cassandra. |
| cassandra_saved_caches_directory | `/var/lib/cassandra/saved_caches` | /cassandra{{ cassandra_relocatable_suffix }}/saved_caches | Каталог хранения кэша Apache Cassandra. |
| cassandra_hints_directory | `/var/lib/cassandra/hints` | /cassandra{{ cassandra_relocatable_suffix }}/hints | Каталог хранения хинтов Apache Cassandra. |
| cassandra_authenticator | `AllowAllAuthenticator` | AllowAllAuthenticator<br />PasswordAuthenticator | Включение/выключение требования обязательной аутентификации в кассандре. |
| cassandra_authorizer | `AllowAllAuthorizer` | AllowAllAuthorizer<br />CassandraAuthorizer | Включение/выключение требования обязательной авторизации в кассандре. |
| cassandra_cqlshrc_relocatable_location | `False` | True<br />False | Использовать альтернативное размещение cqlshrc. Применяется, когда на сервер устанавливается более одного экземпляра кассандры. |
| cassandra_native_transport_port | `9042` | \- | Номер порта для доступа к CQL. |
| cassandra_rpc_port | `9160` | \- | Номер порта для доступа к Thrift. |
| cassandra_jmx_port | `7199` | \- | Номер порта для доступа к JMX. |
| cassandra_storage_port | `7000` | \- | Номер порта для  взаимодействия между нодами кассандры по протоколу Gossip. |
| cassandra_ssl_storage_port | `7001` | \- | Номер порта для шифрованного взаимодействия между нодами кассандры по протоколу Gossip. |
| cassandra_start_rpc | `true` | true<br />false | Включение/выключение поддержки Thrift. Работает только в версиях \<= 3.11. |
| cassandra_concurrent_compactors | `-` | Для SSD дисков обычно 2 потока на диск, для HDD 1-2 на диск, в зависимости от нагрузки на IO. | Количество процессов компакшна на каждой ноде кластера. |
| cassandra_compaction_throughput_mb_per_sec | `16` | От 32 до 64 Mib/s для SSD дисков и от 16 до 32 для HDD дисков в зависимости от нагрузки на IO. | Скорость компакшна на нодах кластера. При больших скоростях компакшана может возникнуть деградация производительности кластера в целом. |
| cassandra_memtable_allocation_type | `heap_buffers` | heap_buffers<br />offheap_buffers | Место размещения мемтаблиц, в хипе или вне хипа. Производительность кассандры выше при размещении вне хипа. |
| cassandra_concurrent_reads | `32` | 16 \* number_of_drives | Количество параллелльных потоков на чтение с диска. |
| cassandra_concurrent_writes | `32` | 8 \* number_of_cores | Количество параллелльных потоков запись. |
| cassandra_concurrent_counter_writes | `32` | 8 \* number_of_cores | Количество параллелльных потоков запись. |
| cassandra_max_heap_size | \- | Обычно размер хипа устанавливается в пределах  от ¼ до ½ от размера оперативной памяти, но не более 8 Гб для CMS и не более 31 Гб для G1 (после увеличения размера хипа до \>32 Гб изменяется размер региона в G1). | Размер хипа отданный экземпляру кассандры. |
| cassandra_heap_newsize | \- | Обычно устанавливается в размере 1/3 от размера хипа. | Минимальный размер хипа, устанавливаемый при старте кассандры. |
| cassandra_gc_engine | `cms` | cms<br />g1gc | Указание использования конкретного GC. |
| cassandra_maxgc_pause_millis | \- | 200 mc | Целевая максимальная длинна GC паузы в G1 GC. |
| cassandra_max_hint_window_in_ms | 10800000 (3 часа) | 86400000 (24 часа) | Максимальное время жизни хинтов. |
|  |  |  |  |
| cassandra_jolokia_version | `1.7.1` |  | Устанавливаемая версия Jolokia |
| cassandra_jolokia_port | `7777` |  | Порт Jolokia |
** - обязательные переменные

### Переменные настройки ОС

| Переменная              | Дефолтное значение                          | Описание                                                 |
| ------------------------| --------------------------------------------| ---------------------------------------------------------|
| cassandra_sysctl_tune       | `true`                                      | Включает возможность изменения параметров в Linux        |
| cassandra_sysctl_params     | `{ name: vm.max_map_count, value: 262144 }` | Словарь с настройками ОС Linux                           |

### Дополнительные переменные

| Переменная                    | Дефолтное значение   | Описание                                                 |
| ------------------------------| ---------------------| ---------------------------------------------------------|
| cassandra_exec_start_post_command | `empty`              | Отправка аннотаций по запуску службы Cassandra               |
| cassandra_exec_stop_post_command  | `empty`              | Отправка аннотаций по остановки службы Cassandra             |

```yaml
cassandra_exec_start_post_command: "-/usr/bin/curl -XPOST -d '{\"desc\": \"Start cassandra\", \"tags\": \"cassandra,{{ env_label }},start,host:{{ ansible_fqdn }},id:{{ cassandra_broker_id }}\"}' 'https://graphite.skbkontur.ru/events/events'"
cassandra_exec_stop_post_command: "-/usr/bin/curl -XPOST -d '{\"desc\": \"Stop cassandra\", \"tags\": \"cassandra,{{ env_label }},stop,host:{{ ansible_fqdn }},id:{{ cassandra_broker_id }}\"}' 'https://graphite.skbkontur.ru/events/events'"
```

### Настройки server.properties

| Переменная                       | Дефолтное значение                                | Описание                                                        |
| ---------------------------------| --------------------------------------------------| ----------------------------------------------------------------|
| cassandra_server_properties_default  | [defaults](#дефолтные-параметры-serverproperties) | Cловарь с дефолтными переменными свойств Apache Cassandra           |
| cassandra_server_properties_override | `{}`                                              | Cловарь с переменными свойствам, который переопределяет/дополняет `cassandra_server_properties_default`|

> Не изменяй значения свойств в `cassandra_server_properties_default`

Для измениня дефолтного свойства `server.properties`:
- используй переменные из блока [Дефолтные параметры server.properties](#дефолтные-параметры-serverproperties)
- переопредели дефолтное значение свойства через `cassandra_server_properties_override`

```yaml
cassandra_delete_topic_enable: "false"
# OR
cassandra_server_properties_override:
  delete.topic.enable: "false"
```

Для добавления свойства в `server.properties`:
- используй переменную `cassandra_server_properties_override`

```yaml
cassandra_server_properties_override:
  auto.create.topics.enable: "false"
```

#### Дефолтные параметры server.properties

>>>
Пустые значения не добавляются в `server.properties`
Описания свойств [server.properties](https://cassandra.apache.org/documentation/#configuration)
>>>

| Свойство                                 | Переменная                                     | Дефолтное значение свойства                                               |
| -----------------------------------------| -----------------------------------------------| --------------------------------------------------------------------------|
| broker.id                                | cassandra_broker_id                                | `groups.cassandra.index(inventory_hostname) + 1`                              |
| broker.rack                              | cassandra_broker_rack                              | `empty`                                                                   |
| replica.selector.class                   | cassandra_replica_selector_class                   | `empty`                                                                   |
| delete.topic.enable                      | cassandra_delete_topic_enable                      | `true`                                                                    |
| listeners                                | cassandra_listeners                                | `'PLAINTEXT://' + ansible_fqdn\|string + ':' + cassandra_client_port\|string` |
| num.network.threads                      | cassandra_num_network_threads                      | `3`                                                                       |
| num.io.threads                           | cassandra_num_io_threads                           | `8`                                                                       |
| socket.send.buffer.bytes                 | cassandra_socket_send_buffer_bytes                 | `102400`                                                                  |
| socket.receive.buffer.bytes              | cassandra_socket_receive_buffer_bytes              | `102400`                                                                  |
| socket.request.max.bytes                 | cassandra_socket_request_max_bytes                 | `104857600`                                                               |
| log.dirs                                 | cassandra_data_dir                                 | `/tmp/cassandra-logs`                                                         |
| num.partitions                           | cassandra_num_partitions                           | `1`                                                                       |
| num.recovery.threads.per.data.dir        | cassandra_num_recovery_threads_per_data_dir        | `1`                                                                       |
| offsets.topic.replication.factor         | cassandra_offsets_topic_replication_factor         | `1`                                                                       |
| transaction.state.log.replication.factor | cassandra_transaction_state_log_replication_factor | `1`                                                                       |
| transaction.state.log.min.isr            | cassandra_transaction_state_log_min_isr            | `1`                                                                       |
| log.retention.hours                      | cassandra_log_retention_hours                      | `72`                                                                      |
| log.retention.bytes                      | cassandra_log_retention_bytes                      | `1073741824`                                                              |
| log.segment.bytes                        | cassandra_log_segment_bytes                        | `1073741824`                                                              |
| log.retention.check.interval.ms          | cassandra_log_retention_check_interval_ms          | `300000`                                                                  |
| zookeeper.connect                        | cassandra_zookeeper_connect                        | `localhost:2181`                                                          |
| zookeeper.connection.timeout.ms          | cassandra_zookeeper_connection_timeout_ms          | `18000`                                                                   |
| group.initial.rebalance.delay.ms         | cassandra_group_initial_rebalance_delay_ms         | `0`                                                                       |

### Настройка cassandra-env.sh

| Переменная         | Дефолтное значение                           | Описание                                                        |
| -------------------| ---------------------------------------------| ----------------------------------------------------------------|
| cassandra_env_default  | [defaults](#дефолтные-параметры-cassandra-envsh) | Cловарь с дефолтными переменными окружения Apache Cassandra         |
| cassandra_env_override | `{}`                                         | Cловарь с переменными окружения, который переопределяет/дополняет `cassandra_env_default`|

> Не изменяй значения переменных окружения в `cassandra_env_default`

Для измениня дефолтного значения переременной окружения `cassandra-env.sh`:
- используй переменные из блока [Дефолтные параметры cassandra-env.sh](#дефолтные-параметры-cassandra-envsh)
- переопредели дефолтное значение переменной окружения через `cassandra_env_override`

```yaml
cassandra_jmx_port: 10000
# OR
cassandra_env_override:
  jmx_port: 10000
```

Для добавления значения переменной окружения в `cassandra-env.sh`:
- используй переменную `cassandra_env_override`

```yaml
cassandra_env_override:
  gc_file_suffix: "-gc.log"
```

#### Дефолтные параметры cassandra-env.sh

>>>
Пустые значения не добавляются в `cassandra-env.sh`
Переменные `ENV` можно посмотреть в [cassandra-run-class.sh](https://github.com/apache/cassandra/blob/2.8.1/bin/cassandra-run-class.sh), [cassandra-server-start.sh](https://github.com/apache/cassandra/blob/2.8.1/bin/cassandra-server-start.sh) b [cassandra-run-class.sh](https://github.com/apache/cassandra/blob/2.8.1/bin/cassandra-run-class.sh)
>>>

| Свойство         | Переменная          | Дефолтное значение свойства                                            |
| -----------------| --------------------| -----------------------------------------------------------------------|
| log_dir          | cassandra_logs_dir      | `/var/log/cassandra`                                                       |
| cassandra_log4j_opts | cassandra_log4j_opts    | `-Dlog4j.configuration=file:' + cassandra_config_dir + '/log4j.properties` |
| scala_version    | cassandra_scala_version | `empty`                                                                |
| java_home        | cassandra_java_home     | `empty`                                                                |
| cassandra_heap_opts  | cassandra_heap_opts     | `-Xmx' + cassandra_heap_size + ' -Xms' + cassandra_heap_size`                  |
| cassandra_opts       | cassandra_jvm_opts      | `empty`                                                                |
| jmx_port         | cassandra_jmx_port      | `9999`                                                                 |
| cassandra_jmx_opts   | cassandra_jmx_opts      | `empty`                                                                |
| extra_args       | cassandra_extra_args    | `empty`                                                                |

> `cassandra_java_home: "/usr/lib/jvm/bellsoft-java17-full.x86_64"` == $JAVA_HOME/bin/java

## Пример запуска playbook

### Один брокер на сервер

```yaml
# playbook.yml
- hosts: cassandra
  become: yes
  roles:
    - cassandra
```

```yaml
# inventories
[cassandra]
cassandra01
cassandra02
cassandra03
```

### Несколько брокеров на сервер

> Переменную `cassandra_broker_id` обязательно надо задать вручную для каждого сервера!

```yaml
# playbook.yml
- hosts: instance0
  become: yes
  vars_files:
    - "cassandra_vars/{{ inventory_file | basename }}/instance0.yml"
  roles:
    - cassandra

- hosts: instance1
  become: yes
  vars_files:
    - "cassandra_vars/{{ inventory_file | basename }}/instance1.yml"
  roles:
    - cassandra
```

```yaml
# inventories
[instance0]
cassandra01-1 ansible_host=cassandra01.sys-msk.kontur-extern.ru cassandra_broker_id=1
cassandra02-2 ansible_host=cassandra02.sys-msk.kontur-extern.ru cassandra_broker_id=2
cassandra03-3 ansible_host=cassandra03.sys-msk.kontur-extern.ru cassandra_broker_id=3

[instance1]
cassandra01-4 ansible_host=cassandra01.sys-msk.kontur-extern.ru cassandra_broker_id=4
cassandra02-5 ansible_host=cassandra02.sys-msk.kontur-extern.ru cassandra_broker_id=5
cassandra03-6 ansible_host=cassandra03.sys-msk.kontur-extern.ru cassandra_broker_id=6
```

```yaml
# cassandra_vars/{{ inventory_file | basename }}/instance0.yml
---
cassandra_suffix: "-{{ cassandra_cluster_name }}-i0"
cassandra_client_port: 9090
cassandra_jmx_port: 10000
cassandra_jolokia_port: 8780

cassandra_data_dir: "/var/lib/cassandra/01"
```

```yaml
# cassandra_vars/{{ inventory_file | basename }}/instance1.yml
---
cassandra_suffix: "-{{ cassandra_cluster_name }}-i1"
cassandra_client_port: 9091
cassandra_jmx_port: 10001
cassandra_jolokia_port: 8781

cassandra_data_dir: "/var/lib/cassandra/10"
```

## Аутентификация

### SASL

> SASL (Simple Authentication and Security Layer) — фреймворк для аутентификации и безопасности данных, используемый в интернет-протоколах.

SASL может использоваться с `PLAINTEXT` или `SSL` в качестве транспортного уровня, используя протокол безопасности `SASL_PLAINTEXT` или `SASL_SSL` соответственно.

#### SASL/PLAIN

> SASL/PLAIN - простой механизм аутентификации по имени пользователя/паролю, который обычно используется с TLS для шифрования для реализации безопасной аутентификации.

| Переменная                      | Дефолтное значение                          | Описание                                       |
| --------------------------------| --------------------------------------------| -----------------------------------------------|
| cassandra_plain_enabled             | `false`                                     | Включает SASL/PLAIN в Cassandra                    |
| cassandra_plain_jvm_opts            | [defaults/main.yml](defaults/main.yml#L124) | Параметры JVM для настройки SASL/PLAIN в Cassandra |
| cassandra_plain_user_admin_password | `empty`                                     | Пароль для учетной записи администратора       |
| cassandra_plain_users_default       | [defaults/main.yml](defaults/main.yml#L127) | Список со служебными УЗ                        |
| cassandra_plain_users_override      | `[]`                                        | Список с дополнительными УЗ, который дополняет `cassandra_plain_users_default`|

##### Пример конфигурации

```yaml
# group_vars/{{ inventory_file | basename }}/main.yml
---
### SASL/PLAIN
cassandra_plain_enabled: true
cassandra_client_security_port: 9093

cassandra_server_properties_override:
  security.protocol: SASL_PLAINTEXT
  security.inter.broker.protocol: SASL_PLAINTEXT

  listeners: SASL_PLAINTEXT://{{ ansible_fqdn }}:{{ cassandra_client_security_port }}
  advertised.listeners: SASL_PLAINTEXT://{{ ansible_fqdn }}:{{ cassandra_client_security_port }}
  sasl.enabled.mechanisms: PLAIN
  sasl.mechanism.inter.broker.protocol: PLAIN
```

```yaml
# group_vars/{{ inventory_file | basename }}/secret.yml
---
cassandra_plain_user_admin_password: "PASSWORD"

cassandra_plain_users_override:
  - login: USER_NAME
    password: "PASSWORD"

```

#### SASL/Kerberos

> SASL/Kerberos — сетевой протокол аутентификации, который обеспечивает механизм взаимной аутентификации клиента и сервера перед установлением связи между ними.

| Переменная                             | Дефолтное значение                          | Описание                                          |
| ---------------------------------------| --------------------------------------------| --------------------------------------------------|
| cassandra_kerberos_enabled                 | `false`                                     | Включает SASL/Kerberos в Cassandra                    |
| cassandra_kerberos_recreate_keytab         | `false`                                     | Включает возможность пересоздать keytab           |
| cassandra_kerberos_jvm_opts                | [defaults/main.yml](defaults/main.yml#L137) | Параметры JVM для настройки SASL/Kerberos в Cassandra |
| cassandra_kerberos_broker_account_login    | `empty`                                     | Логин УЗ брокера                                  |
| cassandra_kerberos_broker_account_password | `empty`                                     | Пароль УЗ брокера                                 |

Подробное описание можно прочитать на [WIKI](https://wiki.skbkontur.ru/display/DBAAS/Cassandra+Kerberos).

##### Пример конфигурации

```yaml
# group_vars/{{ inventory_file | basename }}/main.yml
---
### SASL/Kerberos
cassandra_kerberos_enabled: true
cassandra_kerberos_recreate_keytab: false
cassandra_client_security_port: 9093

cassandra_server_properties_override:
  security.protocol: SASL_PLAINTEXT
  security.inter.broker.protocol: SASL_PLAINTEXT

  listeners: SASL_PLAINTEXT://{{ ansible_fqdn }}:{{ cassandra_client_security_port }}
  advertised.listeners: SASL_PLAINTEXT://{{ ansible_fqdn }}:{{ cassandra_client_security_port }}
  sasl.enabled.mechanisms: GSSAPI
  sasl.mechanism.inter.broker.protocol: GSSAPI
  sasl.kerberos.service.name: cassandra
  sasl.kerberos.principal.to.local.rules: RULE:[1:$1@$0](.*@SYS-MSK.KONTUR-EXTERN.RU)s/@.*//,DEFAULT
  # sasl.kerberos.principal.to.local.rules: RULE:[1:$1@$0](.*@KONTUR)s/@.*//,RULE:[1:$1@$0](.*@DEV.KONTUR.RU)s/@.*//,DEFAULT
```

```yaml
# group_vars/{{ inventory_file | basename }}/secret.yml
---
cassandra_kerberos_broker_account:
  host.domain:
    login: "host"
    password: "PASSWORD"

```

#### SASL/PLAIN and SASL/Kerberos

Для использования протокола SASL/Kerberos по умолчанию: `sasl.mechanism.inter.broker.protocol: GSSAPI`

Для использования протокола SASL/PLAIN по умолчанию: `sasl.mechanism.inter.broker.protocol: PLAIN`

##### Пример конфигурации

```yaml
# group_vars/{{ inventory_file | basename }}/main.yml
---
### SASL/Kerberos and SASL/PLAIN
cassandra_plain_enabled: true

cassandra_kerberos_enabled: true
cassandra_kerberos_recreate_keytab: false
cassandra_client_security_port: 9093

cassandra_server_properties_override:
  security.protocol: SASL_PLAINTEXT
  security.inter.broker.protocol: SASL_PLAINTEXT

  listeners: SASL_PLAINTEXT://{{ ansible_fqdn }}:{{ cassandra_client_security_port }}
  advertised.listeners: SASL_PLAINTEXT://{{ ansible_fqdn }}:{{ cassandra_client_security_port }}
  sasl.enabled.mechanisms: GSSAPI,PLAIN
  sasl.mechanism.inter.broker.protocol: GSSAPI # or PLAIN
  sasl.kerberos.service.name: cassandra
  sasl.kerberos.principal.to.local.rules: RULE:[1:$1@$0](.*@SYS-MSK.KONTUR-EXTERN.RU)s/@.*//,DEFAULT
  # sasl.kerberos.principal.to.local.rules: RULE:[1:$1@$0](.*@KONTUR)s/@.*//,RULE:[1:$1@$0](.*@DEV.KONTUR.RU)s/@.*//,DEFAULT
```

```yaml
# group_vars/{{ inventory_file | basename }}/secret.yml
---
cassandra_plain_user_admin_password: "PASSWORD"

cassandra_plain_users_override:
  - login: USER_NAME
    password: "PASSWORD"

cassandra_kerberos_broker_account:
  host.domain:
    login: "host"
    password: "PASSWORD"

```

### TLS(SSL)

| Переменная                      | Дефолтное значение                          | Описание                                         |
| --------------------------------| --------------------------------------------| -------------------------------------------------|
| cassandra_security_enabled          | `false`                                     | Включает SSL в Cassandra                             |
| cassandra_security_recreate_cert    | `false`                                     | Включает возможность пересоздать keytab          |
| cassandra_security_validity         | `365`                                       | Скрок жизни сертификатов/хранилища ключей в днях |
| cassandra_security_password         | `empty`                                     | Пароль для сертификатов/хранилища ключей         |

#### Пример конфигурации

```yaml
# group_vars/{{ inventory_file | basename }}/main.yml
---
### TLS(SSL)
cassandra_security_enabled: true
cassandra_security_recreate_cert: false
cassandra_client_security_port: 9093

cassandra_security_validity: 3650

cassandra_server_properties_override:
  security.protocol: SSL
  security.inter.broker.protocol: SSL

  listeners: SSL://{{ ansible_fqdn }}:{{ cassandra_client_security_port }}
  advertised.listeners: SSL://{{ ansible_fqdn }}:{{ cassandra_client_security_port }}

  ssl.keystore.location: "{{ cassandra_security_dir }}/CassandraServerSSLKeystore.jks"
  ssl.keystore.password: "{{ cassandra_security_password }}"
  ssl.key.password: "{{ cassandra_security_password }}"
  ssl.truststore.location: "{{ cassandra_security_dir }}/CassandraServerSSLTruststore.jks"
  ssl.truststore.password: "{{ cassandra_security_password }}"
  ssl.client.auth: required
  security.inter.broker.protocol: SSL
```

```yaml
# group_vars/{{ inventory_file | basename }}/secret.yml
---
cassandra_security_password: "PASSWORD"

```

### TLS(SSL) and SASL/PLAIN

#### Пример конфигурации

```yaml
# group_vars/{{ inventory_file | basename }}/main.yml
---
### TLS(SSL) and SASL/PLAIN
cassandra_plain_enabled: true

cassandra_security_enabled: true
cassandra_security_recreate_cert: false
cassandra_client_security_port: 9093

cassandra_security_validity: 3650

cassandra_server_properties_override:
  security.protocol: SASL_SSL
  security.inter.broker.protocol: SASL_SSL

  listeners: SASL_SSL://{{ ansible_fqdn }}:{{ cassandra_client_security_port }}
  advertised.listeners: SASL_SSL://{{ ansible_fqdn }}:{{ cassandra_client_security_port }}
  sasl.enabled.mechanisms: PLAIN
  sasl.mechanism.inter.broker.protocol: PLAIN

  ssl.keystore.location: "{{ cassandra_security_dir }}/CassandraServerSSLKeystore.jks"
  ssl.keystore.password: "{{ cassandra_security_password }}"
  ssl.key.password: "{{ cassandra_security_password }}"
  ssl.truststore.location: "{{ cassandra_security_dir }}/CassandraServerSSLTruststore.jks"
  ssl.truststore.password: "{{ cassandra_security_password }}"
  ssl.client.auth: required
```

```yaml
# group_vars/{{ inventory_file | basename }}/secret.yml
---
cassandra_security_password: "PASSWORD"

cassandra_plain_user_admin_password: "PASSWORD"

cassandra_plain_users_override:
  - login: USER_NAME
    password: "PASSWORD"

```

### TLS(SSL) and SASL/Kerberos

#### Пример конфигурации

```yaml
# group_vars/{{ inventory_file | basename }}/main.yml
---
### TLS(SSL) and SASL/Kerberos
cassandra_kerberos_enabled: true
cassandra_kerberos_recreate_keytab: false

cassandra_security_enabled: true
cassandra_security_recreate_cert: false
cassandra_client_security_port: 9093

cassandra_security_validity: 3650

cassandra_server_properties_override:
  security.protocol: SASL_SSL
  security.inter.broker.protocol: SASL_SSL

  listeners: SASL_SSL://{{ ansible_fqdn }}:{{ cassandra_client_security_port }}
  advertised.listeners: SASL_SSL://{{ ansible_fqdn }}:{{ cassandra_client_security_port }}
  sasl.enabled.mechanisms: GSSAPI
  sasl.mechanism.inter.broker.protocol: GSSAPI
  sasl.kerberos.service.name: cassandra
  sasl.kerberos.principal.to.local.rules: RULE:[1:$1@$0](.*@SYS-MSK.KONTUR-EXTERN.RU)s/@.*//,DEFAULT
  # sasl.kerberos.principal.to.local.rules: RULE:[1:$1@$0](.*@KONTUR)s/@.*//,RULE:[1:$1@$0](.*@DEV.KONTUR.RU)s/@.*//,DEFAULT

  ssl.keystore.location: "{{ cassandra_security_dir }}/CassandraServerSSLKeystore.jks"
  ssl.keystore.password: "{{ cassandra_security_password }}"
  ssl.key.password: "{{ cassandra_security_password }}"
  ssl.truststore.location: "{{ cassandra_security_dir }}/CassandraServerSSLTruststore.jks"
  ssl.truststore.password: "{{ cassandra_security_password }}"
  ssl.client.auth: required
```

```yaml
# group_vars/{{ inventory_file | basename }}/secret.yml
---
cassandra_security_password: "PASSWORD"

cassandra_kerberos_broker_account:
  host.domain:
    login: "host"
    password: "PASSWORD"

```

### TLS(SSL) and SASL/PLAIN and SASL/Kerberos

#### Пример конфигурации

```yaml
# group_vars/{{ inventory_file | basename }}/main.yml
---
### TLS(SSL) and SASL/Kerberos and SASL/PLAIN
cassandra_plain_enabled: true

cassandra_kerberos_enabled: true
cassandra_kerberos_recreate_keytab: false

cassandra_security_enabled: true
cassandra_security_recreate_cert: false
cassandra_client_security_port: 9093

cassandra_security_validity: 3650

cassandra_server_properties_override:
  security.protocol: SASL_SSL
  security.inter.broker.protocol: SASL_SSL

  listeners: SASL_SSL://{{ ansible_fqdn }}:{{ cassandra_client_security_port }}
  advertised.listeners: SASL_SSL://{{ ansible_fqdn }}:{{ cassandra_client_security_port }}
  sasl.enabled.mechanisms: GSSAPI,PLAIN
  sasl.mechanism.inter.broker.protocol: GSSAPI # or PLAIN
  sasl.kerberos.service.name: cassandra
  sasl.kerberos.principal.to.local.rules: RULE:[1:$1@$0](.*@SYS-MSK.KONTUR-EXTERN.RU)s/@.*//,DEFAULT
  # sasl.kerberos.principal.to.local.rules: RULE:[1:$1@$0](.*@KONTUR)s/@.*//,RULE:[1:$1@$0](.*@DEV.KONTUR.RU)s/@.*//,DEFAULT

  ssl.keystore.location: "{{ cassandra_security_dir }}/CassandraServerSSLKeystore.jks"
  ssl.keystore.password: "{{ cassandra_security_password }}"
  ssl.key.password: "{{ cassandra_security_password }}"
  ssl.truststore.location: "{{ cassandra_security_dir }}/CassandraServerSSLTruststore.jks"
  ssl.truststore.password: "{{ cassandra_security_password }}"
  ssl.client.auth: required
```

```yaml
# group_vars/{{ inventory_file | basename }}/secret.yml
---
cassandra_security_password: "PASSWORD"

cassandra_plain_user_admin_password: "PASSWORD"

cassandra_plain_users_override:
  - login: USER_NAME
    password: "PASSWORD"

cassandra_kerberos_broker_account:
  host.domain:
    login: "host"
    password: "PASSWORD"

```

## Авторизация

### ACL

| Переменная                           | Дефолтное значение  | Описание                          |
| -------------------------------------| --------------------| ----------------------------------|
| cassandra_acl_enabled                    | `false`             | Включает ACL в Cassandra              |
| cassandra_allow_everyone_if_no_acl_found | `true`              | Доступ ко всему разрешен для всех |
| cassandra_super_users                    | `User:admin`        | Суперпользователи                 |

`cassandra_allow_everyone_if_no_acl_found - true`:

- Если топик, группа или другой объект не имеют ни одной записи в списке ACL, то доступ к этому топику, группе или другому объекту разрешен для всех.
- Если топик, группа или другой объект имеет хотя бы одну ACL запись, то доступ к этому топику, группе или объекту разрешен тем, у кого есть соответствующие права, и суперпользователям.

`cassandra_allow_everyone_if_no_acl_found - false`:

- Если топик, группа или другой объект не имеют ни одной записи в списке ACL, то доступ к этому топику, группе или другому объекту разрешен только суперпользователям.
- Если топик, группа или другой объект имеет хотя бы одну ACL запись, то доступ к этому топику, группе или объекту разрешен тем, у кого есть соответствующие права, и суперпользователям.
