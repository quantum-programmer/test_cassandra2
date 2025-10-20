import logging
import os

import testinfra.utils.ansible_runner

logging.basicConfig(level=logging.INFO)
log = logging.getLogger()

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


# Пример теста с запуском команды в консоли
def test_java_version(host):
    r = host.run('java -version')
    assert r.succeeded
    assert '1.8.0' in r.stderr
    assert 'Runtime Environment' in r.stderr


# Пример теста с проверкой пакета
def test_package(host):
    if host.system_info.distribution == 'ubuntu' or host.system_info.distribution == 'debian':
        q = host.package("openjdk-8-jdk")
        assert q.is_installed
        assert '8' in q.version
    if host.system_info.distribution == 'centos':
        # devel
        p = host.package("java-1.8.0-openjdk-devel")
        assert p.is_installed
        assert '8' in p.version


# Остальные модули можно найти в подробной и короткой документации на сайте
# https://testinfra.readthedocs.io/en/latest/modules.html
