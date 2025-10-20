#!/bin/bash
echo -e " \nLINTER CHECK\n "
ansible-galaxy install -r meta/requirements.yml --force-with-deps
set -e
yamllint .
ansible-lint --force-color
flake8
