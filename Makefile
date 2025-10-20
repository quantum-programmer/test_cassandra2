.PHONY: prepare deploy triggers restart restart_force update_host zabbix set_vm_project hosting nodetool

prepare:
	gilt --config gilt_config.yml overlay && gilt overlay
	ansible-galaxy install -r requirements.yml --roles-path=roles --force
	chmod +x decode_secret

deploy: prepare
	 ansible-playbook --tags $(TAGS) -i inventories/$(CLUSTER) $(CHECK) --diff cassandra.yml --vault-password-file=./decode_secret

restart: prepare
	ansible-playbook --tags $(TAGS) -i inventories/$(CLUSTER) $(ARGS) cassandra_restart.yml --vault-password-file=./decode_secret

restart_force: prepare
	ansible-playbook --tags $(TAGS) -i inventories/$(CLUSTER) $(ARGS) cassandra_restart_force.yml --vault-password-file=./decode_secret

update_host: prepare
	ansible-playbook --tags $(TAGS) -i inventories/$(CLUSTER) $(ARGS) update_host.yml --vault-password-file=./decode_secret

prepare_moira:
	gilt --config gilt_config.yml overlay && gilt overlay
	ansible-galaxy install moira-alert.moira-trigger-role --roles-path=roles --force
	chmod +x decode_secret

manage_triggers:
	ansible-playbook manage_triggers_old.yml --vault-password-file=./decode_secret

triggers: prepare_moira manage_triggers

zabbix: prepare
	ansible-playbook $(ARGS) -i $$(ls inventories/Production_* | tr "\n" " " | sed -E 's/(\s)+(\S+)/ -i \2/g') --diff zabbix.yml --vault-password-file=./decode_secret

set_vm_project: prepare
	ansible-playbook set_vm_project.yml -i inventories/$(CLUSTER) --diff --vault-password-file=./decode_secret

hosting: prepare
	ansible-playbook hosting.yml -i inventories/$(CLUSTER) $(CHECK) --diff --vault-password-file=./decode_secret

nodetool:
	ansible-playbook $(PLAYBOOK).yml -i inventories/$(CLUSTER)
