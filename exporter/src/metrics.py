
"""Prometheus metric declarations and update logic."""

import logging
from prometheus_client import Gauge, Counter

LOG = logging.getLogger(__name__)

# Measurement metrics
POWER = Gauge(
    'smartmeter_power_watts',
    'Instantaneous active power in watts'
)

CURRENT = Gauge(
    'smartmeter_current_amperes',
    'Instantaneous current by phase',
    ['phase']
)

ENERGY_IMPORT = Gauge(
    'smartmeter_energy_import_kwh',
    'Cumulative imported energy in kWh'
)

ENERGY_EXPORT = Gauge(
    'smartmeter_energy_export_kwh',
    'Cumulative exported energy in kWh'
)

ENERGY_UNIT = Gauge(
    'smartmeter_energy_unit_kwh',
    'Cumulative energy unit in kWh'
)

FIXED_IMPORT = Gauge(
    'smartmeter_energy_import_fixed_kwh',
    'Fixed-time imported energy in kWh'
)

FIXED_EXPORT = Gauge(
    'smartmeter_energy_export_fixed_kwh',
    'Fixed-time exported energy in kWh'
)

LQI = Gauge(
    'smartmeter_radio_lqi',
    'Wi-SUN radio link quality indicator'
)

RSSI = Gauge(
    'smartmeter_radio_rssi_dbm',
    'Wi-SUN received signal strength in dBm'
)

# Exporter status metrics
UP = Gauge(
    'smartmeter_device_up',
    '1 if latest collection succeeded'
)

LAST_SUCCESS = Gauge(
    'smartmeter_last_scrape_timestamp_seconds',
    'Last successful collection timestamp'
)

DURATION = Gauge(
    'smartmeter_scrape_duration_seconds',
    'Latest collection duration in seconds'
)

ERRORS = Counter(
    'smartmeter_scrape_errors_total',
    'Total collection failures'
)

SCRAPES = Counter(
    'smartmeter_scrapes_total',
    'Total collection attempts'
)


# All measurement metrics
MEASUREMENT_METRICS = (
    POWER,
    CURRENT,
    ENERGY_IMPORT,
    ENERGY_EXPORT,
    ENERGY_UNIT,
    FIXED_IMPORT,
    FIXED_EXPORT,
    LQI,
    RSSI,
)


def clear_values():
    """Remove all previously collected measurement values."""

    for metric in MEASUREMENT_METRICS:
        metric.clear()


def _set(metric, value, *labels):
    """Set a metric only when a valid value exists."""

    if value is None:
        return

    try:
        target = metric.labels(*labels) if labels else metric
        target.set(float(value))

    except (TypeError, ValueError):
        LOG.warning(
            "Invalid metric value: %s value=%r labels=%s",
            metric,
            value,
            labels
        )


def update(data):
    """
    Update metrics with the latest collection.

    Previous measurement values are removed first.
    Only successfully acquired values are published.
    """

    clear_values()

    # Instantaneous power
    _set(POWER, data.get('power_w'))

    # Instantaneous current
    current = data.get('current') or {}

    if isinstance(current, dict):
        _set(CURRENT, current.get('r phase current'), 'R')
        _set(CURRENT, current.get('t phase current'), 'T')

    # Cumulative energy
    _set(ENERGY_IMPORT, data.get('energy_import_kwh'))
    _set(ENERGY_EXPORT, data.get('energy_export_kwh'))
    _set(ENERGY_UNIT, data.get('energy_unit_kwh'))

    # Fixed-time cumulative energy
    _set(FIXED_IMPORT, data.get('fixed_import'))
    _set(FIXED_EXPORT, data.get('fixed_export'))

    # Radio information
    radio = data.get('radio') or {}

    if isinstance(radio, dict):
        _set(LQI, radio.get('lqi'))
        _set(RSSI, radio.get('rssi'))
