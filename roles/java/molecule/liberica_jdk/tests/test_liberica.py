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


# Пример теста с проверкой пакета
def test_package(host):
    p = host.package("bellsoft-java8-full")
    assert p.is_installed
    assert '1.8.0' in p.version


def test_env_file(host):
    p = host.file('/etc/profile.d/java_home.sh')
    assert p.exists
    assert p.mode == 0o755
    assert 'JAVA_HOME' in p.content_string


# Остальные модули можно найти в подробной и короткой документации на сайте
# https://testinfra.readthedocs.io/en/latest/modules.html
