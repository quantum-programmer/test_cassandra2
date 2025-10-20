#!/usr/bin/python
# -*- coding: utf-8 -*-
#
# (c) 2020, SKB Kontur
# The MIT License (https://opensource.org/licenses/MIT)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

ANSIBLE_METADATA = {'metadata_version': '1.1',
                    'status': ['preview'],
                    'supported_by': 'community'}

DOCUMENTATION = r'''
---
module: vmsapi_vm_disk
short_description: Update VM disk size
description: Update VM disk size
version_added: "2.9.10"
author: "Marat Fazulzyanov (@east1k)"
options:
  api_url:
    type: str
    description: URL to VMsAPI before parts '/api'.
    required: true
  api_client_id:
    type: str
    description: Passport client id for authorization.
    required: true
  api_client_secret:
    type: str
    description: Passport client secret for authorization.
    required: true
  vm_name:
    type: str
    description: VM name (short and fqdn notation available).
    required: true
  vm_disk_size:
    type: int
    description: Expected disk size (Gb).
    required: true
  flags:
    description:
      - For control available VM manipulation.
    suboptions:
      ok_if_size_is_larger:
        type: bool
        description:
          - return OK if actual size is larger than expected.
        required: false
        default: true
      ok_if_diff_less_than_5Gb:
        type: bool
        description:
          - return OK if actual and expected size diff less than 5 Gb.
        required: false
        default: true
  output:
    description: Flags for manage output data.
    suboptions:
      trace:
        type: str
        description: Show trace information for debug and investigate problems.
        required: false
        default: 'disable'    
        choices: ['enable', 'disable', 'onerror']

seealso:
  - name: VMsAPI documentation
    description: Information about VMs API authorization and available endpoints.
    link: https://wiki.skbkontur.ru/display/KIT/VMs+API+v1

requirements:
  - Python 3.6+
  - module requests

notes:
  - Support check_mode.
  - Support diff mode.
'''

EXAMPLES = r'''
# Before module first using need write import
- import_role:
    name: vmsapi

# Set VM disk size to 200 Gb
# But skip if actual disk size is larger than expected or actual and expected diff less than 5 Gb
- name: expand disk to 200 Gb
  delegate_to: localhost
  vmsapi_vm_disk:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_disk_size: 200

# Set VM disk size to 200 Gb or DIE
- name: expand disk to 200 Gb
  delegate_to: localhost
  vmsapi_vm_disk:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_disk_size: 200
    flags:
      ok_if_size_is_larger: no
      ok_if_diff_less_than_5Gb: no

# Dryrun - show need changes or not
- name: expand disk to 200 Gb
  delegate_to: localhost
  vmsapi_vm_disk:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_disk_size: 200
  check_mode: yes

# Show trace information on fail
- name: expand disk to 200 Gb
  delegate_to: localhost
  vmsapi_vm_disk:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_disk_size: 200
    output:
      trace: onerror
'''

from ansible.module_utils.basic import AnsibleModule

from ansible.module_utils.kontur_converters import to_dict, to_short_hostname
from ansible.module_utils.kontur_errors import ModuleError, OperationError, ErrorInfo
from ansible.module_utils.kontur_logger import Logger

from ansible.module_utils.passport import PassportClient
from ansible.module_utils.vmsapi import VMsApiClient


def ok(module, changed=False, check_mode=False, before=None, after=None, logger: Logger = None, **kwargs):
    result = {
        'changed': changed,
        'diff': {
            'before': before or {},
            'after': after or {}
        }
    }
    if check_mode:
        result['check_mode'] = check_mode
    if logger is not None:
        logger.append_log_on_success(result)
    module.exit_json(**result, **to_dict(kwargs))


def fail(module, title, error=None, logger: Logger = None, **kwargs):
    result = dict(msg=title)
    if error is not None:
        result['error'] = to_dict(ErrorInfo(error))
        pass
    if logger is not None:
        logger.append_log_on_failure(result)
    module.fail_json(**result, **to_dict(kwargs))

def compare_state(module, disk_size_expected, disk_size_actual):
    diff = disk_size_expected - disk_size_actual
    skip_if_diff_less_then_5Gb = abs(diff) < 5 and module.params['flags']['ok_if_diff_less_than_5Gb']
    skip_if_disk_is_larger = diff < 0 and module.params['flags']['ok_if_size_is_larger']
    if diff == 0 or skip_if_diff_less_then_5Gb or skip_if_disk_is_larger:
        return dict(
            need_change=False,
            before=disk_size_actual,
            after=disk_size_actual,
            diff=0
        )

    if diff < 0:
        raise ModuleError('Disk size is larger than expected, disk size reducing is not supported', vm_name=module.params['vm_name'], expected_size=disk_size_expected, actual_size=disk_size_actual)
    
    return dict(
        need_change=True,
        before=disk_size_actual,
        after=disk_size_expected,
        diff=diff
    )

def get_disk_size_actual(vm):
    if len(vm['disks']) > 1:
        raise ModuleError('Multidisk VM is not supported', vm_name=vm['name'], disks=len(vm['disks']))
    vm_disk = vm['disks'][0]
    return vm_disk['diskMaximumSizeGb']

def get_subscription_and_vm(module, vm_name, vmsapi_client):
    subscriptions = vmsapi_client.get_subscriptions()
    vm_name_short = to_short_hostname(vm_name)
    subscription_name = vmsapi_client.search_vm_subscription_name(vm_name=vm_name_short)
    if subscription_name is None:
        raise ModuleError('Not found VM subscription', vm_name=vm_name_short)
    subscription = next((x for x in subscriptions if x.get('name', None) == subscription_name), None)
    if subscription is None:
        raise ModuleError('VM is exists in foreign subscription', vm_name=vm_name_short, subscription=subscription_name, available_subscriptions=subscriptions)
    vm = vmsapi_client.search_vm_by_name(subscription['id'], vm_name_short)
    if vm is None:
        raise ModuleError('VM not found in subscription', subscription=subscription_name, vm_name=vm_name_short)
    return (subscription, vm)

def main():
    module = AnsibleModule(
        argument_spec=dict(
            api_url=dict(type='str', required=True),
            api_client_id=dict(type='str', required=True),
            api_client_secret=dict(type='str', required=True, no_log=True),
            vm_name=dict(type='str', required=True),
            vm_disk_size=dict(type='int', required=True),
            flags=dict(type='dict',
                       options=dict(
                           ok_if_size_is_larger=dict(type='bool', required=False, default=True),
                           ok_if_diff_less_than_5Gb=dict(type='bool', required=False, default=True)),
                       default=dict(
                           ok_if_size_is_larger=True,
                           ok_if_diff_less_than_5Gb=True)),
            output=dict(type='dict',
                       options=dict(
                           trace=dict(type='str', required=False, default='disable', choices=['enable', 'disable', 'onerror'])),
                       default=dict(
                           trace='disable')),
        ),
        supports_check_mode=True
    )
    
    logger = Logger(module.params['output']['trace'])
    try:
        vm_name = module.params['vm_name']
        vm_disk_size = module.params['vm_disk_size']
        if (vm_disk_size % 100) != 0:
            raise ModuleError('Parameter [vm_disk_size] must be a multiply of 100', disk_size=vm_disk_size)

        passport_client = PassportClient('https://passport.skbkontur.ru', logger)
        api_token = passport_client.get_token(module.params['api_client_id'], module.params['api_client_secret'])
        module.no_log_values.add(api_token)

        vmsapi_client = VMsApiClient(module.params['api_url'], api_token, logger)        
        subscription, vm = get_subscription_and_vm(module, vm_name, vmsapi_client)
        
        disk_size_expected = vm_disk_size
        logger.log_message('resolve expected state', disk_size=disk_size_expected)

        disk_size_actual = get_disk_size_actual(vm)
        logger.log_message('resolve actual state', disk_size=disk_size_actual)

        diff_state = compare_state(module, disk_size_expected, disk_size_actual)
        ok_args = dict(
            module=module,            
            check_mode=module.check_mode,
            changed=diff_state['need_change'],
            before=dict(disk_size=diff_state['before']), 
            after=dict(disk_size=diff_state['after']),
            logger=logger
        )
        if diff_state['need_change'] and not module.check_mode:
            vmsapi_client.expand_disk(subscription_id=subscription['id'], vm_id=vm['id'], disk_size=diff_state['diff'])
        ok(**ok_args)
    except ModuleError as e:
        fail(module, title=e.title, **e.data, logger=logger)
    except OperationError as e:
        fail(module, title=str(e), error=e, logger=logger)
    except Exception as e:
        fail(module, title='unexpected error occurred during execution', error=e, logger=logger)


if __name__ == '__main__':
    main()
