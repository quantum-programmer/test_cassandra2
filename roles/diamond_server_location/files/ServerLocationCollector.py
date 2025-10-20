# coding=utf-8

"""
Collect data center name where server is located
"""

import re
from subprocess import check_output
import requests
from netaddr import IPAddress, IPNetwork
import platform

import diamond.collector

class ServerLocationCollector(diamond.collector.Collector):
    def process_config(self):
        super(ServerLocationCollector, self).process_config()
        self.clusterConfigNetworkMappingUri = re.compile(self.config['clusterConfigNetworkMappingUri'])
        self.path = re.compile(self.config['path'])

    def get_default_config_help(self):
        config_help = super(ServerLocationCollector,
                            self).get_default_config_help()
        config_help.update({
            'clusterConfigNetworkMappingUri':    'Cluster config network-mapping URI',
        })
        return config_help

    def get_default_config(self):
        """
        Returns default configuration options.
        """
        config = super(ServerLocationCollector, self).get_default_config()
        config.update({
            'path': 'location',
            'clusterConfigNetworkMappingUri': 'http://clusterconfig:9000/default/datacenters/network-mapping'
        })
        return config

    def get_location(self):
        location = ''
        try:
            response = requests.get(self.config['clusterConfigNetworkMappingUri'])
            response.encoding = 'utf-8'
            for network in response.json()['network-mapping/']:
                obj = network.split(' ')
                for ip in check_output(['hostname', '--all-ip-addresses']).strip().split(' '):
                    if IPAddress(ip) in IPNetwork(obj[0]):
                        location = obj[1]
                        break
            if location == '':
                location = 'unknown'
        except Exception:
            self.log.warn('Location is not defined')
        return location.replace(' ', '')

    def collect(self):
        """
        Collect and publish server location
        """
        metrics = {}
        location = self.get_location()
        hostname = platform.node().split('.', 1)[0]
        if location != '':
            metrics[location + '.' + hostname] = 1
        else:
            self.log.warn('Location is not defined')
        
        for metric in metrics.keys():
            self.publish(metric, metrics[metric])
