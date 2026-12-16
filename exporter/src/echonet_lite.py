
"""ECHONET Lite smart-meter reads through momonga."""
import logging

LOG = logging.getLogger(__name__)


def _read_value(name, func):
    """Read one value without stopping other acquisitions."""
    try:
        value = func()

        if value is None:
            LOG.warning("Meter value unavailable: %s (None)", name)

        return value

    except Exception:
        LOG.warning(
            "Meter value acquisition failed: %s",
            name,
            exc_info=True
        )
        return None


def read_live_values(meter):
    """Read each live value independently."""

    data = {
        'power_w': _read_value(
            'power_w',
            meter.get_instantaneous_power
        ),

        'current': _read_value(
            'current',
            meter.get_instantaneous_current
        ),

        'energy_import_kwh': _read_value(
            'energy_import_kwh',
            meter.get_measured_cumulative_energy
        ),

        'energy_export_kwh': _read_value(
            'energy_export_kwh',
            lambda: meter.get_measured_cumulative_energy(reverse=True)
        ),

        'energy_unit_kwh': _read_value(
            'energy_unit_kwh',
            meter.get_unit_for_cumulative_energy
        ),

        'fixed_import': None,
        'fixed_export': None,
    }

    # Fixed-time import energy
    value = _read_value(
        'fixed_import',
        meter.get_cumulative_energy_measured_at_fixed_time
    )

    if isinstance(value, dict):
        data['fixed_import'] = value.get('cumulative energy')

    # Fixed-time export energy
    value = _read_value(
        'fixed_export',
        lambda: meter.get_cumulative_energy_measured_at_fixed_time(
            reverse=True
        )
    )

    if isinstance(value, dict):
        data['fixed_export'] = value.get('cumulative energy')

    # Normalize current data
    if not isinstance(data['current'], dict):
        data['current'] = {}

    return data


def read_radio_values(meter):
    """Read Wi-SUN radio information independently."""

    values = {}

    for key in ('lqi', 'rssi'):
        try:
            value = getattr(meter, key, None)

            if value is not None:
                values[key] = value
            else:
                LOG.warning("Radio value unavailable: %s", key)

        except Exception:
            LOG.warning(
                "Radio value acquisition failed: %s",
                key,
                exc_info=True
            )

    return values


def read_historical_values(meter, day=0):
    """Read historical cumulative energy."""

    return meter.get_historical_cumulative_energy_1(
        day=int(day)
    )
