# zabbix_agent_linux role ansible

Installed Zabbix agent on host

## Возможности

* Установка zabbix_agent_linux
* Игнорирование установки на виртуальные машины
* Выставление zabbix_agent_linux_complete для дедупликации выполнения

## Зависимости

Эта роль не может существовать без ролей:

* role

## Системные требования

* Доступ к https://nexus.kontur.host/
* Установленный  пакет sudo

## Платформы

Эта роль прошла тестирование на следующих платформах

* Centos7
* Centos8
* Alma 8
* Alma 9
* Alma 10
* Debian 11
* Debian 12
* Ubuntu 20
* Ubuntu 22
* Ubuntu 24
* Rocky 8
* Rocky 9

## Использование

#### Обязательные переменные

Для минимальной установки необходимо указать следующие значения.

| Имя                                             |   Тип            | Описание                     |
| ----------------------------------------------- |------------------| -----------------------------|
| zabbix_psk_key |      String      |   Ключ для подключения к Zabbix server запрашивать у @dcinfra (переменная приватная, лучше хранить ее в Ansible Vault) |


Пример запуска роли может выглядеть следующим образом

```
- name: example run zabbix_agent_linux
  hosts: all
  remote_user: user
  become: true
  become_method: sudo
  become_user: root
  roles:
    - role: zabbix_agent_linux
      vars:
        zabbix_psk_key: zabbix_psk_key_secret
```

#### Все переменные


| Имя                                             |   Тип            | Дефолтное значение  | Описание                   |
| ----------------------------------------------- |------------------| --------------------|----------------------------|
| zabbix_centos_package_list   |    List        |  cм default           | список утилит для установки на Centos  |
| zabbix_deb_package_list   |    List       |  см Default               |список утилит для установки на Deb дистрибутивы |
| zabbix_server_list   |    Dict        |  'sys-msk.kontur-extern.ru': 192.168.133.103 | список доменных имен Zabbix серверов |

#### Теги


| Имя тега |   Описание                     |
| ---------| -------------------------------|
| -- |---  |



### TODO

* Подумать над поддержкой фаерволлов
* Подумать над возможностью обновлять Zabbix-agent по тегу


### Инструкция по установке

1. Настроить ssh ко всем нужным серверам. Если для вашего ключа требуется ввод пароля, можно использовать:
  `eval "$(ssh-agent -s)"`
  `ssh-add ~/.ssh/id_rsa`

2. Разрешить => tcp:10050 и <= tcp:10051 между вашими серверами и сервером zabbix(zabbix_sps_msk.sys-msk.kontur-extern.ru,он же 192.168.133.103(то же самое для sd.kontur.ru), если у вас есть сервера в wp.kontur- 192.168.66.7, если есть в dev.kontur.ru - zbxspsmskdproxy.sys-msk.kontur-extern.ru). Отключите или настройте selinux, если используется.

```
cd /etc/ansible/roles/
git clone https://git.skbkontur.ru/ansible/zabbix_agent_linux.git
```

3. Добавить сервера в `/etc/ansible/hosts`, например:

```
[centos7]
127.0.0.1
ab.test.company.com
[centos8]
zabbix-test.sys-msk.kontur-extern.ru
127.0.0.2
```

4. Запросить у dcinfra PSK-ключ, присвоить его значение переменной zabbix_psk_key в файле defaults/main.yml.


5. `ansible-playbook install.yml`. (пример содержимого файла для запуска см. выше)


### Автор и поддержка

Авторы роли - @dcmon

В случае недоступности автора, писать в канал в слаке #sps_support



