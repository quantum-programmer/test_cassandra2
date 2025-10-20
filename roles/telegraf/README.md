# Telegraf

Роль установки и настройки Telegraf

## Зависимости

- Для работы роли на хост с Ansible должен быть установлен jmespath:
```pip install jmespath```
- При использовании скрипта для определения ДЦ (server_location.py) необходимо сначала установить роль [python](https://git.skbkontur.ru/ansible/python) и библиотеку netaddr для запуска с **python3** (```pip install netaddr```).

## Стандартные переменные

Для использования роли, необходимо объявить следующие переменные

 Имя | Тип | Значение по умолчанию | Описание
---- | --- |:---------------------:| --------
graphite_prefix | string | `Trash_Test_Etc` | Префикс для метрик в Graphite
graphite_prefix_additional | string | `.telegraf` | Переменная необходима для поддержки обратной совместимости, подробности читайте [ниже](#625f63bf20ab67e5276d7f1697f0ed4fba84816d)
telegraf_graphite_template | string | `host.measurement.tags.field` | Шаблон пути плоских метрик в графите
telegraf_graphite_tag_support | bool | `False` | Включить отправку тегированных метрик в графит.<details><summary>**NOTE**</summary> если включены тегированные метрики, то префикс из переменной `graphite_prefix` будет добавляться к тегу `name` каждой метрики, а значение `telegraf_graphite_template` полностью игнорироваться. Поэтому для тегированных метрик лучше переопределить `graphite_prefix: ""`. [Документация](https://github.com/influxdata/telegraf/blob/master/plugins/serializers/graphite/README.md#graphite_tag_support). </details>
telegraf_tags | dict | `{}` | Переменные для конфигурирования тегов. См. [пример](#пример-конфигурации)
telegraf_plugins_default | dict | см. [default/main.yml](defaults/main.yml) | Cловарь с описанием плагинов
telegraf_plugins_override | dict | `{}` | Cловарь с описанием плагинов, который переопределяет **telegraf_plugins_default**
telegraf_plugins_extra | dict | `{}` | Cловарь с описанием дополнительных конфигов в `/etc/telegraf/telegraf.d/`
telegraf_additional_config_files | dict | `{}` | Cловарь с описанием дополнительных файлов конфигов в `/etc/telegraf/telegraf.d/`
telegraf_umask | string | `undefined` | Можно переопределить umask с которым запускается демон. По умолчанию systemd использует 0022
telegraf_user | string | `undefined` | Можно переопределить пользователя из под которого запускается демон. По умолчанию пользователь `telegraf`
telegraf_group | string | `undefined` | Можно переопределить группу из под которой запускается демон. По умолчанию используется группа `telegraf`
telegraf_infuxe_repo_priority | bool | `False` | Задает priority=1 для репозитория infuxdb, это позволяет устанавливать latest версию telegraf без указания номера версии
telegraf_package_name | string | `telegraf` | Для установки КОНКРЕТНОЙ версий телеграфа в CentOS из официального репозитория influxdb сделай `telegraf-1.21.4-1.x86_64`
telegraf_package_state | string | `present` | Состояние пакета (`present`, `absent`, `latest`)
telegraf_package_is_dep | bool | `false` | Флаг, указывающий то что мы устанавливаем deb-пакет НЕ из репозитория (ссылка формата https://dl.influxdata.com/telegraf/releases/telegraf_1.17.3-1_amd64.deb, путь в локальной файловой системе /root/telegraf_1.17.3-1_amd64.deb, ftp ссылка и т.д.)
telegraf_nexus_repo | bool | `False` | Флаг, указывает на использование проксирепозитория nexus вместо оригинального influxdata репозитория


Переменные дополнительных скриптов

 Имя | Тип | Значение по умолчанию | Описание
---- | --- |:---------------------:| --------
telegraf_additional_scripts_diskspace_byte_unit | string | `gigabyte` | Единицы измерени отправляемых метрик
telegraf_additional_scripts_diskspace_exclude_filters | string | `^/boot, ^/home` | Список исключаемых разделов
telegraf_additional_scripts_diskspace_metric_prefix | string | `disk` | Префикс отправляемых метрик формата `<префикс>.<раздел>.<единица_измерения>_<мера>`

## Пример плейбука

Роль можно использовать через плейбук.

```yaml
- hosts: all
  become: yes
  roles:
    - telegraf
```

Пример переопределения **inputs** плагинов. :warning: Внимание! дефолтные inputs плагины переопределятся

```yaml
# Только необходимые input плагины
- hosts: mongodb
  become: yes
  roles:
    - role: telegraf
      # Таким образом получим только два input плагина - mem и mongodb
      telegraf_plugins_override:
        inputs:
          - mem
          - mongodb:
              servers: ["mongodb://cheburek:{{ secret_mongodb_password }}@127.0.0.1:27017"]
```

Пример использования дополнительных плагинов.

```yaml
- hosts: zookeeper
  become: yes
  roles:
    - role: telegraf
      telegraf_plugins_extra:
        inputs:
          - zookeeper:
              servers: ["localhost:2181"]
```

Пример использования скрипта для определиня ДЦ (server_location.py).

```yaml
- hosts: all
  become: yes
  roles:
    - role: python
    - role: telegraf
      telegraf_plugins_extra:
        inputs:
            - exec:
                commands:
                  - python /etc/telegraf/scripts/server_location.py
                data_format: graphite
                templates:
                  - measurement.field.field*
```

Пример установки telegraf через rpm пакет

```yaml
- role: telegraf
  telegraf_package_name: https://dl.influxdata.com/telegraf/releases/telegraf-1.17.3-1.x86_64.rpm
  telegraf_plugins_extra:
    inputs:
      - mongodb:
          servers: ["mongodb://{{ mongodb_user_root }}:{{ mongodb_user_pass }}@127.0.0.1:27017"]
```

Пример установки telegraf через deb пакет

```yaml
- role: telegraf
   telegraf_package_name: https://dl.influxdata.com/telegraf/releases/telegraf_1.17.3-1_amd64.deb
   telegraf_package_is_dep: true # Обратите внимание, что в отличие от rpm - нам нужен этот флаг
   telegraf_plugins_extra:
    inputs:
      - mongodb:
          servers: ["mongodb://{{ mongodb_user_admin }}:{{ mongodb_user_pass }}@127.0.0.1:27017"]
```

Пример использования скрипта для получения используемого дискового пространства c поддержкой `disk label` (disk_space.py).

```yaml
- hosts: all
  become: yes
  roles:
    - role: python
    - role: telegraf
      telegraf_plugins_extra:
        inputs:
          - exec:
              commands:
                - python /etc/telegraf/scripts/disk_space.py /etc/telegraf/scripts/telegraf_disk_space.conf
              data_format: graphite
              templates:
                - measurement.field.field*
```

Для возможности скачивания роли в процессе установки необходимо в `requirements.yml` прописать репозиторий.

```yaml
- name: telegraf
  src: git@git.skbkontur.ru:ansible/telegraf.git
  scm: git

# при использовании скрипта для определиня ДЦ (server_location.py)
- name: python
  src: git@git.skbkontur.ru:ansible/python.git
  scm: git
```

Для создания нескольких файлов конфигураций в каталоге `/etc/telegraf/telegraf.d/`

```yaml
- hosts: zookeeper
  become: yes
  roles:
    - role: telegraf
      telegraf_additional_config_files:
        - name: zookeeper_config
          config:
            inputs:
              - zookeeper:
                  servers: ["localhost:2181"]

- hosts: mongodb
  become: yes
  roles:
    - role: telegraf
      telegraf_additional_config_files:
        - name: mongodb_config
          config:
            inputs:
              - mongodb:
                  servers: ["mongodb://cheburek:{{ secret_mongodb_password }}@127.0.0.1:27017"]
```

> `telegraf_additional_config_files` может работать совместно с `telegraf_plugins_extra`
> `telegraf_plugins_extra.conf` добавлено в исключение для `telegraf_additional_config_files`

```yaml
- hosts: all
  become: yes
  roles:
    - role: telegraf
      telegraf_plugins_extra:
        inputs:
          - zookeeper:
              servers: ["localhost:2181"]
      telegraf_additional_config_files:
        - name: mongodb_config
          config:
            inputs:
              - mongodb:
                  servers: ["mongodb://cheburek:{{ secret_mongodb_password }}@127.0.0.1:27017"]
```

## Пример конфигурации

Для удобства использования все переменные рекомендуется вынести в отдельный файл.
Например, `telegraf.yml`.

```yaml
graphite_prefix: 'SRS.telegraf'
graphite_prefix_additional: ''

telegraf_tags:
  hosts_group: 'hadoop'
  environment: "production"
  project: 'SRS'

telegraf_plugins_default:
  outputs:
    - graphite:
        servers: ["graphite-relay.skbkontur.ru:2003"]
        prefix: ""
        template: "host.measurement.tags.field"
        graphite_tag_support: true
  inputs:
    - mem
    - system
    - cpu:
        percpu: true
        totalcpu: true
        fielddrop:
          - "time_*"
    - disk:
        ignore_fs:
          - tmpfs
          - devtmpfs
          - devfs
          - overlay
          - aufs
          - squashfs
    - diskio:
        skip_serial_number: true
        tagdrop:
          name:
            - "md126"
    - net:
        interfaces:
          - "eth0"
          - "team0"

telegraf_plugins: "{{ telegraf_plugins_default }}"
```

Для запрета на отправку в указанный output конкретных метрик определите параметр `tagdrop`. Например, если не нужны метрики с раздела `/boot`, определите параметр следующим образом.

```yaml
    - disk:
        tagdrop:
          path:
            - "/boot*"
```

Подробнее читайте [здесь](https://docs.influxdata.com/telegraf/v1.15/administration/configuration).

Пример использования вложенных таблиц, поддерживается вложенность 2 уровня.

```yaml
# nested arrays of tables
# tags[]
telegraf_plugins_extra:
  processors:
    - regex:
        tags[]:
          key: "container_image"
          pattern: "^.*:(.*)@sha256$"
          replacement: "${1}"
# output
  [[processors.regex]]
    [[processors.regex.tags]]
      key = "container_image"
      pattern = "^.*:(.*)@sha256$"
      replacement = "${1}"

# nested tables из примера выше про boot, добавлено для сравнения вывода с [] и без [] в имени.
# tags
telegraf_plugins_extra:
  processors:
    - regex:
        tags:
          key: "container_image"
          pattern: "^.*:(.*)@sha256$"
          replacement: "${1}"
# output
  [[processors.regex]]
    [processors.regex.tags]
      key = "container_image"
      pattern = "^.*:(.*)@sha256$"
      replacement = "${1}"
```

Подробнее читать [здесь](https://toml.io/en/v0.3.0#array).

## Использование метрик скрипта `server_location.py` в Grafana

Метрика, отправляемая этим сриптом, позволяет выбирать хосты по тегам по дата-центрам. Для этого нужно в переменной с именами хостов включить `Value groups/tags (Experimental feature)`.

![Добавление тегов](files/tag_adding.png)

- В `Tags query` указывается запрос, возвращающий все имена дата-центров. Это будут теги.
- В `Tag values query` указывается запрос, который вернёт имена хостов для каждого из дата-центров.

После этого при выборе хостов можно будет не только отметить нужные серверы, но и выбрать все хосты в одном или нескольких дата-центрах.

![Использование тегов](files/tag_usage.png)

## Changelog

### 034832bd5199ae21264d66ae64cb33b84f0936c7
- Добавлена переменная `telegraf_graphite_template` для переопределения шаблона пути плоских метрик в графите
- Добавлена переменная `telegraf_graphite_tag_support` для включения теговых метрик в графите

### 0e92b17c564f4c83ba8c74c953072e4168a4b8af

- Добавлена возможность заводить именные конфиги
- Объявлена переменная `telegraf_additional_config_files` для определения именных конфигов

### 8e1661ea1320a4fc157b23f6fa1c047e873f64a2

- Добавлен скрипт получения используемого дискового пространства c поддержкой `disk label` портированный с diamond.
- Изменено условие блока `additional scrips` для использование переменной `telegraf_additional_scripts` в качестве шаблона поиска.
- Вынесено копирование расширенных скриптов в файл `additional_script.yml` для возможности копирования по циклу.
- Перенесено список зависимых пакетов в переменную `telegraf_additional_scripts`
- Объявлена переменная `telegraf_additional_scripts_diskspace_byte_unit` для определения списка выходных единиц измерения для скрипта disk_space.py
- Объявлена переменная `telegraf_additional_scripts_diskspace_exclude_filters`, которая содержит список исключаемых разделов скрипта disk_space.py
- Объявлена переменная `telegraf_additional_scripts_diskspace_metric_prefix` для определения префикса отправляемых метрик скрипта disk_space.py

### 7286c564cb6f73d9643ae318769c40951f8bb3d3

- Добавлен скрипт и запускающий его плагин для определения датацентра сервера в переменную `telegraf_plugins_default`.
- Объявлена переменная `telegraf_additional_scripts_dir` для хранения дополнительных скриптов. По умолчанию скрипты будут копироваться в каталог `/etc/telegraf/scripts`.
- Объявлена переменная `telegraf_additional_scripts`, которая содержит список скриптов для копирования из каталога `files`.
- Добавлена зависимость для выполнения Python скриптов в файлах `requirements.txt` и `meta/requirements.yml`.

### 625f63bf20ab67e5276d7f1697f0ed4fba84816d

- Захардкоженный путь до метрик `telegraf` в префиксе `prefix: '{{ graphite_prefix }}.telegraf'` теперь можно убрать, если переопределить переменную `graphite_prefix_additional: ''`. Её значение по-умолчанию `.telegraf`. Это сделано для того, что бы уменьшить путь для метрик, если нужно, и сохранить обратную совместимость.
- Объявлена переменная `graphite_prefix: 'Trash_Test_Etc'`. Она использовалась, но не была определена. По умолчанию она ведет в безопасное место для мусорных метрик.
- Единственная переменная `telegraf_plugins` перенесена из vars/main.yml в defaults/main.yml.

### e1b310af4f0118dcdc83bde723c25b4756b5b939

Для установки используется официальный репозиторий: 'https://repos.influxdata.com'

### 0e23b605e92671da38ed3adfce22d2b875afd6ba

Убрана зависимость от роли common. Все переменные из зависимости включены в роль.

### 78568af06bcc0fb9a37e1835790005e188c11a12

Исходная роль
