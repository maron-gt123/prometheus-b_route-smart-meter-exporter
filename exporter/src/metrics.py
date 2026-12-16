"""Prometheus metric declarations and update logic."""

import logging
from prometheus_client import Gauge, Counter

LOG = logging.getLogger(__name__)

# Measurement metrics are registered according to capabilities.
POWER = None
CURRENT = None
ENERGY_IMPORT = None
ENERGY_EXPORT = None
ENERGY_UNIT = None
FIXED_IMPORT = None
FIXED_EXPORT = None
LQI = None
RSSI = None

MEASUREMENT_METRICS = ()


# Exporter status metrics are always available.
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


def initialize(capabilities):
    """Register only measurement metrics enabled in config.yaml."""
    global POWER, CURRENT
    global ENERGY_IMPORT, ENERGY_EXPORT, ENERGY_UNIT
    global FIXED_IMPORT, FIXED_EXPORT
    global LQI, RSSI, MEASUREMENT_METRICS

    definitions = {
        'power_w': (
            'POWER',
            lambda: Gauge(
                'smartmeter_power_watts',
                'Instantaneous active power in watts'
            )
        ),
        'current': (
            'CURRENT',
            lambda: Gauge(
                'smartmeter_current_amperes',
                'Instantaneous current by phase',
                ['phase']
            )
        ),
        'energy_import_kwh': (
            'ENERGY_IMPORT',
            lambda: Gauge(
                'smartmeter_energy_import_kwh',
                'Cumulative imported energy in kWh'
            )
        ),
        'energy_export_kwh': (
            'ENERGY_EXPORT',
            lambda: Gauge(
                'smartmeter_energy_export_kwh',
                'Cumulative exported energy in kWh'
            )
        ),
        'energy_unit_kwh': (
            'ENERGY_UNIT',
            lambda: Gauge(
                'smartmeter_energy_unit_kwh',
                'Cumulative energy unit in kWh'
            )
        ),
        'fixed_import': (
            'FIXED_IMPORT',
            lambda: Gauge(
                'smartmeter_energy_import_fixed_kwh',
                'Fixed-time imported energy in kWh'
            )
        ),
        'fixed_export': (
            'FIXED_EXPORT',
            lambda: Gauge(
                'smartmeter_energy_export_fixed_kwh',
                'Fixed-time exported energy in kWh'
            )
        ),
        'lqi': (
            'LQI',
            lambda: Gauge(
                'smartmeter_radio_lqi',
                'Wi-SUN radio link quality indicator'
            )
        ),
        'rssi': (
            'RSSI',
            lambda: Gauge(
                'smartmeter_radio_rssi_dbm',
                'Wi-SUN received signal strength in dBm'
            )
        ),
    }

    registered = []

    for capability, (variable, factory) in definitions.items():
        if capabilities.get(capability) is True:
            metric = factory()
            globals()[variable] = metric
            registered.append(metric)
        else:
            globals()[variable] = None

    MEASUREMENT_METRICS = tuple(registered)

    LOG.info(
        'Prometheus measurement metrics initialized: enabled=%s',
        [
            name for name in definitions
            if capabilities.get(name) is True
        ]
    )


def clear_values():
    """Remove previous measurement samples."""
    for metric in MEASUREMENT_METRICS:
        metric.clear()


def _set(metric, value, *labels):
    """Set a metric only when a valid value exists."""
    if metric is None or value is None:
        return

    try:
        target = metric.labels(*labels) if labels else metric
        target.set(float(value))
    except (TypeError, ValueError):
        LOG.warning(
            'Invalid metric value: %s value=%r labels=%s',
            metric,
            value,
            labels
        )


def update(data):
    """Publish only enabled and successfully acquired values."""
    clear_values()

    _set(POWER, data.get('power_w'))

    current = data.get('current') or {}
    if isinstance(current, dict):
        _set(CURRENT, current.get('r phase current'), 'R')
        _set(CURRENT, current.get('t phase current'), 'T')

    _set(ENERGY_IMPORT, data.get('energy_import_kwh'))
    _set(ENERGY_EXPORT, data.get('energy_export_kwh'))
    _set(ENERGY_UNIT, data.get('energy_unit_kwh'))

    _set(FIXED_IMPORT, data.get('fixed_import'))
    _set(FIXED_EXPORT, data.get('fixed_export'))

    radio = data.get('radio') or {}
    if isinstance(radio, dict):
        _set(LQI, radio.get('lqi'))
        _set(RSSI, radio.get('rssi'))
