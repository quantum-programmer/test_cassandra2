# vm
Роль для управления конфигурацией VM через VMs.API.

## Возможности
- Создавать/пересоздавать/удалять VM
- Проверить, что VM соответсвует заданным параметрам
- Запустить/остановить/перезапустить VM
- Расширить размер диска VM

## Платформы
Платформонезависимая, так как отрабатывает на контроллере.

## Зависимости
 - [vmsapi](https://git.skbkontur.ru/ansible/vmsapi) (уже подключен через meta)
 - [vm_disk](https://git.skbkontur.ru/ansible/vm_disk) (уже подключен через meta)

## Особенности
Распространяются из зависимости [vmsapi](https://git.skbkontur.ru/ansible/vmsapi):
- Python 3.6+
- Ansible 2.8+
- requests (python module)
- плохо сочетается с `gather_facts` (подробнее об ограничении и как ее обойти написано в документации зависимости)


## Использование
1. Создание VM (ничего не делать, если VM существует с такой конфигурацией)
```
- name: setup test hosts
  hosts: test
  gather_facts: no
  roles:
  - role: vm
    vars:
      vm_api_url: "{{ vmsapi_url }}"
      vm_api_client_id: "{{ vmsapi_client_id }}"
      vm_api_client_secret: "{{ vmsapi_client_secret }}"
      vm_subscription: Team-Standard-Testing
      vm_image: Win-2019-DEV-100Gb
      vm_configuration: Std-04C-04G
      vm_network: XLT-Team
      vm_description: Some host
```

2. Создание и запуск VM (указываем, что VM обязательно должен быть запущен)
```
- name: setup test hosts
  hosts: test
  gather_facts: no
  roles:
  - role: vm
    vars:
      vm_api_url: "{{ vmsapi_url }}"
      vm_api_client_id: "{{ vmsapi_client_id }}"
      vm_api_client_secret: "{{ vmsapi_client_secret }}"
      vm_subscription: Team-Standard-Testing
      vm_image: Win-2019-DEV-100Gb
      vm_configuration: Std-04C-04G
      vm_network: XLT-Team
      vm_description: Some host
      vm_status: started
```

3. Создание и изменение размера диска VM
```
- name: setup test hosts
  hosts: test
  gather_facts: no
  roles:
  - role: vm
    vars:
      vm_api_url: "{{ vmsapi_url }}"
      vm_api_client_id: "{{ vmsapi_client_id }}"
      vm_api_client_secret: "{{ vmsapi_client_secret }}"
      vm_subscription: Team-Standard-Testing
      vm_image: Win-2019-DEV-100Gb
      vm_configuration: Std-04C-04G
      vm_network: XLT-Team
      vm_description: Some host
      vm_disk_size: 500
```

4. Пересоздать VM у которого не совпадает образ (пересоздание - разрушительное действие, потому будет работать только при наличии флага)
```
- name: setup test hosts
  hosts: test
  gather_facts: no
  roles:
  - role: vm
    vars:
      vm_api_url: "{{ vmsapi_url }}"
      vm_api_client_id: "{{ vmsapi_client_id }}"
      vm_api_client_secret: "{{ vmsapi_client_secret }}"
      vm_subscription: Team-Standard-Testing
      vm_image: Win-2019-DEV-100Gb
      vm_configuration: Std-04C-04G
      vm_network: XLT-Team
      vm_description: Some host
      vm_allow_recreate: yes
```

5. Изменить сеть VM у которого не совпадает сеть (перезгрузка - разрушительное действие, потому будет работать только при наличии флага)
```
- name: setup test hosts
  hosts: test
  gather_facts: no
  roles:
  - role: vm
    vars:
      vm_api_url: "{{ vmsapi_url }}"
      vm_api_client_id: "{{ vmsapi_client_id }}"
      vm_api_client_secret: "{{ vmsapi_client_secret }}"
      vm_subscription: Team-Standard-Testing
      vm_image: Win-2019-DEV-100Gb
      vm_configuration: Std-04C-04G
      vm_network: XLT-Other-Network
      vm_description: Some host
      vm_allow_reboot: yes
```

6. Не обращать внимание на образ существующих машин (позволяет настраивать новые машины с указанным образом, но не обращать внимание на образ существующих машин)
```
- name: setup test hosts
  hosts: test
  gather_facts: no
  roles:
  - role: vm
    vars:
      vm_api_url: "{{ vmsapi_url }}"
      vm_api_client_id: "{{ vmsapi_client_id }}"
      vm_api_client_secret: "{{ vmsapi_client_secret }}"
      vm_subscription: Team-Standard-Testing
      vm_image: Win-2019-DEV-100Gb
      vm_configuration: Std-04C-04G
      vm_network: XLT-Team
      vm_description: Some host
      vm_skip_image_compare: yes
```

7. Создание VM c указанием ssh key
```
- name: setup test hosts
  hosts: test
  gather_facts: no
  roles:
  - role: vm
    vars:
      vm_api_url: "{{ vmsapi_url }}"
      vm_api_client_id: "{{ vmsapi_client_id }}"
      vm_api_client_secret: "{{ vmsapi_client_secret }}"
      vm_subscription: Team-Standard-Testing
      vm_image: Lin-Centos7.7-100Gb
      vm_configuration: Std-04C-04G
      vm_network: XLT-Team
      vm_description: Some host
      vm_ssh_key: "{{ lookup('file', 'keys/key.pub') }}"
```

8. Изменение вложенной виртуализации для ВМ / Создание ВМ с вложенной виртуализацией
```
- name: setup test hosts
  hosts: test
  gather_facts: no
  roles:
  - role: vm
    vars:
      vm_api_url: "{{ vmsapi_url }}"
      vm_api_client_id: "{{ vmsapi_client_id }}"
      vm_api_client_secret: "{{ vmsapi_client_secret }}"
      vm_subscription: Team-Standard-Testing
      vm_image: Lin-Centos7.7-100Gb
      vm_configuration: Std-04C-04G
      vm_network: XLT-Team
      vm_description: Some host
      nested_virtualization: True
```

9. Изменение проекта для ВМ (Проект - это команда, которая оплачивает ресурсы данной ВМ)
```
- name: setup test hosts
  hosts: test
  gather_facts: no
  roles:
  - role: vm
    vars:
      vm_api_url: "{{ vmsapi_url }}"
      vm_api_client_id: "{{ vmsapi_client_id }}"
      vm_api_client_secret: "{{ vmsapi_client_secret }}"
      vm_subscription: Team-Standard-Testing
      vm_image: Lin-Centos7.7-100Gb
      vm_configuration: Std-04C-04G
      vm_network: XLT-Team
      vm_description: Some host
      vm_project: Some command
```

10. После создания ВМ пропустит проверки доступности сетевого порта и DNS регистрации
```
- name: setup test hosts
  hosts: test
  gather_facts: no
  roles:
  - role: vm
    vars:
      vm_api_url: "{{ vmsapi_url }}"
      vm_api_client_id: "{{ vmsapi_client_id }}"
      vm_api_client_secret: "{{ vmsapi_client_secret }}"
      vm_subscription: Team-Standard-Testing
      vm_image: Lin-Centos7.7-100Gb
      vm_configuration: Std-04C-04G
      vm_network: XLT-Team
      vm_skip_check_connectivity: yes
```

11. Удаление VM
```
- name: remove hosts
  hosts: remove_host_group
  gather_facts: no
  roles:
  - role: vm
    vars:
      vm_api_url: "{{ vmsapi_url }}"
      vm_api_client_id: "{{ vmsapi_client_id }}"
      vm_api_client_secret: "{{ vmsapi_client_secret }}"
      vm_state: absent
```


## Обязательные переменные
| Имя                  | Тип    | Пример                           | Описание                                                                                     |
|----------------------|--------|----------------------------------|----------------------------------------------------------------------------------------------|
| vm_api_url           | String | https://vms-test.kontur.host | Урл до [VMs.API](https://wiki.skbkontur.ru/display/KIT/VMs+API+v1)                           |
| vm_api_client_id     | String | svc_team                         | Client Id для авторизации в [VMs.API](https://wiki.skbkontur.ru/display/KIT/VMs+API+v1)      |
| vm_api_client_secret | String | P@$$w0rd                         | Client Secret для авторизации в [VMs.API](https://wiki.skbkontur.ru/display/KIT/VMs+API+v1)  |
| vm_subscription      | String | Team-Standard-Testing            | Имя подписки VM (необязательно при `vm_state: absent`)                                       |
| vm_image             | String | Win-2019-DEV-100Gb               | Имя образа VM (необязательно при `vm_state: absent`)                                         |
| vm_configuration     | String | Std-04C-04G                      | Имя конфигурации VM (необязательно при `vm_state: absent`)                                   |
| vm_network           | String | XLT-Team                         | Имя сети VM (необязательно при `vm_state: absent`)                                           |

## Необязательные переменные
| Имя                              | Тип     | Дефолтное значение   | Описание                                                                                                      |
|----------------------------------|---------|----------------------|---------------------------------------------------------------------------------------------------------------|
| vm_name                          | String  | <inventory_hostname> | Имя VM                                                                                                        |
| vm_state                         | String  | present              | Наличие VM (present/absent)                                                                                   |
| vm_status                        | String  | <не задано>          | При задании переменной проверит состояние VM (started/stopped/restarted)                                      |
| vm_description                   | String  | <не задано>          | При задании добавит к ВМ описание                                                                             |
| vm_project                       | String  | <не задано>          | При задании добавит к ВМ проект, который будет оплачивать вычислительные ресурсы                              |
| nested_virtualization            | Boolean | <не задано>          | Включит для ВМ вложенную виртуализации                                                                        |
| vm_disk_size                     | Number  | <не задано>          | При задании переменной установит указанный размер диска VM в Гб (кратно 100)                                  |
| vm_disk_autoresize               | Boolean | yes                  | Расширит логический диск в ОС на весь доступный объем (только при наличии переменной vm_disk_size)            |
| vm_disk_ok_if_size_is_larger     | Boolean | yes                  | Не менять размер диска VM, если текущий размер больше указанного (только при наличии переменной vm_disk_size) |
| vm_disk_ok_if_diff_less_than_5Gb | Boolean | yes                  | Не менять размер диска VM, если разница меньше 5 Гб (только при наличии переменной vm_disk_size)              |
| vm_admin_password                | String  | <не задано>          | Указать этот пароль админа при создании VM                                                                    |
| vm_ssh_key                       | String  | <не задано>          | Указать этот публичный ssh ключ админа при создании VM (для Linux)                                            |
| vm_product_key                   | String  | <не задано>          | Указать лицензионный ключ при создании VM (для Windows, на практике не используется)                          |
| vm_allow_create                  | Boolean | yes                  | Разрешить создать VM, если ее нет                                                                             |
| vm_allow_delete                  | Boolean | yes                  | Разрешить удалить VM, если ее не должно быть                                                                  |
| vm_allow_reboot                  | Boolean | no                   | Разрешить перезагрузить VM для некоторых изменений конфигурации (configuration/network)                       |
| vm_allow_recreate                | Boolean | no                   | Разрешить пересоздать VM для некоторых изменений конфигурации (subscription/image)                            |
| vm_skip_subscription_compare     | Boolean | no                   | Пропустить сравнение текущей и ожидаемой подписки VM                                                          |
| vm_skip_image_compare            | Boolean | no                   | Пропустить сравнение текущего и ожидаемого образа VM                                                          |
| vm_skip_configuration_compare    | Boolean | no                   | Пропустить сравнение текущей и ожидаемой конфигурации VM                                                      |
| vm_skip_network_compare          | Boolean | no                   | Пропустить сравнение текущей и ожидаемой сети VM                                                              |
| vm_skip_check_connectivity       | Boolean | no                   | Пропустить проверку доступности сетевого порта VM и DNS регистрацию (полезно в закрытых сетях, где нет DHCP)  |
| vm_wait_connection_always        | Boolean | no                   | Всегда проверять возможность коннекции к машинке (по умолчанию, только при изменениях состояния машины)       |
| vm_wait_dns_registration         | Number  | 60                   | Время ожидания регистрации VM в DNS в секундах                                                                |
| vm_wait_sleep                    | Number  | 10                   | Ожидание между попытками пингования машины (ожидание регистрации в DNS и AD после создания машины)            |
| vm_wait_timeout                  | Number  | 1200                 | Таймаут пингования машины (ожидание регистрации в DNS и AD после создания машины)                             |
| vm_output_trace                  | String  | disable              | Вывод трассировочных логов (disable/onerror/enable)
| vm_output_decision               | Boolean | no                   | Вывод значения важных вычисленных переменных

## Поддержка
Автор - @east1k  
В случае недоступности автора, писать в канал в слаке #ansible_support
