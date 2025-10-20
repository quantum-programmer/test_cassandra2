import os
import testinfra.utils.ansible_runner
import logging

logging.basicConfig(level=logging.INFO)
log = logging.getLogger()

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


def test_config(host):
    conf = host.file('/etc/zabbix/zabbix_agentd.conf')
    assert not conf.exists


# Пример теста с проверкой пакета
def test_package(host):
    distr = host.system_info.distribution
    assert not host.package("zabbix-agent").is_installed
    assert not host.package("smartmontools").is_installed
    if distr == 'centos':
        assert not host.package("sg3_utils").is_installed
    if distr == 'debian' or distr == 'ubuntu':
        assert not host.package("sg3-utils").is_installed


# Остальные модули можно найти в подробной и короткой документации на сайте
# https://testinfra.readthedocs.io/en/latest/modules.html
