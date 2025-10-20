#!/bin/bash

echo "Start ansible lint"
echo "###############"
export YAMLLINT_CONFIG_FILE=molecule/default/lint/.yamllint.yml
ansible-lint -c molecule/default/lint/.ansible-lint.yml .
echo "###############"