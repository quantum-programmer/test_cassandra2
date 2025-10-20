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
module: vmsapi_vm_state
short_description: Start/Stop/Restart VM.
description: Start/Stop/Restart VM.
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
  state:
    type: str
    description: Expected VM state.
    required: false
    default: 'started'    
    choices: ['started', 'stopped', 'restarted']
  use_poweroff:
    type: bool
    description: Use poweroff for stopping VM.
    required: false
    default: false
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

# Restart VM on localhost playbook
- name: localhost playbook
  hosts: localhost
  tasks:
  - import_role:
      name: vmsapi

  - name: restart VM
    vmsapi_vm:
      api_url: "{{ vmsapi_url }}"
      api_client_id: "{{ vmsapi_client_id }}"
      api_client_secret: "{{ vmsapi_client_secret }}"
      vm_name: delme.dev.kontur.ru
      state: restarted

# Restart VM on target hosts playbook
- name: target hosts playbook
  hosts: target_hosts
  tasks:
  - import_role:
      name: vmsapi

  - name: restart VM
    delegate_to: localhost
    vmsapi_vm:
      api_url: "{{ vmsapi_url }}"
      api_client_id: "{{ vmsapi_client_id }}"
      api_client_secret: "{{ vmsapi_client_secret }}"
      vm_name: "{{ inventory_hostname }}"
      state: restarted

# Start VM
- name: start VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    state: started

# Stop VM with shutdown
- name: stop VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    state: stopped

# Stop VM with poweroff
- name: stop VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    state: stopped
    use_poweroff: yes

# Restart VM with shutdown
- name: restart VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    state: restarted

# Restart VM with poweroff
- name: restart VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    state: restarted
    use_poweroff: yes

# Dryrun - show need changes or not
- name: stop VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    state: stopped
  check_mode: yes

# Show trace information on fail
- name: restart VM
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    state: restarted
    use_poweroff: yes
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

def get_actual_state(module, vm):
    vm_status = vm['status']
    vm_status_list = ['running', 'stopped']
    if vm_status not in vm_status_list:
        raise ModuleError('Unexpected VM status', status=vm_status, available=vm_status_list)
    
    actual_state = 'started' if vm_status == 'running' else vm_status
    return actual_state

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
            state=dict(type='str', required=False, default='started', choices=['started', 'stopped', 'restarted']),
            use_poweroff=dict(type='bool', required=False, default=False),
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
        passport_client = PassportClient('https://passport.skbkontur.ru', logger)
        api_token = passport_client.get_token(module.params['api_client_id'], module.params['api_client_secret'])
        module.no_log_values.add(api_token)

        vmsapi_client = VMsApiClient(module.params['api_url'], api_token, logger)
        vm_name = module.params['vm_name']
        subscription, vm = get_subscription_and_vm(module, vm_name, vmsapi_client)
        
        state_expected = module.params['state']
        logger.log_message('resolve expected state', state=state_expected)

        state_actual = get_actual_state(module, vm)
        logger.log_message('resolve actual state', state=state_actual)

        state_need_change = state_actual != state_expected
        ok_args = dict(
            module=module, 
            changed=state_need_change, 
            check_mode=module.check_mode, 
            before=dict(name=vm_name, state=state_actual), 
            after=dict(name=vm_name, state=state_expected),
            logger=logger
        )
        if not state_need_change or module.check_mode:
            ok(**ok_args)

        if state_expected== 'stopped' or (state_expected == 'restarted' and state_actual == 'started'):
            if module.params['use_poweroff']:
                vmsapi_client.stop_vm(subscription_id=subscription['id'], vm_id=vm['id'])
            else:
                vmsapi_client.shutdown_vm(subscription_id=subscription['id'], vm_id=vm['id'])

        if state_expected == 'started' or state_expected == 'restarted':
            vmsapi_client.start_vm(subscription_id=subscription['id'], vm_id=vm['id'])

        ok(**ok_args)
    except ModuleError as e:
        fail(module, title=e.title, **e.data, logger=logger)
    except OperationError as e:
        fail(module, title=str(e), error=e, logger=logger)
    except Exception as e:
        fail(module, title='unexpected error occurred during execution', error=e, logger=logger)


if __name__ == '__main__':
    main()
