.PHONY: all env deps syntax tests bash

export ANSIBLE_CONFIG=ansible.cfg

all: syntax tests

syntax: env deps
	ansible-playbook tests.yml --syntax-check

tests: env deps
	ansible-playbook tests.yml

bash: env deps
	bash

deps: env
	ansible-galaxy install -r requirements.yml -p ./galaxy_roles

env: /tmp/vault_pass ~/.ssh/id_rsa

/tmp/vault_pass:
	echo "$$VAULT_PASS" > /tmp/vault_pass

~/.ssh/id_rsa:
	echo "$$SSH_KEY" > ~/.ssh/id_rsa
	chmod -Rc 700 ~/.ssh
