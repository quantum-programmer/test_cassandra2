# Сопоставление виртуалок проектам

Роль сопоставляет виртуальные машины и проекты и пушит эти данные в специальный репозиторий.

Пример использования:

```yaml
- name: Сопоставить виртуалки проектам
  hosts: Cassandra
  vars:
    set_project_on_vmm_project_name: "{{ project_name }}"
    set_project_on_vmm_type: "git"
  roles:
    - set_project_on_vmm
```

Где `project_name` — название проекта для биллинга в соответствии с информацией ~~[из файла](https://git.skbkontur.ru/sps/vm-billing-configs/-/blob/master/projects.yml)~~ [из bokrug](https://bokrug.skbkontur.ru/server-projects).

Что происходит после работы роли и пуша изменений можно [прочитать в Wiki](https://wiki.skbkontur.ru/pages/viewpage.action?pageId=409114180).

`set_project_on_vmm_type` с типом `bokrug` не работает без `bokrug_client_id` и `bokrug_client_secret`. Их можно посмотреть в [vault](https://vault.skbkontur.ru/ui/vault/secrets/secret/show/dbaas/srv_pwd).
