#!/bin/bash
echo -e " \nLINTER CHECK\n "
set -e
yamllint .
ansible-lint --force-color
flake8
