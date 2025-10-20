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
        assert not repo_file.exists

        key_file = host.file('/etc/apt/keyrings/kontur_nexus.asc')
        assert not key_file.exists
        key_file = host.file('/etc/apt/keyrings/kontur_nexus.gpg')
        assert not key_file.exists

    if host.system_info.distribution == 'centos':
        repo_file = host.file('/etc/yum.repos.d/kontur_nexus.repo')
        assert not repo_file.exists


def test_repolist_nexus_check(host):
    # repo только для centos
    if host.system_info.distribution == 'centos':
        result = host.run('yum repolist')
        assert result.succeeded
        assert 'kontur-nexus' not in result.stdout
        assert 'kontur-repo' not in result.stdout
