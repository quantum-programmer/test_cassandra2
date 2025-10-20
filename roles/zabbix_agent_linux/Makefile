.PHONY: activate install lint create destroy verify debug run new centos ubuntu debian check all check_env

VENV_NAME?=.venv
PYTHON_DEPS=requirements.txt
PYTHON=${VENV_NAME}/bin/python3
ORIGINAL_PYTHON=python3
PIP=pip3
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
NC='\033[0m' # No Color

# Показывать ли полные логи в output molecule
MOLECULE_NO_LOG="false"

MOLECULE_DISTRO=centos7
# MOLECULE_DISTRO=centos8/debian9/debian10/ubuntu1804/ubuntu2004

MOLECULE_SCENARIO=default
# MOLECULE_SCENARIO=vm

ATTENTION_EMPTY_COMMAND="The called command does nothing, use this to execute:"


# Начинаем работу
init: install
		@true && echo ''
		@true && echo ${GREEN} [ GIT ] Initializing the repository ${NC}
		git init
		git add -A
		@true && echo ${GREEN} [ СOMPLETE ] All done! ${NC}
		@true && echo ${GREEN} [ СOMPLETE ] Happy moleculing :\) ${NC}
		@true && echo ''
		@true && echo ${YELLOW} Run ${NC}
		@true && echo ${YELLOW} ============ ${NC}
		@true && echo ${YELLOW} make test  ${NC}
		@true && echo ${YELLOW} ============ ${NC}
		@true && echo ${YELLOW} For test this template ${NC}
		@true && echo ''


# Создание нового окружения python (https://python-scripts.com/virtualenv)
# создаем окружение, активируем, устаналиваем зависимости
install: check
		@test -d $(VENV_NAME) || ${ORIGINAL_PYTHON} -m venv $(VENV_NAME)
		@true && echo '';\
			echo ${GREEN} [ INSTALL ] Install requirements with gilt ${NC}; \
			echo ${GREEN} [ INSTALL ] Start installed package ${NC}; \
			echo ${GREEN} [ INSTALL ] wheel tools and latest pip ${NC}; \
		${PYTHON} -m pip install -U wheel pip python-gilt
		. $(VENV_NAME)/bin/activate; gilt overlay
		@true && echo ${GREEN} [ INSTALL ] dependency from file ${PYTHON_DEPS} ${NC}
		$(PYTHON) -m pip install -r $(PYTHON_DEPS)
		@true && echo ${GREEN} [ INSTALL ] All dependency success installed ${PYTHON_DEPS} ${NC}

# Проверка что все пакеты и утилиты для работы есть
check:
		@true && echo ''
		@true && echo ${GREEN} [ CHECKER ] Checking the correct installation of the python environment... ${NC}
		@command -v ${ORIGINAL_PYTHON} > /dev/null \
			&& command -v virtualenv --version > /dev/null \
			&& ${PIP} > /dev/null \
			|| (echo ${RED} [ CHECKER ] Error python env, please install python, pip and virtualenv ❌ ${NC}; \
						echo ${YELLOW} Please run ${NC}; \
						echo ${YELLOW} ======================= ${NC}; \
						echo ${YELLOW} sudo apt update \&\& sudo apt install python3 python3-pip python3-venv virtualenv -y ${NC}; \
						echo ${YELLOW} ======================= ${NC}; exit 1)
		@true && echo ${GREEN} [ CHECKER ] Python environment is set correctly ✔️ ${NC}


check_env:
		@test -d ${VENV_NAME} || (echo ${RED} [ ERROR ] Folder with dependencies \(${VENV_NAME}\) not found! ${NC}; \
				echo ${RED} [ ERROR ] Please check your dependencies folder or run ${NC}; \
				echo; \
				echo ${RED} ============ ${NC}; \
				echo ${RED} make init ${NC}; \
				echo ${RED} ============ ${NC};\
				echo; exit 1)

reqs:
	@echo ${GREEN}[ UPDATE ] Update requirements.txt file from remote server ${NC}
	. $(VENV_NAME)/bin/activate; gilt overlay

deps:
	@echo ${GREEN}[ UPDATE ] Update requirements.txt file from remote server ${NC}
	. $(VENV_NAME)/bin/activate; gilt overlay

# Подключение к окружению .venv (https://python-scripts.com/virtualenv)
## Не работает как команда make, но позволяет скопировать команду для работы
activate:
		@echo ${YELLOW}${ATTENTION_EMPTY_COMMAND} ${NC}
		@echo "source $(VENV_NAME)/bin/activate"

# Выход из virtual env
## Не работает как команда make, но позволяет скопировать команду для работы
deactivate:
		@echo ${YELLOW}${ATTENTION_EMPTY_COMMAND} ${NC}
		@echo "deactivate"

# Проверка синтаксиса кода (https://molecule.readthedocs.io/en/latest/usage.html?highlight=lint#lint)
## Обязательно инициализируй git репозиторий! Иначе не пройдет проверка!
lint: check_env
		. $(VENV_NAME)/bin/activate; \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) molecule lint -s $(MOLECULE_SCENARIO)

# molecule matrix test/lint/converge/create/destroy/lint
matrix: check_env
		. $(VENV_NAME)/bin/activate; \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) molecule matrix test -s $(MOLECULE_SCENARIO)

# Поднятие инфраструктуры (https://molecule.readthedocs.io/en/latest/usage.html?highlight=lint#create)
## Поднимает контейнер, раскатывает роль
create: check_env
		. $(VENV_NAME)/bin/activate; \
	  MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=$(MOLECULE_DISTRO) molecule create -s $(MOLECULE_SCENARIO)

# Удаление созданной инфраструктуры и зависимостей (https://molecule.readthedocs.io/en/latest/usage.html?highlight=lint#destroy)
destroy: check_env
		. $(VENV_NAME)/bin/activate; \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) molecule cleanup; \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=$(MOLECULE_DISTRO) molecule destroy --all

converge: check_env
		. $(VENV_NAME)/bin/activate; \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=$(MOLECULE_DISTRO) molecule converge -s $(MOLECULE_SCENARIO)

playbook: check_env
		. $(VENV_NAME)/bin/activate; \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=$(MOLECULE_DISTRO) molecule converge -s $(MOLECULE_SCENARIO)

# Тестирования (https://molecule.readthedocs.io/en/latest/usage.html?highlight=verify#verify)
## Не работает без поднятой инфраструктуры
verify: check_env
		. $(VENV_NAME)/bin/activate; \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=$(MOLECULE_DISTRO) molecule verify -s $(MOLECULE_SCENARIO)

# Тестирование роли без уничтожения докер контейнера (https://molecule.readthedocs.io/en/latest/getting-started.html?highlight=Destroy#run-a-full-test-sequence)
debug: check_env
		. $(VENV_NAME)/bin/activate; \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=$(MOLECULE_DISTRO) molecule test -s $(MOLECULE_SCENARIO) --destroy=never

# Подключиться в созданную инфраструктуру работает только после debug
login: check_env
		. $(VENV_NAME)/bin/activate; \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=$(MOLECULE_DISTRO) molecule login -s $(MOLECULE_SCENARIO)

# Тестирование роли с уничтожением всей созданной инфраструктуры (https://molecule.readthedocs.io/en/latest/usage.html?highlight=lint#test)
run: check_env
		. $(VENV_NAME)/bin/activate; \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=$(MOLECULE_DISTRO) molecule test -s $(MOLECULE_SCENARIO)

test: check_env
		. $(VENV_NAME)/bin/activate; \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=$(MOLECULE_DISTRO) molecule test -s $(MOLECULE_SCENARIO)

# Cоздания допольнительного сценария
new:
		cd molecule && rm -rf ~/.cookiecutters/* && cookiecutter git@git.skbkontur.ru:ansible/molecule/common_scenario.git

# Тестирование роли на centos
centos: check_env
		. $(VENV_NAME)/bin/activate; \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=centos7 molecule test -s $(MOLECULE_SCENARIO)

# Тестирование роли на ubuntu 1804
ubuntu: check_env
		. $(VENV_NAME)/bin/activate; \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=ubuntu1804 molecule test -s $(MOLECULE_SCENARIO)

# Тестирование роли на debian 9
debian: check_env
		. $(VENV_NAME)/bin/activate; \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=debian9 molecule test -s $(MOLECULE_SCENARIO)

# Тестирование роли на centos, ubuntu, debian
all: check_env
		. $(VENV_NAME)/bin/activate; \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=centos8 molecule test -s $(MOLECULE_SCENARIO); \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=centos7 molecule test -s $(MOLECULE_SCENARIO); \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=ubuntu2004 molecule test -s $(MOLECULE_SCENARIO); \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=ubuntu1804 molecule test -s $(MOLECULE_SCENARIO); \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=debian10 molecule test -s $(MOLECULE_SCENARIO); \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=debian9 molecule test -s $(MOLECULE_SCENARIO); \

full: check_env
		. $(VENV_NAME)/bin/activate; \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=centos8 molecule test -s $(MOLECULE_SCENARIO); \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=centos7 molecule test -s $(MOLECULE_SCENARIO); \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=ubuntu2004 molecule test -s $(MOLECULE_SCENARIO); \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=ubuntu1804 molecule test -s $(MOLECULE_SCENARIO); \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=debian10 molecule test -s $(MOLECULE_SCENARIO); \
		MOLECULE_NO_LOG=$(MOLECULE_NO_LOG) MOLECULE_DISTRO=debian9 molecule test -s $(MOLECULE_SCENARIO); \
