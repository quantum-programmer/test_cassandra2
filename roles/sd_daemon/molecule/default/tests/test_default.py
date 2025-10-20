import os
import testinfra.utils.ansible_runner
import logging

logging.basicConfig(level=logging.INFO)
log = logging.getLogger()

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')

# Писать тесты можно не только в этом файле, а в любом файле начинающимся с test_ и заканчивающимся расширением py
# Внутри папки tests
# Если есть общие тесты для многих сценариев, их можно вынести в папку common


# Базовый тест (работа с файлом)
def test_hosts_file(host):
    if host.system_info.distribution == 'centos':
        log.info('Hey from logger!')
    f = host.file('/etc/hosts')
    assert f.exists
    assert f.user == 'root'
    assert f.group == 'root'


# Пример теста с запуском команды в консоли
# def test_whoami(host):
#     r = host.run('whoami')
#     assert r.rc == 0
#     assert r.succeeded
#     assert r.stdout == 'root\n'
#     assert r.stderr == ''


# Пример теста с проверкой пакета
# def test_package(host):
#   p = host.package("nginx")
#   assert p.is_installed
#   assert p.release == '1.el6'
#   assert p.version == '1.2.1-2.2+wheezy3'


# Остальные модули можно найти в подробной и короткой документации на сайте
# https://testinfra.readthedocs.io/en/latest/modules.html
