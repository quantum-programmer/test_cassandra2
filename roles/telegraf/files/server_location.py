import requests
import platform
import socket
from netaddr import IPNetwork


def get_location(url='http://clusterconfig:9000/default/datacenters/network-mapping'):
    location = ''
    response = requests.get(url)
    response.encoding = 'utf-8'

    for network in response.json()['network-mapping/']:
        obj = network.split(' ')

        if socket.gethostbyname(socket.gethostname()) in IPNetwork(obj[0]):
            location = obj[1]
            break

    if location == '':
        location = 'unknown'

    return location.replace(' ', '')


metrics = {}
location = get_location()
hostname = platform.node().split('.', 1)[0]

if location != '':
    metrics['location.' + location + '.' + hostname] = 1
else:
    raise ValueError('Location is not defined')

for metric in metrics.keys():
    print('{} {}'.format(metric, metrics[metric]))
