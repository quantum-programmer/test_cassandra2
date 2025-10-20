import os
import logging
import testinfra.utils.ansible_runner

logging.basicConfig(level=logging.INFO)
log = logging.getLogger()

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


def test_nexus_repo_file(host):
    if host.system_info.distribution in ('ubuntu', 'debian'):
        repo_file = host.file('/etc/apt/sources.list.d/kontur_nexus.list')
        assert repo_file.exists
        assert repo_file.user == 'root'
        assert repo_file.group == 'root'

        key_file = host.file('/etc/apt/keyrings/kontur_nexus.asc')
        assert key_file.exists
        assert key_file.user == 'root'
        assert key_file.group == 'root'

        key_file = host.file('/etc/apt/keyrings/kontur_nexus.gpg')
        assert key_file.exists
        assert key_file.user == 'root'
        assert key_file.group == 'root'

    if host.system_info.distribution == 'centos':
        repo_file = host.file('/etc/yum.repos.d/kontur-nexus.repo')
        assert repo_file.exists
        assert repo_file.user == 'root'
        assert repo_file.group == 'root'


def test_repo_file(host):
    # repo только для centos
    if host.system_info.distribution == 'centos':
        repo_file = host.file('/etc/yum.repos.d/kontur-repo.repo')
        assert repo_file.exists
        assert repo_file.user == 'root'
        assert repo_file.group == 'root'


def test_repolist_nexus_check(host):
    # Адекватного способа проверки репы apt не найдено
    # (по сути update_cache: true уже говорит о том, что реп работает)
    if host.system_info.distribution == 'centos':
        result = host.run('yum repolist kontur-nexus')
        assert result.succeeded
        assert 'kontur-nexus' in result.stdout


def test_repolist_repo_check(host):
    # repo только для Centos
    if host.system_info.distribution == 'centos':
        result = host.run('yum repolist kontur-repo')
        assert result.succeeded
        assert 'kontur-repo' in result.stdout


# Остальные модули можно найти в подробной и короткой документации на сайте
# https://testinfra.readthedocs.io/en/latest/modules.html
