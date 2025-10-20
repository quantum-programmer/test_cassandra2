# vm_disk
Роль для расширения размера диска VM до указанного размера.

## Возможности
- Расширить диск на гипервизоре до указаного размера
- Расширить диск в ОС на весь доступный размер

## Платформы
Работа с гипервизором платформонезависимая, так как отрабатывает на контроллере.  
Работа с ОС пока только в Windows.

## Зависимости
 - [vmsapi](https://git.skbkontur.ru/ansible/vmsapi) (уже подключен через meta)

## Особенности
Для работы не требует выключения или перезагрузки VM.  
Размер диска должен быть указан кратно 100 (просьба @virtualizationadmins).  
Для работы необходимо наличие на контроллере (распространяются из зависимости [vmsapi](https://git.skbkontur.ru/ansible/vmsapi)):
- Python 3.6+
- Ansible 2.8+
- requests (python module)


## Использование
1. Расширить диск до 200 Гб и растянуть его в Windows (ничего не делать, если диск больше указанного или различие меньше 5 Гб)
```
- name: setup windows_hosts
  hosts: windows_hosts
  roles:
  - role: vm_disk
    vars:
      vm_api_url: "{{ vmsapi_url }}"
      vm_api_client_id: "{{ vmsapi_client_id }}"
      vm_api_client_secret: "{{ vmsapi_client_secret }}"
      vm_disk_size: 200
```

2. Расширить диск до 200 Гб и не растягивать его в Windows (если вы сами хотите растянуть его на определенный размер)
```
- name: setup windows_hosts
  hosts: windows_hosts
  roles:
  - role: vm_disk
    vars:
      vm_api_url: "{{ vmsapi_url }}"
      vm_api_client_id: "{{ vmsapi_client_id }}"
      vm_api_client_secret: "{{ vmsapi_client_secret }}"
      vm_disk_size: 200
      vm_disk_autoresize: no
```

3. Расширить диск до 200 Гб и не растягивать его в Linux (потому что не умеем, welcome to contribute)
```
- name: setup linux_hosts
  hosts: linux_hosts
  roles:
  - role: vm_disk
    vars:
      vm_api_url: "{{ vmsapi_url }}"
      vm_api_client_id: "{{ vmsapi_client_id }}"
      vm_api_client_secret: "{{ vmsapi_client_secret }}"
      vm_disk_size: 200
```

4. Сделать диск 200 Гб или умереть (если диск больше, то упадет с ошибкой, так как не умеем уменьшать диск)
```
- name: setup windows_hosts
  hosts: windows_hosts
  roles:
  - role: vm_disk
    vars:
      vm_api_url: "{{ vmsapi_url }}"
      vm_api_client_id: "{{ vmsapi_client_id }}"
      vm_api_client_secret: "{{ vmsapi_client_secret }}"
      vm_disk_size: 200
      vm_disk_ok_if_size_is_larger: no
      vm_disk_ok_if_diff_less_than_5Gb: no
```



## Обязательные переменные
| Имя                  | Тип    | Пример                           | Описание                                                                                     |
|----------------------|--------|----------------------------------|----------------------------------------------------------------------------------------------|
| vm_api_url           | String | https://vms-test.kontur.host | Урл до [VMs.API](https://wiki.skbkontur.ru/display/KIT/VMs+API+v1)                           |
| vm_api_client_id     | String | svc_team                         | Client Id для авторизации в [VMs.API](https://wiki.skbkontur.ru/display/KIT/VMs+API+v1)      |
| vm_api_client_secret | String | P@$$w0rd                         | Client Secret для авторизации в [VMs.API](https://wiki.skbkontur.ru/display/KIT/VMs+API+v1)  |
| vm_disk_size         | Number | 200                              | Целевой размер диска в Гб (кратно 100)                                                       |

## Необязательные переменные
| Имя                              | Тип     | Дефолтное значение   | Описание                                                                                                |
|----------------------------------|---------|----------------------|---------------------------------------------------------------------------------------------------------|
| vm_disk_autoresize               | Boolean | yes                  | Расширить диск в самой ОС на весь доступный размер (пока только Windows)                                |
| vm_disk_ok_if_size_is_larger     | Boolean | yes                  | Ничего не делать, если диск больше требуемого                                                           |
| vm_disk_ok_if_diff_less_than_5Gb | Boolean | yes                  | Ничего не делать, если разница в текущем и требуемом размер меньше 5Гб                                  |


## Поддержка
Автор - @east1k  
В случае недоступности автора, писать в канал в слаке #ansible_support
