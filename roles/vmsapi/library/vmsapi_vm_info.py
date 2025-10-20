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
module: vmsapi_vm_info
short_description: Show information about VMs.
description: Show information about VMs.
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
    description: VM name for direct search (short and fqdn notation available).
    required: false
  vm_subscription:
    type: str
    description: Subscription name for direct search (example - Exploitation-Standard-Testing).
    required: false
  filter:
    description: Wildcards for filter returned VMs (* and ? available)
    suboptions:
      name:
        type: str
        description: filter by VM short name
        required: false
        default: None
      fullname:
        type: str
        description: filter by VM fqdn name
        required: false
        default: None
      subscription:
        type: str
        description: filter by subscription name
        required: false
        default: None
      os:
        type: str
        description: filter by os name
        required: false
        default: None
      status:
        type: str
        description: filter by VM status
        required: false
        default: None
      image:
        type: str
        description: filter by VM image name
        required: false
        default: None
      hypervisor:
        type: str
        description: filter by VM hypervisor fqdn name
        required: false
        default: None
      configuration:
        type: str
        description: filter by VM configuration name
        required: false
        default: None
  output:
    description: Flags for manage output data.
    suboptions:
      trace:
        type: str
        description: Show trace information for debug and investigate problems.
        required: false
        default: 'disable'    
        choices: ['enable', 'disable', 'onerror']
      name:
        type: str
        description: append to output VM short name
        required: false
        default: true
      fullname:
        type: str
        description: append to output VM fqdn name
        required: false
        default: true
      subscription:
        type: str
        description: append to output VM subscription name
        required: false
        default: true
      os:
        type: str
        description: append to output VM os name
        required: false
        default: true
      status:
        type: str
        description: append to output VM status
        required: false
        default: true
      image:
        type: str
        description: append to output VM image name
        required: false
        default: true
      hypervisor:
        type: str
        description: append to output VM hypervisor fqdn name
        required: false
        default: true
      configuration:
        type: str
        description: append to output VM configuration name
        required: false
        default: true
      disks:
        type: list
        description: append to output VM disks info
        required: false
        default: true
      description:
        type: str
        description: append to output description of VM
        required: false
        default: true
      project:
        type: str
        description: append to output project (team that pay virtual resourses)
        required: false
        default: false
      nested_virtualization:
        type: bool
        description: append to output parameter of nested virtualization
        required: false
        default: false
      raw:
        type: dict
        description: append to output VM internal raw output for debug
        required: false
        default: false

seealso:
  - name: VMsAPI documentation
    description: Information about VMs API authorization and available endpoints.
    link: https://wiki.skbkontur.ru/display/KIT/VMs+API+v1

requirements:
  - Python 3.6+
  - module requests

notes:
  - Support check_mode.
'''

EXAMPLES = r'''
# Before module first using need write import
- import_role:
    name: vmsapi

# Show VM on localhost playbook
- name: localhost playbook
  hosts: localhost
  tasks:
  - import_role:
      name: vmsapi

  - name: show VM
    vmsapi_vm_info:
      api_url: "{{ vmsapi_url }}"
      api_client_id: "{{ vmsapi_client_id }}"
      api_client_secret: "{{ vmsapi_client_secret }}"
      vm_name: delme.dev.kontur.ru

# Show VM on target hosts playbook
- name: target hosts playbook
  hosts: target_hosts
  tasks:
  - import_role:
      name: vmsapi

  - name: show VM
    delegate_to: localhost
    vmsapi_vm_info:
      api_url: "{{ vmsapi_url }}"
      api_client_id: "{{ vmsapi_client_id }}"
      api_client_secret: "{{ vmsapi_client_secret }}"
      vm_name: "{{ inventory_hostname }}"

# Show VMs from all available subscriptions
- name: Show VMs from all available subscriptions
  vmsapi_vm_info:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"

# Show VM by name
- name: Show VM by name
  vmsapi_vm_info:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"

# Show VMs from subscription
- name: Show VMs from subscription
  vmsapi_vm_info:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_subscription: Exploitation-Standard-Testing

# Show filtered by short name VMs from all available subscriptions
- name: Show filtered by short name VMs from all available subscriptions
  vmsapi_vm_info:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
  filter:
    name: "d?lme*"

# No append to output VM short name
- name: No append to output VM short name
  vmsapi_vm_info:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
  output:
    name: no

# Full equip example
- name: Full equip example
  vmsapi_vm_info:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: delme.dev.kontur.ru
    vm_subscription: Exploitation-Standard-Testing
    filter:
      name: "d?lme*"
      fullname: "*.dev.kontur.ru"
      subscription: "*-Standard-Testing"
      os: "Windows Server 201? Standard"
      status: running
      image: "*-100Gb"
      hypervisor: "*hv*"
      configuration: "Std-0?C-0?G"
    output:
      trace: disable
      name: yes
      fullname: yes
      subscription: yes
      network: yes
      os: yes
      status: yes
      image: yes
      hypervisor: yes
      configuration: yes
      disks: yes
      description: yes
      nested_virtualization: yes
      project: no
      raw: no
'''

import re
import fnmatch 

from ansible.module_utils.basic import AnsibleModule

from ansible.module_utils.kontur_converters import to_dict, to_short_hostname
from ansible.module_utils.kontur_errors import ModuleError, OperationError, ErrorInfo
from ansible.module_utils.kontur_logger import Logger

from ansible.module_utils.passport import PassportClient
from ansible.module_utils.vmsapi import VMsApiClient


def ok(module, logger: Logger = None, **kwargs):
    result = {
        'changed': False,
        'diff': {
            'before': {},
            'after': {}
        }
    }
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

def get_vm_by_name(vmsapi_client, vm_name, subscriptions):
    vm_name_short = to_short_hostname(vm_name)
    subscription_name = vmsapi_client.search_vm_subscription_name(vm_name=vm_name_short)
    if subscription_name is None:
        raise ModuleError('Not found target VM', vm=vm_name_short)      

    subscription = next(filter(lambda sub: sub['name'] == subscription_name, subscriptions), None)
    
    if subscription is None:
        raise ModuleError('VM is exists in other subscription', vm=vm_name_short, other_subscription=subscription_name, selected_subscriptions=subscriptions)

    vm = vmsapi_client.search_vm_by_name(subscription_id=subscription['id'], vm_name=vm_name_short)
    if vm is None:
        raise ModuleError('Not found target VM', vm=vm_name_short, subscription=subscription['name'])

    return dict(
        name=vm['vmName'],
        fullname=vm['computerName'],
        subscription=subscription['name'],
        image=vm.get('customProperties', {}).get('VmTemplate', None),
        configuration=vm['hardwareProfile'],
        network=vm['network'],
        os=vm['osName'],
        status=vm['status'],
        hypervisor=vm['hypervisor'],
        disks=vm['disks'],
        description=vm['rawObject']['Description'],
        project=vm['customProperties']['Project'] if 'Project' in vm['customProperties'] else None,
        nested_virtualization=vm['rawObject']['EnabledNestedVirtualization'],
        raw=vm['rawObject']
    )

def get_vm_by_id(vmsapi_client, subscription, vm_id):
    vm = vmsapi_client.get_vm_by_id(subscription_id=subscription['id'], vm_id=vm_id)
    return dict(
        name=vm['vmName'],
        fullname=vm['computerName'],
        subscription=subscription['name'],
        image=vm.get('customProperties', {}).get('VmTemplate', None),
        configuration=vm['hardwareProfile'],
        network=vm['network'],
        os=vm['osName'],
        status=vm['status'],
        hypervisor=vm['hypervisor'],
        disks=vm['disks'],
        raw=vm['rawObject']
    )

def get_vms(vmsapi_client, subscription):
    subscription_details = vmsapi_client.get_subscription_by_id(subscription_id=subscription['id'])
    vm_ids = subscription_details['vms'] if subscription_details['vms'] else []
    vms = [get_vm_by_id(vmsapi_client, subscription, vm_id) for vm_id in vm_ids]
    return vms

def get_vms_from_subscriptions(vmsapi_client, subscriptions):
    vms = list()
    for subscription in subscriptions:
        subscription_vms = get_vms(vmsapi_client, subscription)
        for vm in subscription_vms:
            vms.append(vm)
    return vms

def vm_is_matched(vm, filter):
    if filter is None:
        return True
    for rule in filter.items():
        if rule[1] is not None and not fnmatch.fnmatch(vm[rule[0]], rule[1]):
            return False
    return True

def format_vm(vm, format):
    if format is None:
        return vm
    result = dict()
    for rule in format.items():
        if rule[1] is not None and rule[1] is True and rule[0] in vm:
            result[rule[0]] = vm[rule[0]]
    return result

def main():
    module = AnsibleModule(
        argument_spec=dict(
            api_url=dict(type='str', required=True),
            api_client_id=dict(type='str', required=True),
            api_client_secret=dict(type='str', required=True, no_log=True),
            vm_name=dict(type='str', required=False, default=None),
            vm_subscription=dict(type='str', required=False, default=None),
            filter=dict(type='dict',
                        options=dict(
                            name=dict(type='str', required=False, default=None),
                            fullname=dict(type='str', required=False, default=None),
                            subscription=dict(type='str', required=False, default=None),
                            os=dict(type='str', required=False, default=None),
                            status=dict(type='str', required=False, default=None),
                            image=dict(type='str', required=False, default=None),
                            hypervisor=dict(type='str', required=False, default=None),
                            configuration=dict(type='str', required=False, default=None),
                        ),
                        default=dict(
                            name=None,
                            fullname=None,
                            subscription=None,
                            os=None,
                            status=None,
                            image=None,
                            hypervisor=None,
                            configuration=None,
                        )
            ),
            output=dict(type='dict',
                        options=dict(
                            trace=dict(type='str', required=False, default='disable', choices=['enable', 'disable', 'onerror']),
                            name=dict(type='bool', required=False, default=True),
                            fullname=dict(type='bool', required=False, default=True),
                            subscription=dict(type='bool', required=False, default=True),
                            network=dict(type='bool', required=False, default=True),
                            os=dict(type='bool', required=False, default=True),
                            status=dict(type='bool', required=False, default=True),
                            image=dict(type='bool', required=False, default=True),
                            hypervisor=dict(type='bool', required=False, default=True),
                            configuration=dict(type='bool', required=False, default=True),
                            disks=dict(type='bool', required=False, default=True),
                            description=dict(type='bool', required=False, default=True),
                            project=dict(type='bool', required=False, default=False),
                            nested_virtualization=dict(type='bool', required=False, default=False),
                            raw=dict(type='bool', required=False, default=False),
                        ),
                        default=dict(
                            trace='disable',
                            name=True,
                            fullname=True,
                            subscription=True,
                            network=True,
                            os=True,
                            status=True,
                            image=True,
                            hypervisor=True,
                            configuration=True,
                            disks=True,
                            description=True,
                            project=False,
                            nested_virtualization=False,
                            raw=False,
                        )
            ),
        ),
        supports_check_mode=True
    )
    
    logger = Logger(module.params['output']['trace'])
    try:
        passport_client = PassportClient('https://passport.skbkontur.ru', logger)
        api_token = passport_client.get_token(module.params['api_client_id'], module.params['api_client_secret'])
        module.no_log_values.add(api_token)

        vmsapi_client = VMsApiClient(module.params['api_url'], api_token, logger)
                
        subscription_name = module.params['vm_subscription']
        subscriptions = [vmsapi_client.get_subscription_by_name(name=subscription_name)] if subscription_name is not None else vmsapi_client.get_subscriptions()
        
        vm_name = module.params['vm_name']
        vms = [get_vm_by_name(vmsapi_client, vm_name, subscriptions)] if vm_name is not None else get_vms_from_subscriptions(vmsapi_client, subscriptions)
        vms_filtered = [vm for vm in vms if vm_is_matched(vm, module.params['filter'])]
        vms_formatted = [format_vm(vm, module.params['output']) for vm in vms_filtered]

        ok(module, logger=logger, vms=vms_formatted)
    except ModuleError as e:
        fail(module, title=e.title, **e.data, logger=logger)
    except OperationError as e:
        fail(module, title=str(e), error=e, logger=logger)
    except Exception as e:
        fail(module, title='unexpected error occurred during execution', error=e, logger=logger)


if __name__ == '__main__':
    main()
