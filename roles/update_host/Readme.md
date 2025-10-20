# Обновление ОС

Пример плейбука для обновления

```yaml
- hosts: all
  tasks:
  - name:
    set_fact:
      current_hostname: "{{ ansible_ssh_host }}"

- hosts: all
  become: yes
  vars_files:
    - secret.yml
  roles:
    - update_host
```

Чтобы пропустить обновление, нужно переопределить переменную `update_host_skip_update: True`.
