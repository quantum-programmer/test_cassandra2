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
module: vmsapi_subscription_info
short_description: Show information about subscription.
description: Show information about subscription.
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
  vm_subscription:
    type: str
    description: Subscription name for direct search (example - Exploitation-Standard-Testing).
    required: false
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
'''

EXAMPLES = r'''
# Before module first using need write import
- import_role:
    name: vmsapi

# Show subscription info on localhost playbook
- name: localhost playbook
  hosts: localhost
  tasks:
  - import_role:
      name: vmsapi

  - name: show subscriptions info
    vmsapi_subscription_info:
      api_url: "{{ vmsapi_url }}"
      api_client_id: "{{ vmsapi_client_id }}"
      api_client_secret: "{{ vmsapi_client_secret }}"

# Show subscription info by all available subscriptions
- name: Show subscription info by all available subscriptions
  vmsapi_subscription_info:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"

# Show subscription info by target subscription
- name: Show subscription info by target subscription
  vmsapi_subscription_info:
    api_url: "{{ vmsapi_url }}"
    api_client_id: "{{ vmsapi_client_id }}"
    api_client_secret: "{{ vmsapi_client_secret }}"
    vm_subscription: Exploitation-Standard-Testing
'''

from ansible.module_utils.basic import AnsibleModule

from ansible.module_utils.kontur_converters import to_dict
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

def get_subscription_info(vmsapi_client, subscription):
    usages = vmsapi_client.get_usages(subscription_id=subscription['id'])
    return dict(
      id=subscription['id'],
      name=subscription['name'],
      networks=subscription['networks'],
      usages=usages
    )

def main():
    module = AnsibleModule(
        argument_spec=dict(
            api_url=dict(type='str', required=True),
            api_client_id=dict(type='str', required=True),
            api_client_secret=dict(type='str', required=True, no_log=True),
            vm_subscription=dict(type='str', required=False, default=None),
            output=dict(type='dict',
                        options=dict(
                            trace=dict(type='str', required=False, default='disable', choices=['enable', 'disable', 'onerror']),
                        ),
                        default=dict(
                            trace='disable',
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
        subscription_infos = [get_subscription_info(vmsapi_client, subscription) for subscription in subscriptions]

        ok(module, logger=logger, subscriptions=subscription_infos)
    except ModuleError as e:
        fail(module, title=e.title, **e.data, logger=logger)
    except OperationError as e:
        fail(module, title=str(e), error=e, logger=logger)
    except Exception as e:
        fail(module, title='unexpected error occurred during execution', error=e, logger=logger)


if __name__ == '__main__':
    main()
