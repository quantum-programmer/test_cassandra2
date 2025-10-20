import os
import testinfra.utils.ansible_runner
import logging

logging.basicConfig(level=logging.INFO)
log = logging.getLogger()

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


def test_config(host):
    conf = host.file('/etc/zabbix/zabbix_agent2.conf')
    assert conf.exists


# Пример теста с запуском команды в консоли
def test_zabbix_agent(host):
    s = host.service('zabbix-agent2')
    assert s.is_running
    assert s.is_enabled


# Проверим что sudo работает корректно
def test_sudo_work_fine(host):
    s = host.run('sudo --version')
    assert s.succeeded


# Пример теста с проверкой пакета
def test_package(host):
    distr = host.system_info.distribution
    assert host.package("zabbix-agent2").is_installed
    assert host.package("smartmontools").is_installed
    if distr == 'centos' or distr == 'alma':
        assert host.package("sg3_utils").is_installed
    if distr == 'debian' or distr == 'ubuntu':
        assert host.package("sg3-utils").is_installed


# Остальные модули можно найти в подробной и короткой документации на сайте
# https://testinfra.readthedocs.io/en/latest/modules.html
