# pandora_ssh role ansible

Роль устанавливает/обновляет/удаляет утилиту [pandora-ssh](https://git.skbkontur.ru/websec/pandora-ssh).

## Возможности

* Установка pandora-ssh
* Обновление
* Удаление
* С версии `0.4-19` в pandora-ssh добавлена возможность управлять интервалом обращения в api за информацией об учетных записях пользователей
* С версии `0.4-23` в pandora-ssh добавлена возможность управлять параметром ForceComamnd 
  
## Зависимости

Перед запуском убедитесь что на целевых хостах установлены необходимые репозитории. 
Для установки воспользуйтесь ролью [repo](https://git.skbkontur.ru/ansible/repo) или инструкциями для [Debian based](https://wiki.skbkontur.ru/pages/viewpage.action?pageId=354578224) и [RHEL based](https://wiki.skbkontur.ru/display/ID/Yum-Repository) дистрибутивов.

## Дистрибутивы

Эта роль прошла тестирование на следующих дистрибутивах

**RHEL based:**

* AlmaLinux 9
* AlmaLinux 8
* Centos 8
* Centos 7

**Debian based:**

* Debian 12
* Debian 11
* Debian 10
* Ubuntu 2404
* Ubuntu 2204
* Ubuntu 2004
* Ubuntu 1804

## Использование

Пример запуска роли может выглядеть следующим образом, при установленных Kontur repo

```yaml
- name: example run pandora_ssh
  hosts: all
  roles:
    - role: pandora_ssh
```
---

Пример установки с пропуском Kontur repo

```yaml
- name: example run pandora_ssh
  hosts: all
  vars:
    repo_installed: false
  roles:
    - role: pandora_ssh
```

---

Но такой запуск может быть не идемпотентен, если pandora-ssh отберет права доступа у пользователя от которого ее установили.

Например, установка происходит от пользователя root (которого pandora-ssh заблокирует после установки), а вся остальная настройка от пользователя svc_team (которого pandora-ssh добавит после установки).

Тогда можно воспользоваться режимом установки от резервного пользователя, который позволит указать svc_team как основного пользователя для всего плейбука и указать root как резервного для роли pandora_ssh, если за основного невозможно подключится.

```yaml
- name: example run pandora_ssh with fallback mode
  hosts: all
  roles:
    - role: pandora_ssh
      vars:
        pandora_ssh_fallback_mode: yes
        pandora_ssh_fallback_user_name: root
        pandora_ssh_fallback_user_password: "{{ root_temporary_password }}"
```

Если ssh ключ совпадает у сервисного пользователя и root, то можно вызвать роль без явного указания ключа.

```yaml
- name: example run pandora_ssh with fallback mode
  hosts: all
  roles:
    - role: pandora_ssh
      vars:
        pandora_ssh_fallback_mode: yes
```


#### Все переменные

---

| Имя                                             |   Тип             | Дефолтное значение               | Описание                                                                                     |
| ------------------------------------------------|-------------------| ---------------------------------|----------------------------------------------------------------------------------------------|
| pandora_ssh_delete                              |    Boolean        |  false                             | Для удалия pandora-ssh с хостов                                                              |
| pandora_ssh_update_cache                        |    Boolean        |  true                             | Сделать apt-get update перед установкой пакета                                               |
| pandora_ssh_fallback_mode                       |    Boolean        |  false                              | Включить режим установки от резервного пользователя при невозможности установки от основного |
| pandora_ssh_fallback_user_name                  |    String         |  root                            | Имя резервного пользователя для подключения                                                  |
| pandora_ssh_fallback_user_password              |    String         |  <ansible_password>              | Пароль резервного пользователя для подключения                                               |
| pandora_ssh_fallback_user_ssh_key_file          |    String         |  <ansible_ssh_private_key_file>  | Путь до ssh ключа резервного пользователя для подключения                                    |
| pandora_ssh_fallback_try_connection_timeout     |    Number         |  10                              | Таймаут проверки наличия доступа у основного пользователя перед устнановкой                  |
| pandora_ssh_fallback_check_connection_timeout   |    Number         |  120                             | Таймаут проверки появления доступа у основного пользователя после установки                  |
| pandora_ssh_auto_change_root_password           |    Boolean        |  true                            | pandora-ssh будет автоматически менять пароль root, пришедший с Pandora API при значении `true`       |
| pandora_ssh_default_refresh_interval     |    Number         |  30                              | Период обращения в Pandora API за информацией об учетных записях пользователей |
| pandora_ssh_force_command                       |    String         |  ""                              | Путь к *.sh скрипту |
| pandora_ssh_force_command_users                 |    List       |  []                              | Список пользоваталей к которым будет применяться ForceCommand |

### Автор и поддержка

---

Автор роли - [Эксплуатация инструментов киберзащиты](https://staff.skbkontur.ru/department/9391)

В случае недоступности автора, писать в канал в MM [#pandora_support](https://chat.skbkontur.ru/kontur/channels/pandora_support)
