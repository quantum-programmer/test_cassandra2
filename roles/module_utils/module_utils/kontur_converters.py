import json
import yaml
import base64


def to_json(obj, **kwargs) -> str:
    def get_dict_inner(x):
        return getattr(x, '__dict__', str(x))
    return json.dumps(obj, default=get_dict_inner, **kwargs)


def from_json(obj, **kwargs) -> dict:
    return json.loads(obj, **kwargs)


def to_dict(obj) -> dict:
    return from_json(to_json(obj))

def to_yaml(obj, **kwargs) -> str:
    return yaml.dump(obj, **kwargs)

def to_base64(obj: str) -> str:
    obj_bytes = obj.encode('utf-8')
    base64_bytes = base64.b64encode(obj_bytes)
    base64_str = base64_bytes.decode('utf-8')
    return base64_str

def to_short_hostname(hostname: str) -> str:
    return hostname.split('.')[0]