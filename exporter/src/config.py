import os
import yaml

def load_config(path=None):
    path = path or os.environ.get(
    'CONFIG_FILE',
    'app/config/config.yaml'
    )
    with open(path, encoding='utf-8') as f:
        cfg = yaml.safe_load(f) or {}
    serial = cfg.get('smart_meter', {}).get('serial', {})
    auth = cfg.get('smart_meter', {}).get('b_route', {})
    if not serial.get('port'):
        raise ValueError('smart_meter.serial.port is required')
    if not auth.get('id') or not auth.get('password'):
        raise ValueError('smart_meter.b_route.id/password are required')
    return cfg