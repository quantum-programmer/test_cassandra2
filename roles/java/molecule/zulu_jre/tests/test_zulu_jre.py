import logging
import os

import testinfra.utils.ansible_runner

logging.basicConfig(level=logging.INFO)
log = logging.getLogger()

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


def test_java_version(host):
    r = host.run('java -version')
    assert r.succeeded
    assert '8' in r.stderr
    assert 'Runtime Environment' in r.stderr


def test_package(host):
    p = host.package("zulu8-jre")
    assert p.is_installed
    assert '8.0' in p.version

# Остальные модули можно найти в подробной и короткой документации на сайте
# https://testinfra.readthedocs.io/en/latest/modules.html
