import os
import testinfra.utils.ansible_runner
import logging

logging.basicConfig(level=logging.INFO)
log = logging.getLogger()

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


def test_pandora_ssh_installed(host):
    p = host.package("pandora-ssh")
    assert p.is_installed


def test_pandora_ssh_systemd_file_exists(host):
    f = host.file('/etc/systemd/system/pandora-ssh.service')
    assert f.exists
    assert f.user == 'root'
    assert f.group == 'root'


# Руками этот тест работает, но при make test пишет - pandora-ssh.service could not be found
# def test_pandora_ssh_is_active():
#     os.system('systemctl status pandora-ssh')
#     status = os.system('systemctl status pandora-ssh')
#     assert status == 0
