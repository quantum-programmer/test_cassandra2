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
module: vmsapi_vm
short_description: Create/Change/Remove VM.
description:
  - Create/Remove VM.
  - Recreate VM for change OS template.
  - Change CPUxRAM configuration.
  - Change Network configuration.
  - Move VM to other subscription.
version_added: "2.9.10"
author: "Marat Fazulzyanov (@east1k)"
options:
  api_url:
    type: str
    description:
      - URL to VMsAPI before parts '/api'.
    required: true
  api_client_id:
    type: str
    description:
      - Passport client id for authorization.
    required: true
  api_client_secret:
    type: str
    description:
      - Passport client secret for authorization.
    required: true
  vm_name:
    type: str
    description:
      - VM name (short and fqdn notation available).
    required: true
  vm_description:
    type: str
    description:
      - Description for VM (Cannot pass empty string).
    required: false
    default: None
  vm_subscription:
    type: str
    description:
      - Subscription name (example - Exploitation-Standard-Testing).
    required: true
  vm_image:
    type: str
    description:
      - OS image name (example - Win-2019-DEV-100Gb).
      - Required for present state.
    required: false
    default: null
  vm_configuration:
    type: str
    description:
      - CPUxRAM configuration name (example - Std-02C-02G).
      - Required for present state.
    required: false
    default: null
  vm_network:
    type: str
    description:
      - Network name from subscription (example - XLT-Exploitation).
      - Required for present state.
    required: false
    default: null
  vm_project:
    type: str
    description:
      - Command/Project paying for these virtual resourses (should get from Bokrug, cannot pass empty string).
    required: false
    default: None
  nested_virtualization:
    type: bool
    description:
      - Support nested virtualization on virtual machine
    required: false
    default: None
  state:
    type: str
    description:
      - VM to be or not to be.
    required: false
    default: 'present'    
    choices: ['present', 'absent']
  options:
    description:
      - Extra options for create VM operation.
    suboptions:
      admin_password:
        type: str
        description:
          - Local admin password.
        required: false
        default: null
      ssh_key:
        type: str
        description:
          - Local admin SSH key for linux OS.
        required: false
        default: null
      product_key:
        type: str
        description:
          - Product key for specific Windows images.
        required: false
        default: null
      nested_virtualization:
        type: bool
        description:
          - Support nested virtualization on virtual machine (obsolete, should changed to nested_virtualization in the main parameters` block)
        required: false
        default: None
        removed_at_date: 2025-01-01
        removed_from_collection: vmsapi_vm
  flags:
    description:
      - For control available VM manipulation.
    suboptions:
      vm_allow_create:
        type: bool
        description:
          - Allow create VM if it not exists.
        required: false
        default: true
      vm_allow_reboot:
        type: bool
        description:
          - Allow shutdown and/or start VM (example - for change CPUxRAM configuration).
        required: false
        default: false
      vm_allow_recreate:
        type: bool
        description:
          - Allow remove and create VM (example - for change OS image).
        required: false
        default: false
      vm_allow_delete:
        type: bool
        description:
          - Allow remove VM if should be not exists.
        required: false
        default: true
  output:
    description:
      - Flags for manage output data.
    suboptions:
      trace:
        type: str
        description:
          - Show trace information for debug and investigate problems.
        required: false
        default: 'disable'    
        choices: ['enable', 'disable', 'onerror']
      decision:
        type: bool
        description:
          - Show resolving required actions as flags.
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
  - Support diff mode.
'''

EXAMPLES = r'''
# Before module first using need write import
- import_role:
    name: vmsapi

# Create VM on localhost playbook
- name: localhost playbook
  hosts: localhost
  tasks:
  - import_role:
      name: vmsapi

  - name: create VM task
    vmsapi_vm:
      api_url: "{{ vmsapi_url }}"
      api_client_id: "{{ vmsapi_client_id }}"
      api_client_secret: "{{ vmsapi_client_secret }}"
      vm_name: delme.dev.kontur.ru
      vm_subscription: Exploitation-Standard-Testing
      vm_image: Win-2019-DEV-100Gb
      vm_configuration: Std-02C-02G
      vm_network: XLT-Exploitation

# Create VM on target hosts playbook
- name: target hosts playbook
  hosts: target_hosts
  tasks:
  - import_role:
      name: vmsapi

  - name: create VM task
    delegate_to: localhost
    vmsapi_vm:
      api_url: "{{ vmsapi_url }}"
      api_client_id: "{{ vmsapi_client_id }}"
      api_client_secret: "{{ vmsapi_client_secret }}"
      vm_name: "{{ inventory_hostname }}"
      vm_subscription: Exploitation-Standard-Testing
      vm_image: Win-2019-DEV-100Gb
      vm_configuration: Std-02C-02G
      vm_network: XLT-Exploitation

# Create VM with special options
- name: create VM task
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-7-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
    options:
      admin_password: 123456
      product_key: ABCDE-GPHP7-G8C3J-P6JXR-OPRST

# Remove VM
- name: remove VM task
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    state: absent

# Show error if need remove VM
- name: remove VM task
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    state: absent
    flags:
      vm_allow_delete: no

# Show error if need create VM
- name: remove VM task
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-2016-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
    state: present
    flags:
      vm_allow_create: no

# VM is exists and has Win-2016-DEV-100Gb image
# Recreate VM because image not equal
- name: recreate VM task
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-2019-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
    flags:
      vm_allow_recreate: yes

# VM is exists and has SD2-DEV.KONTUR.RU network
# Change VM network with reboot because network not equal
- name: recreate VM task
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-2019-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
    flags:
      vm_allow_reboot: yes

# VM is exists and has Win-2016-DEV-100Gb image
# Show error about image not equal
- name: recreate VM task
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-2019-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
    flags:
      vm_allow_recreate: no

# VM is exists and has Std-02C-02G configuration
# Reboot VM with change configuration
- name: change VM task
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-2019-DEV-100Gb
    vm_configuration: Std-04C-04G
    vm_network: XLT-Exploitation
    flags:
      vm_allow_reboot: yes

# VM is exists and has Std-02C-02G configuration
# Skip change configuration by flag
- name: change VM task
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-2019-DEV-100Gb
    vm_configuration: Std-04C-04G
    vm_network: XLT-Exploitation
    flags:
      vm_skip_configuration_compare: yes

# Show trace information on fail
- name: create VM task
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-7-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
    output:
      trace: onerror

# Dryrun - show need changes or not
- name: create VM task
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-2016-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
  check_mode: yes

# Change VM description
- name: create VM task
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-2016-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
    vm_description: Host for Application

# Change VM project
- name: create VM task
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-2016-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
    vm_project: DBaaS

# Set nested virtualization
- name: create VM task
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-2016-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
    nested_virtualization: true

# Full equip example
- name: create VM task
  delegate_to: localhost
  vmsapi_vm:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_name: "{{ inventory_hostname }}"
    vm_subscription: Exploitation-Standard-Testing
    vm_image: Win-2016-DEV-100Gb
    vm_configuration: Std-02C-02G
    vm_network: XLT-Exploitation
    vm_description: Host for Application
    vm_project: Test
    nested_virtualization: true
    state: present
    options:
      admin_password: 123456
      ssh_key: ssh-rsa 123...456 delme
      product_key: ABCDE-GPHP7-G8C3J-P6JXR-OPRST
    flags:
      vm_allow_create: yes
      vm_allow_reboot: yes
      vm_allow_recreate: yes
      vm_allow_delete: yes
      vm_skip_subscription_compare: no
      vm_skip_image_compare: no
      vm_skip_configuration_compare: no
      vm_skip_network_compare: no
    output:
      trace: onerror
      decision: yes
  check_mode: yes
  diff: yes
'''

import re
from time import sleep

from ansible.module_utils.basic import AnsibleModule

from ansible.module_utils.kontur_converters import to_dict, to_short_hostname
from ansible.module_utils.kontur_errors import ModuleError, OperationError, ErrorInfo
from ansible.module_utils.kontur_logger import Logger

from ansible.module_utils.passport import PassportClient
from ansible.module_utils.vmsapi import VMsApiClient


def ok(module, changed=False, check_mode=False, before=None, after=None, diff_state=None, logger: Logger = None, **kwargs):
    result = {
        'changed': changed,
        'diff': {
            'before': before or {},
            'after': fill_none_value_from_actual(after, before) or {}
        }
    }
    if check_mode:
        result['check_mode'] = check_mode
    if module.params['output']['decision'] and diff_state is not None:
        result['decision'] = diff_state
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

def fill_none_value_from_actual(after, before):
    return {k:(v if v is not None else before.get(k)) for k,v in after.items()}

def get_expected_state(module: AnsibleModule, user_scope: dict, actual_state: dict) -> dict:
    vm_name = to_short_hostname(module.params['vm_name'])    
    vm_name_regex = r'^[A-Za-z0-9\-_]{1,15}$'
    if not re.match(vm_name_regex, vm_name):
        raise ModuleError('VM name is not valid', vm_name=vm_name, validation=str(vm_name_regex))

    state = module.params['state']
    if state == 'absent':
        expected_state = dict(
            name=vm_name,
            description=None,
            project=None,
            subscription=None,
            image=None,
            configuration=None,
            network=None,
            nestedvirtual=None,
            state='absent',
        )
        return (expected_state, None)
    
    subscription_name = module.params['vm_subscription']
    subscription = next(filter(lambda sub: sub['name'].lower() == subscription_name.lower(), user_scope['subscriptions']), None)
    if subscription is None:
        raise ModuleError('Target subscription not found in user scope', target_subscription=subscription_name, available_subscriptions=user_scope['subscriptions'])

    image_name_from_args = module.params['vm_image']
    image_name_from_args_lower = image_name_from_args.lower() if image_name_from_args is not None else None
    image_name_from_api =  next((img['name'] for img in user_scope['images'] if img['name'].lower() == image_name_from_args_lower), None)
    image_name_from_host = actual_state['image'] if actual_state['image'] is not None and actual_state['image'].lower() == image_name_from_args_lower else None
    image = image_name_from_api or image_name_from_host

    if image is None: 
        raise ModuleError('Target image not found in user scope', target_image=image_name_from_args, available_images=user_scope['images'])

    configuration_name = module.params['vm_configuration']
    configuration = next(filter(lambda cnf: cnf['name'].lower() == configuration_name.lower(), user_scope['configurations']), None)
    
    if configuration is None:
        raise ModuleError('Target configuration not found in user scope', target_configuration=configuration_name, available_configurations=user_scope['configurations'])

    network_name = module.params['vm_network']
    network = next(filter(lambda net: net.lower() == network_name.lower(), subscription['networks']), None)
    if network is None:
        raise ModuleError('Target network not found in subscription', target_network=network_name, subscription=subscription)

    nestedvirtual = module.params['nested_virtualization'] if module.params['nested_virtualization'] is not None else module.params['options']['nested_virtualization']

    expected_state = dict(
        name=vm_name,
        description=module.params['vm_description'],
        project=module.params['vm_project'],
        subscription=subscription['name'],
        image=image,
        configuration=configuration['name'],
        network=network,
        nestedvirtual=nestedvirtual,
        state=state,
    )
    return (expected_state, subscription)

def get_actual_state(module, user_scope, vmsapi_client):
    vm_name = to_short_hostname(module.params['vm_name'])
    subscription_name = vmsapi_client.search_vm_subscription_name(vm_name=vm_name)

    if subscription_name is None:
        actual_state = dict(
            name=vm_name,
            description=None,
            project=None,
            subscription=None,
            image=None,
            configuration=None,
            network=None,
            nestedvirtual=None,
            state='absent',
        )
        return (actual_state, None, None)

    subscription = next(filter(lambda sub: sub['name'].lower() == subscription_name.lower(), user_scope['subscriptions']), None)
    if subscription is None:
        raise ModuleError('VM is exists in foreign subscription', subscription=subscription_name, available_subscriptions=user_scope['subscriptions'])

    vm = vmsapi_client.search_vm_by_name(subscription['id'], vm_name)
    if vm is None:
        raise ModuleError('VM not found in subscription', subscription=subscription_name, vm_name=vm_name)

    vm_network_name = vm['network']
    vm_configuration_name = vm['hardwareProfile']
    vm_image_name = vm.get('customProperties', {}).get('VmTemplate', None)
    
    vm_status = vm['status']
    vm_status_list = ['running', 'stopped']
    if vm_status not in vm_status_list:
        raise ModuleError('Unexpected VM status', status=vm_status, available=vm_status_list)

    actual_state = dict(
        name=vm_name,
        description=vm['rawObject']['Description'] if vm['rawObject']['Description'] != '' else None,
        project=vm.get('customProperties', {}).get('Project', None),
        subscription=subscription['name'],
        image=vm_image_name,
        configuration=vm_configuration_name,
        network=vm_network_name,
        nestedvirtual=vm['rawObject']['EnabledNestedVirtualization'],
        state='present'
    )
    return (actual_state, subscription, vm)

def compare_state(module, actual_state, expected_state):
    flags = module.params['flags']
    vm_is_present = actual_state['state'] == 'present' and expected_state['state'] == 'present'
    vm_need_create = actual_state['state'] == 'absent' and expected_state['state'] == 'present'
    vm_need_delete = actual_state['state'] == 'present' and expected_state['state'] == 'absent'
    vm_need_change_description = vm_is_present and actual_state['description'] != expected_state['description'] and expected_state['description'] is not None
    vm_need_change_project = vm_is_present and actual_state['project'] != expected_state['project'] and expected_state['project'] is not None
    vm_need_change_subscription = vm_is_present and actual_state['subscription'] != expected_state['subscription'] and not flags['vm_skip_subscription_compare']
    vm_need_change_image = vm_is_present and actual_state['image'] != expected_state['image'] and not flags['vm_skip_image_compare']
    vm_need_change_network = vm_is_present and actual_state['network'] != expected_state['network'] and not flags['vm_skip_network_compare']
    vm_need_change_configuration = vm_is_present and actual_state['configuration'] != expected_state['configuration'] and not flags['vm_skip_configuration_compare']
    vm_need_change_nested_virt = vm_is_present and actual_state['nestedvirtual'] != expected_state['nestedvirtual'] and expected_state['nestedvirtual'] is not None

    state_need_change = True in (
        vm_need_create,
        vm_need_delete,
        vm_need_change_subscription,
        vm_need_change_image,
        vm_need_change_network,
        vm_need_change_configuration,
        vm_need_change_description,
        vm_need_change_project,
        vm_need_change_nested_virt
    )
    
    return dict(
        vm_need_create=vm_need_create,
        vm_need_delete=vm_need_delete,
        vm_need_change_description=vm_need_change_description,
        vm_need_change_project=vm_need_change_project,
        vm_need_change_subscription=vm_need_change_subscription,
        vm_need_change_image=vm_need_change_image,
        vm_need_change_network=vm_need_change_network,
        vm_need_change_configuration=vm_need_change_configuration,
        vm_need_change_nested_virt=vm_need_change_nested_virt,
        state_need_change=state_need_change,
        **flags
    )

def assert_state_after_manipulation(module, user_scope, vmsapi_client, expected_state, diff_before_manipulation):
    state_after_manipulation, _, _ = get_actual_state(module, user_scope, vmsapi_client)
    diff_after_manipulation = compare_state(module, state_after_manipulation, expected_state)
    if diff_after_manipulation['state_need_change']:
        raise ModuleError('VM is not reached expected state after manipulation', before=diff_before_manipulation, after=diff_after_manipulation)

def invoke_vm_manipulation(module, user_scope, vmsapi_client, state_expected, diff_state, actual_vm, actual_subscription, expected_subscription):
    if diff_state['vm_need_delete']:
        if diff_state['vm_allow_delete']:
            if actual_vm['status'] != 'stopped':
                vmsapi_client.shutdown_vm(subscription_id=actual_subscription['id'], vm_id=actual_vm['id'])
            vmsapi_client.delete_vm(subscription_id=actual_subscription['id'], vm_id=actual_vm['id'])
            return
        else:
            raise ModuleError('VM need delete, but delete vm is not allowed for fix it (see flags)', state=diff_state)
    
    vm_is_created_now = False
    options_admin_password = module.params['options']['admin_password']
    options_ssh_key = module.params['options']['ssh_key']
    options_product_key = module.params['options']['product_key']
    
    if diff_state['vm_need_create']:
        if diff_state['vm_allow_create']:
            vmsapi_client.create_vm(subscription_id=expected_subscription['id'],
                                    vm_name=state_expected['name'],
                                    configuration_name=state_expected['configuration'],
                                    image_name=state_expected['image'],
                                    network_name=state_expected['network'],
                                    vm_description=state_expected['description'],
                                    admin_password=options_admin_password,
                                    ssh_key=options_ssh_key,
                                    product_key=options_product_key,
                                    nested_virtualization=state_expected['nestedvirtual'] if state_expected['nestedvirtual'] is not None else False)
            vm_is_created_now = True
        else:
            raise ModuleError('VM need create, but create vm is not allowed for fix it (see flags)', state=diff_state)

    if diff_state['vm_need_change_image'] or diff_state['vm_need_change_subscription']:
        if not diff_state['vm_allow_recreate']:
          raise ModuleError('VM need recreate, but recreate vm is not allowed for fix it (see flags)', state=diff_state)
        
        image_is_available_in_api = any(filter(lambda img: img['name'] == state_expected['image'], user_scope['images']))
        if not image_is_available_in_api:
          raise ModuleError('VM need recreate, but image not found in api', target_image=state_expected['image'], available_images=user_scope['images'])

        if actual_vm['status'] != 'stopped':
            vmsapi_client.shutdown_vm(subscription_id=actual_subscription['id'], vm_id=actual_vm['id'])
        vmsapi_client.delete_vm(subscription_id=actual_subscription['id'], vm_id=actual_vm['id'])
        vmsapi_client.create_vm(subscription_id=expected_subscription['id'],
                                vm_name=state_expected['name'],
                                configuration_name=state_expected['configuration'],
                                image_name=state_expected['image'],
                                network_name=state_expected['network'],
                                vm_description=state_expected['description'],
                                admin_password=options_admin_password,
                                ssh_key=options_ssh_key,
                                product_key=options_product_key,
                                nested_virtualization=state_expected['nestedvirtual'] if state_expected['nestedvirtual'] is not None else False)
        vm_is_created_now = True

    if vm_is_created_now:
        sleep(60) # после создания vm гелиос не всегда успевает установить все метаданные по ней https://kontur.slack.com/archives/CE3EZ7924/p1689746394564649?thread_ts=1689578349.845579&cid=CE3EZ7924
        actual_subscription = expected_subscription # после создания мы стопудов поменяли подписку на ожидаемую
        actual_vm = vmsapi_client.search_vm_by_name(subscription_id=actual_subscription['id'], vm_name=state_expected['name'])
        if actual_vm is None:
            raise ModuleError('VM not found after creation', state=diff_state)
          

    if not vm_is_created_now and diff_state['vm_need_change_description']:
        vmsapi_client.change_vm_description(subscription_id=actual_subscription['id'],
                                            vm_id=actual_vm['id'],
                                            vm_description=state_expected['description'])
            
    if diff_state['vm_need_change_project'] or (vm_is_created_now and state_expected['project'] is not None):
        vmsapi_client.change_vm_project(subscription_id=actual_subscription['id'],
                                        vm_id=actual_vm['id'],
                                        project_name=state_expected['project'])

    if not vm_is_created_now and True in (
        diff_state['vm_need_change_configuration'],
        diff_state['vm_need_change_network'],
        diff_state['vm_need_change_nested_virt']):
                        
            if diff_state['vm_allow_reboot']:
                if actual_vm['status'] != 'stopped':
                    vmsapi_client.shutdown_vm(subscription_id=actual_subscription['id'], vm_id=actual_vm['id'])
                if diff_state['vm_need_change_configuration']:
                    vmsapi_client.change_vm_configuration(subscription_id=actual_subscription['id'],
                                                          vm_id=actual_vm['id'],
                                                          configuration_name=state_expected['configuration'])
                if diff_state['vm_need_change_network']:
                    vmsapi_client.change_vm_network(subscription_id=actual_subscription['id'],
                                                        vm_id=actual_vm['id'],
                                                        network_name=state_expected['network'])
                if diff_state['vm_need_change_nested_virt']:
                    vmsapi_client.change_vm_nested_virtual(subscription_id=actual_subscription['id'],
                                                        vm_id=actual_vm['id'],
                                                        nested=state_expected['nestedvirtual'])
                if actual_vm['status'] != 'stopped':
                    vmsapi_client.start_vm(subscription_id=actual_subscription['id'], vm_id=actual_vm['id'])
            else:
                raise ModuleError('VM need reboot for change configuration or network, but reboot vm is not allowed for fix it (see flags)', state=diff_state)
            
    return

def main():
    module = AnsibleModule(
        argument_spec=dict(
            api_url=dict(type='str', required=True),
            api_client_id=dict(type='str', required=True),
            api_client_secret=dict(type='str', required=True, no_log=True),
            vm_name=dict(type='str', required=True),
            vm_description=dict(type='str', required=False, default=None),
            vm_subscription=dict(type='str', required=False, default=None),
            vm_image=dict(type='str', required=False, default=None),
            vm_configuration=dict(type='str', required=False, default=None),
            vm_network=dict(type='str', required=False, default=None),
            vm_project=dict(type='str', required=False, default=None),
            nested_virtualization=dict(type='bool', required=False, default=None),
            state=dict(type='str', required=False, default='present', choices=['present', 'absent']),
            options=dict(type='dict',
                         options=dict(
                             admin_password=dict(type='str', required=False, default=None, no_log=True),
                             ssh_key=dict(type='str', required=False, default=None, no_log=True),
                             product_key=dict(type='str', required=False, default=None, no_log=True),
                             nested_virtualization=dict(type='bool', required=False, default=None, removed_at_date='2025-01-01', removed_from_collection='vmsapi_vm')),
                         default=dict(
                             admin_password=None,
                             ssh_key=None,
                             product_key=None,
                             nested_virtualization=None)),
            flags=dict(type='dict',
                       options=dict(
                           vm_allow_create=dict(type='bool', required=False, default=True),
                           vm_allow_reboot=dict(type='bool', required=False, default=False),
                           vm_allow_recreate=dict(type='bool', required=False, default=False),
                           vm_allow_delete=dict(type='bool', required=False, default=True),
                           vm_skip_subscription_compare=dict(type='bool', required=False, default=False),
                           vm_skip_image_compare=dict(type='bool', required=False, default=False),
                           vm_skip_configuration_compare=dict(type='bool', required=False, default=False),
                           vm_skip_network_compare=dict(type='bool', required=False, default=False)),
                       default=dict(
                           vm_allow_create=True,
                           vm_allow_reboot=False,
                           vm_allow_recreate=False,
                           vm_allow_delete=True,
                           vm_skip_subscription_compare=False,
                           vm_skip_image_compare=False,
                           vm_skip_configuration_compare=False,
                           vm_skip_network_compare=False)),
            output=dict(type='dict',
                       options=dict(
                           trace=dict(type='str', required=False, default='disable', choices=['enable', 'disable', 'onerror']),
                           decision=dict(type='bool', required=False, default=False)),
                       default=dict(
                           trace='disable',
                           decision=False)),
        ),
        required_if=[('state', 'present', ['vm_subscription', 'vm_image', 'vm_configuration', 'vm_network'])],
        supports_check_mode=True
    )
    
    logger = Logger(module.params['output']['trace'])
    try:
        passport_client = PassportClient('https://passport.skbkontur.ru', logger)
        api_token = passport_client.get_token(module.params['api_client_id'], module.params['api_client_secret'])
        module.no_log_values.add(api_token)

        vmsapi_client = VMsApiClient(module.params['api_url'], api_token, logger)
        user_scope = dict(
            subscriptions=vmsapi_client.get_subscriptions(),
            images=vmsapi_client.get_images(),
            configurations=vmsapi_client.get_configurations(),
        )
        
        state_actual, actual_subscription, actual_vm = get_actual_state(module, user_scope, vmsapi_client)
        logger.log_message('resolve actual state', state=state_actual)

        state_expected, expected_subscription = get_expected_state(module, user_scope, state_actual)
        logger.log_message('resolve expected state', state=state_expected)

        diff_state = compare_state(module, state_actual, state_expected)
        logger.log_message('resolve diff state', **diff_state)

        ok_args = dict(
            module=module, 
            changed=diff_state['state_need_change'], 
            check_mode=module.check_mode, 
            before=state_actual, 
            after=state_expected, 
            diff_state=diff_state,
            logger=logger
        )

        if not diff_state['state_need_change'] or module.check_mode:
          ok(**ok_args)

        invoke_vm_manipulation(module, user_scope, vmsapi_client, state_expected, diff_state, actual_vm, actual_subscription, expected_subscription)          
        assert_state_after_manipulation(module, user_scope, vmsapi_client, state_expected, diff_state)
        ok(**ok_args)
    except ModuleError as e:
        fail(module, title=e.title, **e.data, logger=logger)
    except OperationError as e:
        fail(module, title=str(e), error=e, logger=logger)
    except Exception as e:
        fail(module, title='unexpected error occurred during execution', error=e, logger=logger)


if __name__ == '__main__':
    main()
