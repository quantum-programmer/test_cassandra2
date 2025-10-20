# vmsapi
Набор модулей для работы с AzurePack через [VMS.Api](https://wiki.skbkontur.ru/pages/viewpage.action?pageId=348457398).

## Требования
 - Python 3.6+
 - Ansible 2.8+
 - requests (python module)

## Зависимости
 - [module_utils](https://git.skbkontur.ru/ansible/module_utils) (уже подключен через meta)

## Использование
0. Получить креды для хождения в VMs.Api ([подробности](https://wiki.skbkontur.ru/display/KIT/VMs+API+v1))
1. Добавить модуль в requirements.yml ([подробности](https://git.skbkontur.ru/ansible/readme))
```
- name: vmsapi
  src: git@git.skbkontur.ru:ansible/vmsapi.git
  scm: git
```

2. Установить модуль и его зависимости ([подробности](https://git.skbkontur.ru/ansible/readme))
```
ansible-galaxy install -r requirements.yml -p ./roles
```

3. В плейбуке перед первым использованием любого модуля из набора добавить импорт
```
- import_role:
    name: vmsapi
```

4. Заиспользовать модули в плейбуке
```
- name: create VM task
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-2019-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
```

## Список модулей в наборе
### vmsapi_vm
Модуль для создания/удаления/изменения VM.  
Создание новой машины при `present` требует разрешения `vm_allow_create` (разрешено по умолчанию).  
Удаление существующеий машины при `absent` требует разрешения `vm_allow_delete` (разрешено по умолчанию).  
Изменение подписки/образа машины происходит через пересоздание и требует разрешения `vm_allow_recreate` (не разрешено по умолчанию).  
Изменение конфигурации/сети машины происходит с перезагрузкой и требует разрешения `vm_allow_reboot` (не разрешено по умолчанию).  
После создания VM может не сразу быть доступна для подключения, для увеличения стабильности полезно добавить после создания VM ожидание доступности:  
```
  - name: create VM
    vmsapi_vm:
      ... создаем ВМ
    register: create_vm_task

  - name: wait for connection
    wait_for_connection:
      sleep: 10
      timeout: 300
    when: create_vm_task is changed
```
Использование этого модуля не сочетается с использованием `gather_facts`, так как сбор фактов по еще несуществующей VM будет ломаться с `unreachable`.  
Варианты решения:  
1) не использовать `gather_facts`
2) разделить плейбук на 2 play
```
- name: create VM
  hosts: ...
  gather_facts: no
  tasks:
  
  ... создаем ВМ


- name: configure VM
  host: ...
  gather_facts: yes
  tasks:
  
  ... настраиваем ВМ
```
3) разделить создание и конфигурирование VM на разные плейбуки
4) отключить `gather_facts`, но после таски создания VM, собрать факты явно через модуль `setup`
```
- name: create and configure VM
  hosts: ...
  gather_facts: no
  tasks:
  - name: create VM
    vmsapi_vm:
      ... создаем ВМ

  - name: collect facts
    setup:

  ... настраиваем ВМ
```

Сигнатура:
```
vmsapi_vm:
  api_url: "{{ vmsapi_client_url }}" # урл до VMs.Api, например https://vms-test.kontur.host
  api_client_id: "{{ vmsapi_client_id }}" # id пользователя с доступом в API, как получить доступ - https://wiki.skbkontur.ru/display/KIT/VMs+API+v1
  api_client_secret: "{{ vmsapi_client_secret }}" # секрет пользователя с доступом в API
  vm_name: "{{ inventory_hostname }}" # имя целевого хоста (поддерживается FQDN и короткая нотация)
  vm_subscription: Exploitation-Standard-Testing # имя подписки целевого хоста
  vm_image: Win-2016-DEV-100Gb # имя шаблона целевого хоста
  vm_configuration: Std-02C-02G # имя конфигурации целевого хоста
  vm_network: XLT-Exploitation # имя сети целевого хоста
  vm_description: Хост для кластера приложения # описание ВМ
  vm_project: DbaaS # Команда, которая будет оплачивать ресурсы данной виртуальной машины
  nested_virtualization: true # опция для включения поддержки вложенной виртуализации на создаваемой виртуальной машине
  state: present # ожидаемое состояние (present|absent)
  options: # дополнительные опции создания VM
    admin_password: 123456 # задание пароля локального админа
    ssh_key: ssh-rsa 123...456 delme # задания ssh ключа локального админа для linux
    product_key: ABCDE-GPHP7-G8C3J-P6JXR-OPRST # задание ключа продукта для некоторых шаблонов Windows
    nested_virtualization: true # опция для включения поддержки вложенной виртуализации на создаваемой виртуальной машине (перенесена, и будет удалена к 2025.01.01)
  flags: # флаги, которыми можно управлять разрешенные манипуляции с хостом
    vm_allow_create: yes # разрешает модулю создать VM при state present, если ее нет (по умолчанию - yes)
    vm_allow_reboot: yes # разрешает модулю ребутнуть VM для изменения конфигурации (по умолчанию - no)
    vm_allow_recreate: yes # разрешает модулю пересоздать VM для изменения конфигурации (по умолчанию - no)
    vm_allow_delete: yes # разрешает модулю удалить VM при state absent, если она есть (по умолчанию - yes)
    vm_skip_subscription_compare: no # пропускает сравнение текущей подписки VM и желаемой (по умолчанию - no)
    vm_skip_image_compare: no # пропускает сравнение текущего образа VM и желаемого (по умолчанию - no)
    vm_skip_configuration_compare: no # пропускает сравнение текущей конфигурации VM и желаемой (по умолчанию - no)
    vm_skip_network_compare: no # пропускает сравнение текущей сети VM и желаемой (по умолчанию - no)
  output: # позволяет включать в вывод дополнительные данные, например для расследования проблем
    trace: onerror # добавить в вывод лог трассировки выполняемых функций и запросов (enable|onerror|disable)
    decision: yes # добавить в вывод список действий, которые модуль решил сделать с машиной
```

Результат:
```
trace: # при наличии такого флага
  - ...
  - 'start function: {"name": "search_vm_subscription_name", "args": [], "kwargs": {"vm_name": "vmsapi_test"}}'
  - ...
  - 'complete function: {"name": "search_vm_subscription_name", "result": "Exploitation-Standard-Testing"}'
  - ...
decision: # при наличии такого флага
  state_need_change: true
  vm_allow_create: true
  vm_allow_delete: true
  vm_allow_reboot: false
  vm_allow_recreate: false
  vm_need_change_configuration: false
  vm_need_change_image: false
  vm_need_change_network: false
  vm_need_change_subscription: false
  vm_need_create: true
  vm_need_delete: false
```
### vmsapi_vm_state
Модуль для запуска/остановки/перезапуска VM.  
Сигнатура:
```
vmsapi_vm_state:
  api_url: "{{ vmsapi_client_url }}" # урл до VMs.Api, например https://vms-test.kontur.host
  api_client_id: "{{ vmsapi_client_id }}" # id пользователя с доступом в API, как получить доступ - https://wiki.skbkontur.ru/display/KIT/VMs+API+v1
  api_client_secret: "{{ vmsapi_client_secret }}" # секрет пользователя с доступом в API
  vm_name: "{{ inventory_hostname }}" # имя целевого хоста (поддерживается FQDN и короткая нотация)
  state: started # ожидаемое состояние (started (по умолчанию)|stopped|restarted)
  use_poweroff: no # "вытаскивать из розетки" для остановки VM (по умолчанию - no)
  output: # позволяет включать в вывод дополнительные данные, например для расследования проблем
    trace: onerror # добавить в вывод лог трассировки выполняемых функций и запросов (enable|onerror|disable(по умолчанию))
```

Результат:
```
trace: # при наличии такого флага
  - ...
  - 'start function: {"name": "search_vm_subscription_name", "args": [], "kwargs": {"vm_name": "vmsapi_test"}}'
  - ...
  - 'complete function: {"name": "search_vm_subscription_name", "result": "Exploitation-Standard-Testing"}'
  - ...
```
### vmsapi_vm_disk
Модуль для увеличения размера диска VM.
Сигнатура:
```
vmsapi_vm_disk:
  api_url: "{{ vmsapi_client_url }}" # урл до VMs.Api, например https://vms-test.kontur.host
  api_client_id: "{{ vmsapi_client_id }}" # id пользователя с доступом в API, как получить доступ - https://wiki.skbkontur.ru/display/KIT/VMs+API+v1
  api_client_secret: "{{ vmsapi_client_secret }}" # секрет пользователя с доступом в API
  vm_name: "{{ inventory_hostname }}" # имя целевого хоста (поддерживается FQDN и короткая нотация)
  vm_disk_size: 200 # ожидаемый размер диска в Гб
  flags: # флаги, которыми можно управлять поведением модуля
    ok_if_size_is_larger: yes # вернуть ОК, если размер диска больше требуемого (по умолчанию - yes)
    ok_if_diff_less_than_5Gb: yes # вернуть ОК, если разница между текущим и желаемым размером меньше 5 Гб (по умолчанию - yes)
  output: # позволяет включать в вывод дополнительные данные, например для расследования проблем
    trace: onerror # добавить в вывод лог трассировки выполняемых функций и запросов (enable|onerror|disable(по умолчанию))
```

Результат:
```
trace: # при наличии такого флага
  - ...
  - 'start function: {"name": "search_vm_subscription_name", "args": [], "kwargs": {"vm_name": "vmsapi_test"}}'
  - ...
  - 'complete function: {"name": "search_vm_subscription_name", "result": "Exploitation-Standard-Testing"}'
  - ...
```
### vmsapi_vm_info
Модуль для выгрузки информации по VM.  
Сигнатура:
```
vmsapi_vm_info:
  api_url: "{{ vmsapi_url }}" # урл до VMs.Api, например https://vms-test.kontur.host
  api_client_id: "{{ vmsapi_client_id }}" # id пользователя с доступом в API, как получить доступ - https://wiki.skbkontur.ru/display/KIT/VMs+API+v1
  api_client_secret: "{{ vmsapi_client_secret }}" # секрет пользователя с доступом в API
  vm_name: delme.dev.kontur.ru # найти информацию по конкретной VM (опционально)
  vm_subscription: Exploitation-Standard-Testing # найти информацию по VM указанной подписки (опционально)
  filter: # позволяет отфильтровать найденные VM по указанным wildcard-ам, доступны * и ? (опционально)
    name: "d?lme*" # по короткой нотации (опционально)
    fullname: "*.dev.kontur.ru" # по FQDN (опционально)
    subscription: "*-Standard-Testing" # по подписке (опционально)
    os: "Windows Server 201? Standard" # по названию OS (опционально)
    status: running # по статусу VM (опционально)
    image: "*-100Gb" # по образу VM (опционально)
    hypervisor: "*hv*" # по гипервизору (опционально)
    configuration: "Std-0?C-0?G" # по конфигурации VM (опционально)
  output: # позволяет управлять выводом модуля (опционально)
    trace: disable # добавить в вывод лог трассировки выполняемых функций и запросов (enable|onerror|disable) (опционально)
    name: yes # добавить в вывод имя VM в короткой нотации
    fullname: yes # добавить в вывод имя VM в FQDN
    subscription: yes # добавить в вывод имя подписки VM
    network: yes # добавить в вывод имя сети VM
    os: yes # добавить в вывод имя OS VM
    status: yes # добавить в вывод статус VM
    image: yes # добавить в вывод имя образа VM
    hypervisor: yes # добавить в вывод имя гипервизора VM
    configuration: yes # добавить в вывод имя конфигурации VM
    disks: yes # добавить в вывод информацию по дискам VM
    description: yes # Добавить в вывод информацию об описании VM
    project: no # добавить в вывод информацию о проекте который оплачивает ресурсы данной ВМ
    nested_virtualization: no # добавить в вывод информацию о вложенной виртуализации
    raw: no # добавить в вывод информацию AzurePack по VM для отладки
```

Результат:
```
vms: # есть всегда
  - configuration: Std-04C-04G
    disks:
      - diskCurrentSizeGb: 56
        diskMaximumSizeGb: 100
        diskName: Win-2016-100Gb.vhdx
    fullname: delme1.dev.kontur.ru
    hypervisor: xlt-hv3-20.sys-msk.kontur-extern.ru
    image: Win-2016-DEV-100Gb
    name: delme1
    network: XLT-Exploitation
    os: Windows Server 2016 Standard
    status: running
    subscription: Exploitation-Standard-Testing
  - ....
  - configuration: Std-04C-04G
    disks:
      - diskCurrentSizeGb: 56
        diskMaximumSizeGb: 100
        diskName: Win-2016-100Gb.vhdx
    fullname: delme100.dev.kontur.ru
    hypervisor: xlt-hv5-15.sys-msk.kontur-extern.ru
    image: Win-2016-DEV-100Gb
    name: delme100
    network: XLT-Exploitation
    os: Windows Server 2016 Standard
    status: running
    subscription: Exploitation-Standard-Testing
trace: # при наличии такого флага
  - ...
  - 'start function: {"name": "search_vm_subscription_name", "args": [], "kwargs": {"vm_name": "vmsapi_test"}}'
  - ...
  - 'complete function: {"name": "search_vm_subscription_name", "result": "Exploitation-Standard-Testing"}'
  - ...
```
### vmsapi_subscription_info
Модуль для выгрузки информации по подпискам.  
Сигнатура:
```
vmsapi_subscription_info:
  api_url: "{{ vmsapi_url }}" # урл до VMs.Api, например https://vms-test.kontur.host
  api_client_id: "{{ vmsapi_client_id }}" # id пользователя с доступом в API, как получить доступ - https://wiki.skbkontur.ru/display/KIT/VMs+API+v1
  api_client_secret: "{{ vmsapi_client_secret }}" # секрет пользователя с доступом в API
  vm_subscription: Exploitation-Standard-Testing # найти информацию по указанной подписке (опционально)
  output: # позволяет управлять выводом модуля (опционально)
    trace: disable # добавить в вывод лог трассировки выполняемых функций и запросов (enable|onerror|disable) (опционально)
```

Результат:
```
subscriptions: # есть всегда
  - id: ca8f116e-e930-45b0-944c-26ccd75eec51
    name: Team-Standard-Testing
    networks:
    - XLT-Exploitation
    usages:
      cpuQuota: 200
      cpuUsage: 120
      diskQuotaGB: 4000
      diskUsageGB: 2500
      memoryQuotaMB: 200000
      memoryUsageMB: 100000
      vmCount: 100
      vmQuota: -1
  - id: 49029201-3bbf-4dda-a00b-3f0cc8b796b0
    name: Team-Load-Testing
    networks:
    - XLT-Exploitation
    usages:
      cpuQuota: 50
      cpuUsage: 20
      diskQuotaGB: 600
      diskUsageGB: 600
      memoryQuotaMB: 16000
      memoryUsageMB: 16000
      vmCount: 4
      vmQuota: -1
trace: # при наличии такого флага
  - ...
  - 'start function: {"name": "search_vm_subscription_name", "args": [], "kwargs": {"vm_name": "vmsapi_test"}}'
  - ...
  - 'complete function: {"name": "search_vm_subscription_name", "result": "Team-Standard-Testing"}'
  - ...
```

## Примеры
1. Использование vmsapi_vm в localhost плейбуке
```
- name: localhost playbook
  gather_facts: no
  hosts: localhost
  tasks:
  - import_role:
      name: vmsapi

  - name: create VM
    vmsapi_vm:
      api_url: "{{ vmsapi_url }}"
      api_client_id: "{{ vmsapi_client_id }}"
      api_client_secret: "{{ vmsapi_client_secret }}"
      vm_name: delme.dev.kontur.ru
      vm_subscription: Exploitation-Standard-Testing
      vm_image: Win-2019-DEV-100Gb
      vm_configuration: Std-02C-02G
      vm_network: XLT-Exploitation
    register: create_vm_task

  - name: wait for connection
    wait_for_connection:
      sleep: 10
      timeout: 300
    when: create_vm_task is changed
```

2. Использование vmsapi_vm в плейбуке целевых хостов
```
- name: target hosts playbook
  gather_facts: no
  hosts: target_hosts
  tasks:
  - import_role:
      name: vmsapi

  - name: create VM
    delegate_to: localhost # важная строчка
    vmsapi_vm:
      api_url: "{{ vmsapi_url }}"
      api_client_id: "{{ vmsapi_client_id }}"
      api_client_secret: "{{ vmsapi_client_secret }}"
      vm_name: "{{ inventory_hostname }}"
      vm_subscription: Exploitation-Standard-Testing
      vm_image: Win-2019-DEV-100Gb
      vm_configuration: Std-02C-02G
      vm_network: XLT-Exploitation
    register: create_vm_task

  - name: wait for connection
    wait_for_connection:
      sleep: 10
      timeout: 300
    when: create_vm_task is changed
```

3. Поддержка check mode (модуль не трогает состояние, но возвращает результат, чтобы он сделал) и diff (показывает разницу между прежним состоянием и новым)
```
- name: create VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-2019-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
  check_mode: yes # важная строчка
  diff: yes # важная строчка
```

4. Удаление VM
```
- name: remove VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    state: absent
```

5. Создание VM c передачей специальных параметров
```
- name: create VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-7-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
    nested_virtualization: true
    vm_description: Host for Application
    options:
      admin_password: 123456
      product_key: ABCDE-GPHP7-G8C3J-P6JXR-OPRST
```

6. Упасть, если надо удалить VM
```
- name: remove VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    state: absent
    flags:
      vm_allow_delete: no
```

7. Пересоздать машину с новым шаблоном
```
# VM is exists and has Win-2016-DEV-100Gb image
- name: recreate VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-2019-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
    vm_project: DbaaS
    flags:
      vm_allow_recreate: yes
```

8. Пропустить сравнивание текущего образа VM и желаемого (полезно, если хосты по историческим причинам разные)
```
# VM is exists and has Win-2016-DEV-100Gb image
- name: recreate VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-2019-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
    flags:
      vm_skip_subscription_compare: no
      vm_skip_image_compare: yes
      vm_skip_configuration_compare: no
      vm_skip_network_compare: no
```

9. Добавить в вывод трассировочную информацию, если модуль свалится
```
- name: create VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-7-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
    output:
      trace: onerror
```

10. Пример vmsapi_vm со всеми параметрами
```
- name: create VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-2016-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
    vm_description: Host for something
    vm_project: DbaaS
    nested_virtualization: true
    state: present
    options:
      admin_password: 123456
      ssh_key: ssh-rsa 123...456 delme
      product_key: ABCDE-GPHP7-G8C3J-P6JXR-OPRST
    flags:
      vm_allow_create: yes
      vm_allow_reboot: yes
      vm_allow_recreate: yes
      vm_allow_delete: yes
      vm_skip_subscription_compare: no
      vm_skip_image_compare: no
      vm_skip_configuration_compare: no
      vm_skip_network_compare: no
    output:
      trace: onerror
      decision: yes
  check_mode: yes
  diff: yes
```

11. Запустить VM
```
- name: start VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    state: started
```

12. Остановить VM
```
- name: stop VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    state: stopped
```

13. Выдернуть VM из розетки
```
- name: stop VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    state: stopped
    use_poweroff: yes
```

14. Перезапустить VM
```
- name: restart VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    state: restarted
```

15. Перезапустить VM через poweroff
```
- name: restart VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    state: restarted
    use_poweroff: yes
```

16. Получить информацию по виртуалкам по всем доступным подпискам
```
- name: Show VMs from all available subscriptions
  vmsapi_vm_info:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
```

17. Получить информацию по конкретной виртуалке
```
- name: Show VM by name
  vmsapi_vm_info:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
```

18. Получить информацию по всем виртуалкам конкретной подписки
```
- name: Show VMs from subscription
  vmsapi_vm_info:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_subscription: Exploitation-Standard-Testing
```

19. Получить информацию по виртуалкам по всем доступным подпискам и отфильтровать список по некоторым полям
```
- name: Show filtered by short name VMs from all available subscriptions
  vmsapi_vm_info:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
  filter:
    name: "d?lme*"
    os: "Windows Server 201? Standard"
```

20. Не добавлять в вывод короткое имя виртуалки и имя сети
```
- name: Show filtered by short name VMs from all available subscriptions
  vmsapi_vm_info:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
  output:
    name: no
    network: no
```

21. Пример vmsapi_vm_info со всеми параметрами
```
- name: Full equip example
  vmsapi_vm_info:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: delme.dev.kontur.ru
    vm_subscription: Exploitation-Standard-Testing
    filter:
      name: "d?lme*"
      fullname: "*.dev.kontur.ru"
      subscription: "*-Standard-Testing"
      os: "Windows Server 201? Standard"
      status: running
      image: "*-100Gb"
      hypervisor: "*hv*"
      configuration: "Std-0?C-0?G"
    output:
      trace: disable
      name: yes
      fullname: yes
      subscription: yes
      network: yes
      os: yes
      status: yes
      image: yes
      hypervisor: yes
      configuration: yes
      disks: yes
      raw: no
```

22. Получить информацию по всем подпискам
```
- name: Show subscription info by all available subscriptions
  vmsapi_subscription_info:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
```

23. Получить информацию по конкретной подписке
```
- name: Show subscription info by target subscription
  vmsapi_subscription_info:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_subscription: Exploitation-Standard-Testing
```

24. Поднять размер диска VM до 200 Гб, если он меньше этого как минимум на 5 Гб
```
- name: Expand disk to 200 Gb
  delegate_to: localhost
  vmsapi_vm_disk:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_disk_size: 200
    flags:
      ok_if_size_is_larger: yes
      ok_if_diff_less_than_5Gb: yes
```

## Разработка
### Отладка
Для расследования возникших проблем можно включить трассировку вызываемых функций и запросов.  
С помощью этих логов можно восстановить логику работы модуля для отладки.

```
- name: create VM task
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: delme.dev.kontur.ru
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-2019-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
    output:
      trace: enable # варианты - enable|onerror|disable
```

### Запуск тестов локально на Windows
Предполагается, что на машине установлен докер и авторизован контуровский [Nexus](https://wiki.skbkontur.ru/display/ID/Docker+Registry).
Для запуска контейнера и тестов можно воспользоваться скриптом `local.ps1` из папки tests.

Если хочется просто прогнать тесты, то можно запустить без параметров. Скрипт поднимет контейнер, прогонит тесты, удалит контейнер.
```
.\local.ps1
------------------------------------------------------------
.... # вывод работы тестов
```

Если хочется поработать внутри контейнера, то можно запустить вот так:
```
.\local.ps1  -DockerCommandArgs "bash" # запуск контейнера, настройка окружения, запуск bash
------------------------------------------------------------
ansible-playbook ... # запуск плейбуков с нужными параметрами
```

Если используешь DockerDesctop, то добавляй параметр `-DockerDesktop`, т.к. скрипт local.ps1 по умолчанию формирует пути в linux формате.
