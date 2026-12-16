import os
import yaml

CAPABILITY_NAMES = (
    'current',
    'energy_import_kwh',
    'energy_unit_kwh',
    'fixed_import',
    'power_w',
    'energy_export_kwh',
    'fixed_export',
    'lqi',
    'rssi',
)


def load_config(path=None):
    path = path or os.environ.get(
        'CONFIG_FILE',
        'app/config/config.yaml'
    )
    with open(path, encoding='utf-8') as f:
        cfg = yaml.safe_load(f) or {}

    smart_meter = cfg.get('smart_meter', {})
    serial = smart_meter.get('serial', {})
    auth = smart_meter.get('b_route', {})
    capabilities = smart_meter.get('capabilities')

    if not serial.get('port'):
        raise ValueError('smart_meter.serial.port is required')
    if not auth.get('id') or not auth.get('password'):
        raise ValueError('smart_meter.b_route.id/password are required')
    if not isinstance(capabilities, dict):
        raise ValueError('smart_meter.capabilities must be a mapping')

    missing = [name for name in CAPABILITY_NAMES if name not in capabilities]
    if missing:
        raise ValueError(
            'Missing smart_meter.capabilities entries: ' + ', '.join(missing)
        )

    invalid = [
        name for name in CAPABILITY_NAMES
        if not isinstance(capabilities[name], bool)
    ]
    if invalid:
        raise ValueError(
            'Capability values must be true or false: ' + ', '.join(invalid)
        )

    return cfg
