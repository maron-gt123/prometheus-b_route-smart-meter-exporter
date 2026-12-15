"""ECHONET Lite smart-meter reads through momonga."""
import logging
LOG = logging.getLogger(__name__)

def read_live_values(meter):
    data = {
        'power_w': meter.get_instantaneous_power(),
        'current': meter.get_instantaneous_current() or {},
        'energy_import_kwh': meter.get_measured_cumulative_energy(),
        'energy_export_kwh': meter.get_measured_cumulative_energy(reverse=True),
        'energy_unit_kwh': None, 'fixed_import': None, 'fixed_export': None,
    }
    try:
        data['energy_unit_kwh'] = meter.get_unit_for_cumulative_energy()
    except Exception:
        LOG.info('Cumulative energy unit unavailable')
    try:
        value = meter.get_cumulative_energy_measured_at_fixed_time()
        if isinstance(value, dict):
            data['fixed_import'] = value.get('cumulative energy')
    except Exception:
        LOG.info('Fixed-time import energy unavailable')
    try:
        value = meter.get_cumulative_energy_measured_at_fixed_time(reverse=True)
        if isinstance(value, dict):
            data['fixed_export'] = value.get('cumulative energy')
    except Exception:
        LOG.info('Fixed-time export energy unavailable')
    return data

def read_radio_values(meter):
    values = {}
    for key in ('lqi', 'rssi'):
        try:
            value = getattr(meter, key, None)
            if value is not None:
                values[key] = value
        except Exception:
            LOG.debug('Radio value %s unavailable', key, exc_info=True)
    return values

def read_historical_values(meter, day=0):
    return meter.get_historical_cumulative_energy_1(day=int(day))
