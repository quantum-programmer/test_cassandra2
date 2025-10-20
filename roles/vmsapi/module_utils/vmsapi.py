import re

from time import time, sleep

from ansible.module_utils.kontur_converters import from_json, to_json
from ansible.module_utils.kontur_httpclient import HttpClient, HttpResponse
from ansible.module_utils.kontur_logger import Logger, trace_function
from ansible.module_utils.kontur_errors import Error, ErrorInfo, wrap_exception_to_operation_error


class VMsApiClient(object):
    def __init__(self, base_url: str, token: str, logger: Logger):
        self.http_client = HttpClient(
            base_url=base_url,
            base_headers={
                'Content-type': 'application/json',
                'Authorization': f'Bearer {token}'
            },
            logger=logger
        )
        self.logger = logger
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def get_configurations(self, timeout: int = 5 * 60) -> list:
        response = self.http_client.get(rel_url='/api/v1/hardware-profiles', timeout=timeout)
        self.__assert_response_code(response)
        return self.__parse_response_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def get_configuration_by_name(self, name: str, timeout: int = 5 * 60) -> dict:
        configurations = self.get_configurations(timeout)
        configuration = next(filter(lambda conf: conf['name'].lower() == name.lower(), configurations), None)
        if configuration is None:
            raise Error('target configuration not found in user scope', 
                        target_configuration=name,
                        available_configurations=configurations)
        return configuration
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def get_images(self, timeout: int = 5 * 60) -> list:
        response = self.http_client.get(rel_url='/api/v1/templates', timeout=timeout)
        self.__assert_response_code(response)
        return self.__parse_response_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def get_image_by_name(self, name: str, timeout: int = 5 * 60) -> dict:
        images = self.get_images(timeout)
        image = next(filter(lambda img: img['name'].lower() == name.lower(), images), None)
        if image is None:
            raise Error('target image not found in user scope', target_image=name, available_images=images)
        return image
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def get_subscriptions(self, timeout: int = 5 * 60) -> list:
        response = self.http_client.get(rel_url='/api/v1/clouds', timeout=timeout)
        self.__assert_response_code(response)
        return self.__parse_response_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def get_subscription_by_name(self, name: str, timeout: int = 5 * 60) -> dict:
        subscriptions = self.get_subscriptions()

        subscription = next(filter(lambda sub: sub['name'].lower() == name.lower(), subscriptions), None)
        if subscription is None:
            raise Error('target subscription not found in user scope', 
                        target_subscription=name,
                        available_subscriptions=subscriptions)
        return subscription
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def search_vm_subscription_name(self, vm_name: str, timeout: int = 5 * 60) -> dict:
        response = self.http_client.post(rel_url='/api/v1/clouds/map', data=to_json([vm_name]), timeout=timeout)
        self.__assert_response_code(response)
        json = self.__parse_response_or_die(response)
        subscription = json[0]['Cloud']
        return subscription['Name'] if subscription is not None else None
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def get_subscription_by_id(self, subscription_id: str, timeout: int = 5 * 60) -> dict:
        response = self.http_client.get(rel_url=f'/api/v1/clouds/{subscription_id}', timeout=timeout)
        if response.code == 404:
            raise Error('subscription not found', subscription_id=subscription_id, response=response)
        self.__assert_response_code(response)
        return self.__parse_response_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def get_usages(self, subscription_id: str, timeout: int = 5 * 60) -> dict:
        response = self.http_client.get(rel_url=f'/api/v1/clouds/{subscription_id}/usage', timeout=timeout)
        if response.code == 404:
            raise Error('subscription not found', subscription_id=subscription_id, response=response)
        self.__assert_response_code(response)
        return self.__parse_response_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def search_vm_by_name(self, subscription_id: str, vm_name: str, timeout: int = 5 * 60) -> dict:
        response = self.http_client.get(rel_url=f'/api/v1/clouds/{subscription_id}/vms?name={vm_name}', timeout=timeout)
        if response.code == 404:
            return None
        self.__assert_response_code(response)
        return self.__parse_response_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def search_vm_by_id(self, subscription_id: str, vm_id: str, timeout: int = 5 * 60) -> dict:
        response = self.http_client.get(rel_url=f'/api/v1/clouds/{subscription_id}/vms/{vm_id}', timeout=timeout)
        if response.code == 404:
            return None
        self.__assert_response_code(response)
        return self.__parse_response_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def get_vm_by_id(self, subscription_id: str, vm_id: str, timeout: int = 5 * 60) -> dict:
        response = self.http_client.get(rel_url=f'/api/v1/clouds/{subscription_id}/vms/{vm_id}', timeout=timeout)
        if response.code == 404:
            raise Error('VM not found', subscription_id=subscription_id, vm_id=vm_id, response=response)
        self.__assert_response_code(response)
        return self.__parse_response_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def change_vm_configuration_async(self, subscription_id: str, vm_id: str, configuration_name: str, timeout: int = 5 * 60) -> str:
        response = self.http_client.patch(
            rel_url=f'/api/v1/clouds/{subscription_id}/vms/{vm_id}',
            data=to_json({'hardwareProfile': configuration_name}),
            timeout=timeout
        )
        error_data = dict(subscription_id=subscription_id, vm_id=vm_id, configuration_name=configuration_name,
                          response=response)
        if response.code == 402:
            raise Error('not enough available resources on subscription for change VM configuration', **error_data)
        if response.code == 404:
            raise Error('VM not found', **error_data)
        if response.code == 424:
            raise Error('VM should be stopped for change VM configuration', **error_data)
        self.__assert_response_code(response)
        return self.__get_job_id_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def change_vm_configuration(self, subscription_id: str, vm_id: str, configuration_name: str, timeout: int = 30 * 60) -> None:
        job_id = self.change_vm_configuration_async(subscription_id, vm_id, configuration_name)
        self.await_job(job_id, delay=30, await_timeout=timeout)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def change_vm_network_async(
        self, subscription_id: str, vm_id: str, network_name: str, allow_reboot: bool, timeout: int = 5 * 60
    ) -> str:
        response = self.http_client.post(
            rel_url=f'/api/v1/clouds/{subscription_id}/vms/{vm_id}/setnet',
            json={"targetNetName": network_name, "allowPowerCycle": allow_reboot},
            timeout=timeout
        )
        self.__assert_response_code(response)
        return self.__get_job_id_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def change_vm_network(
        self, subscription_id: str, vm_id: str, network_name: str, allow_reboot: bool = False, timeout: int = 5 * 60
    ) -> None:
        job_id = self.change_vm_network_async(
            subscription_id=subscription_id, vm_id=vm_id, network_name=network_name, allow_reboot=allow_reboot, timeout=timeout
        )
        self.await_job(job_id, delay=10, await_timeout=timeout)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def change_vm_project_async(
        self, subscription_id: str, vm_id: str, project_name: str, timeout: int = 5 * 60
    ) -> str:
        response = self.http_client.patch(
            rel_url=f'/api/v1/clouds/{subscription_id}/VMs/{vm_id}/project',
            json={"project": project_name},
            timeout=timeout
        )
        self.__assert_response_code(response)
        return self.__get_job_id_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def change_vm_project(
        self, subscription_id: str, vm_id: str, project_name: str, timeout: int = 5 * 60
    ) -> None:
        job_id = self.change_vm_project_async(
            subscription_id=subscription_id, vm_id=vm_id, project_name=project_name, timeout=timeout
        )
        self.await_job(job_id, delay=10, await_timeout=timeout)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def change_vm_description_async(
        self, subscription_id: str, vm_id: str, vm_description: str, timeout: int = 5 * 60
    ) -> str:
        response = self.http_client.patch(
            rel_url=f'/api/v1/clouds/{subscription_id}/VMs/{vm_id}/description',
            json={"description": vm_description},
            timeout=timeout
        )
        self.__assert_response_code(response)
        return self.__get_job_id_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def change_vm_description(
        self, subscription_id: str, vm_id: str, vm_description: str, timeout: int = 5 * 60
    ) -> None:
        job_id = self.change_vm_description_async(
            subscription_id=subscription_id, vm_id=vm_id, vm_description=vm_description, timeout=timeout
        )
        self.await_job(job_id, delay=10, await_timeout=timeout)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def change_vm_nested_virtual_async(
        self, subscription_id: str, vm_id: str, nested: bool, allow_reboot: bool, timeout: int = 5 * 60
    ) -> str:
        response = self.http_client.post(
            rel_url=f'/api/v1/clouds/{subscription_id}/VMs/{vm_id}/setNestedVirt',
            json={"nestedVirtFlag": nested, "allowPowerCycle": allow_reboot},
            timeout=timeout
        )
        self.__assert_response_code(response)
        return self.__get_job_id_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def change_vm_nested_virtual(
        self, subscription_id: str, vm_id: str, nested: bool, allow_reboot: bool = False, timeout: int = 5 * 60
    ) -> None:
        job_id = self.change_vm_nested_virtual_async(
            subscription_id=subscription_id, vm_id=vm_id, nested=nested, allow_reboot=allow_reboot, timeout=timeout
        )
        self.await_job(job_id, delay=10, await_timeout=timeout)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def create_vm_async(self, subscription_id: str, vm_name: str, configuration_name: str, image_name: str, network_name: str,
                        vm_description: str = None, admin_password: str = None, ssh_key: str = None, product_key: str = None, nested_virtualization: bool = False,
                        timeout: int = 5 * 60) -> str:
        data = {
            'name': vm_name,
            'hardwareProfile': configuration_name,
            'template': image_name,
            'network': network_name,
            'password': admin_password,
            'ssh': ssh_key,
            'productKey': product_key,
            'nestedVirtualization': nested_virtualization,
            'description': vm_description
        }
        response = self.http_client.post(rel_url=f'/api/v1/clouds/{subscription_id}/vms', data=to_json(data), timeout=timeout)
        if response.code == 402:
            raise Error('not enough available resources on subscription for create VM', data=data, response=response)
        if response.code == 409:
            raise Error('VM already exists', data=data, response=response)
        self.__assert_response_code(response)
        return self.__get_job_id_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def delete_vm(self, subscription_id: str, vm_id: str, timeout: int = 30 * 60) -> None:
        job_id = self.delete_vm_async(subscription_id=subscription_id, vm_id=vm_id)
        self.await_job(job_id, delay=30, await_timeout=timeout)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def delete_vm_async(self, subscription_id: str, vm_id: str, timeout: int = 5 * 60) -> str:
        response = self.http_client.post(
            rel_url=f'/api/v1/clouds/{subscription_id}/vms/{vm_id}/delete',
            timeout=timeout
        )
        log_data = dict(subscription_id=subscription_id, vm_id=vm_id, response=response)
        if response.code == 404:
            raise Error('VM not found', **log_data)
        if response.code == 424:
            raise Error('VM cannot be deleted from the current state', **log_data)
        self.__assert_response_code(response)
        return self.__get_job_id_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def create_vm(self, subscription_id: str, vm_name: str, configuration_name: str, image_name: str, network_name: str, 
                  vm_description: str = None, admin_password: str = None, ssh_key: str = None, product_key: str = None, nested_virtualization: bool = False,
                  timeout: int = 60 * 60) -> None:
        job_id = self.create_vm_async(subscription_id=subscription_id,
                                      vm_name=vm_name,
                                      configuration_name=configuration_name,
                                      image_name=image_name,
                                      network_name=network_name,
                                      vm_description=vm_description,
                                      admin_password=admin_password,
                                      ssh_key=ssh_key,
                                      product_key=product_key,
                                      nested_virtualization=nested_virtualization)
        self.await_job(job_id, delay=30, await_timeout=timeout)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def expand_disk_async(self, subscription_id: str, vm_id: str, disk_size: int, timeout: int = 5 * 60) -> str:
        data = {
            'addstoragegb': disk_size
        }
        response = self.http_client.post(rel_url=f'/api/v1/clouds/{subscription_id}/vms/{vm_id}/expanddisk', data=to_json(data), timeout=timeout)
        if response.code == 404:
            raise Error('VM not found', vm_id=vm_id)
        self.__assert_response_code(response)
        return self.__get_job_id_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def expand_disk(self, subscription_id: str, vm_id: str, disk_size: int, timeout: int = 30 * 60) -> None:
        job_id = self.expand_disk_async(subscription_id=subscription_id, vm_id=vm_id, disk_size=disk_size)
        self.await_job(job_id, delay=15, await_timeout=timeout)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def stop_vm_async(self, subscription_id: str, vm_id: str, timeout: int = 5 * 60) -> str:
        response = self.http_client.post(
            rel_url=f'/api/v1/clouds/{subscription_id}/vms/{vm_id}/stop',
            timeout=timeout
        )
        log_data = dict(subscription_id=subscription_id, vm_id=vm_id, response=response)
        if response.code == 404:
            raise Error('VM not found', **log_data)
        if response.code == 424:
            raise Error('VM cannot be stopped from the current state', **log_data)
        self.__assert_response_code(response)
        return self.__get_job_id_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def stop_vm(self, subscription_id: str, vm_id: str, timeout: int = 30 * 60) -> None:
        job_id = self.stop_vm_async(subscription_id=subscription_id, vm_id=vm_id)
        self.await_job(job_id, delay=15, await_timeout=timeout)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def start_vm_async(self, subscription_id: str, vm_id: str, timeout: int = 5 * 60) -> str:
        response = self.http_client.post(
            rel_url=f'/api/v1/clouds/{subscription_id}/vms/{vm_id}/start',
            timeout=timeout
        )
        error_data = dict(subscription_id=subscription_id, vm_id=vm_id, response=response)
        if response.code == 404:
            raise Error('VM not found', **error_data)
        if response.code == 424:
            raise Error('VM cannot be started from the current state', **error_data)
        self.__assert_response_code(response)
        return self.__get_job_id_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def start_vm(self, subscription_id: str, vm_id: str, timeout: int = 30 * 60) -> None:
        job_id = self.start_vm_async(subscription_id=subscription_id, vm_id=vm_id)
        self.await_job(job_id, delay=15, await_timeout=timeout)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def shutdown_vm_async(self, subscription_id: str, vm_id: str, timeout: int = 5 * 60) -> str:
        response = self.http_client.post(
            rel_url=f'/api/v1/clouds/{subscription_id}/vms/{vm_id}/shutdown',
            timeout=timeout
        )
        error_data = dict(subscription_id=subscription_id, vm_id=vm_id, response=response)
        if response.code == 404:
            raise Error('VM not found', **error_data)
        if response.code == 424:
            raise Error('VM cannot be shutdowned from the current state', **error_data)
        self.__assert_response_code(response)
        return self.__get_job_id_or_die(response)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def shutdown_vm(self, subscription_id: str, vm_id: str, timeout: int = 30 * 60) -> None:
        job_id = self.shutdown_vm_async(subscription_id, vm_id)
        self.await_job(job_id, delay=15, await_timeout=timeout)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def await_job(self, job_id: str, delay: int = 30, await_timeout: int = 30 * 60, timeout: int = 5 * 60) -> None:
        job = None
        await_timeout_time = time() + await_timeout
        while time() < await_timeout_time:
            job = self.get_job(job_id, timeout)
            job_status = job.get('status', None)
            job_subject = job.get('resultName', None)
            job_raw = job.get('rawObject', None)
            job_info = dict(
                id=job_id,
                status=job_status,
                subject=job_subject,
                description=job_raw and job_raw.get('Description', None),
                startTime=job_raw and job_raw.get('StartTime', None),
                endTime=job_raw and job_raw.get('EndTime', None),
                progress=job_raw and job_raw.get('Progress', None),
                error=job_raw and job_raw.get('ExceptionInfo', None)
            )
            if job_status is None:
                raise Error('job status not found', **job_info)            
            job_status_lower = job_status.lower()
            if job_status_lower == 'running' or job_status_lower == 'queued':
                sleep(delay)
                continue
            if job_status_lower == 'completed' or job_status_lower == 'completed /w info':
                return
            raise Error('job is failed', **job_info)
        raise Error('job is not finished by timeout', timeout_sec=await_timeout, **job_info)
    
    @trace_function('logger')
    @wrap_exception_to_operation_error()
    def get_job(self, job_id: str, timeout: int = 5 * 60) -> dict:
        response = self.http_client.get(
            rel_url=f'/api/v1/jobs/{job_id}',
            timeout=timeout
        )
        if response.code == 404:
            raise Error('job not found', job_id=job_id, response=response)
        self.__assert_response_code(response)
        return self.__parse_response_or_die(response)
    
    def __assert_response_code(self, response: HttpResponse, acceptCodes: list = [200]) -> None:
        if response.code == 400 and 400 not in acceptCodes:
            raise Error('request is not valid', response=response)
        if response.code == 401 and 401 not in acceptCodes:
            raise Error('access token is not valid', response=response)
        if response.code == 405 and 405 not in acceptCodes:
            raise Error('http method is not available by url', response=response)
        if response.code not in acceptCodes:
            raise Error('response code is not successfully', response=response)
    
    def __parse_response_or_die(self, response: HttpResponse) -> dict:
        try:
            return from_json(response.body)
        except Exception as e:
            raise Error('response body is not valid json', inner_error=ErrorInfo(e), response=response)
    
    def __get_job_id_or_die(self, response: HttpResponse) -> str:
        response_json = self.__parse_response_or_die(response)
        job_id = response_json.get('jobId', None)
        if job_id is None or job_id == '':
            raise Error('response body not contains jobId', response=response)
        return job_id
