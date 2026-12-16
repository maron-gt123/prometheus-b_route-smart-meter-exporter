"""ECHONET Lite smart-meter reads through momonga.

Only properties explicitly enabled in smart_meter.capabilities are requested.
"""
import logging

try:
    from momonga.momonga_exception import MomongaResponseNotPossible
except ImportError:  # Keep module importable for tests and alternate versions.
    MomongaResponseNotPossible = ()

LOG = logging.getLogger(__name__)


def _read_value(name, func):
    """Read one configured property and keep optional failures non-fatal."""
    try:
        value = func()
        if value is None:
            LOG.warning('Meter value unavailable: %s (empty response)', name)
            return None
        return value
    except Exception as exc:
        if MomongaResponseNotPossible and isinstance(exc, MomongaResponseNotPossible):
            LOG.warning('Configured meter property is not executable (GET_SNA): %s', name)
            return None
        LOG.warning('Meter value acquisition failed: %s (%s)', name, exc)
        return None


def _property_readers(meter):
    """Registry of supported ECHONET Lite measurement readers."""
    return {
        'power_w': meter.get_instantaneous_power,
        'current': meter.get_instantaneous_current,
        'energy_import_kwh': meter.get_measured_cumulative_energy,
        'energy_export_kwh': lambda: meter.get_measured_cumulative_energy(reverse=True),
        'energy_unit_kwh': meter.get_unit_for_cumulative_energy,
        'fixed_import': meter.get_cumulative_energy_measured_at_fixed_time,
        'fixed_export': lambda: meter.get_cumulative_energy_measured_at_fixed_time(reverse=True),
    }


def _normalize_value(name, value):
    if name in ('fixed_import', 'fixed_export'):
        if not isinstance(value, dict):
            return None
        return value.get('cumulative energy')
    if name == 'current' and not isinstance(value, dict):
        return {}
    return value


def read_live_values(meter, capabilities):
    """Read only properties whose config.yaml capability is exactly true."""
    data = {'current': {}, 'radio': {}}

    for name, reader in _property_readers(meter).items():
        if capabilities.get(name) is not True:
            continue
        value = _normalize_value(name, _read_value(name, reader))
        data[name] = value

    # LQI/RSSI are adapter attributes, not ECHONET Lite GET properties.
    for name in ('lqi', 'rssi'):
        if capabilities.get(name) is not True:
            continue
        try:
            value = getattr(meter, name, None)
            if value is not None:
                data['radio'][name] = value
            else:
                LOG.warning('Configured radio metric is unavailable: %s', name)
        except Exception as exc:
            LOG.warning('Radio metric acquisition failed: %s (%s)', name, exc)

    return data


def read_historical_values(meter, day=0):
    """Read historical cumulative energy (optional legacy feature)."""
    return meter.get_historical_cumulative_energy_1(day=int(day))
