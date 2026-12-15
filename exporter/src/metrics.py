"""Prometheus metric declarations and update logic."""
from prometheus_client import Gauge, Counter
POWER = Gauge('smartmeter_power_watts', 'Instantaneous active power in watts')
CURRENT = Gauge('smartmeter_current_amperes', 'Instantaneous current by phase', ['phase'])
ENERGY_IMPORT = Gauge('smartmeter_energy_import_kwh', 'Cumulative imported energy in kWh')
ENERGY_EXPORT = Gauge('smartmeter_energy_export_kwh', 'Cumulative exported energy in kWh')
ENERGY_UNIT = Gauge('smartmeter_energy_unit_kwh', 'Cumulative energy unit in kWh')
FIXED_IMPORT = Gauge('smartmeter_energy_import_fixed_kwh', 'Fixed-time imported energy in kWh')
FIXED_EXPORT = Gauge('smartmeter_energy_export_fixed_kwh', 'Fixed-time exported energy in kWh')
LQI = Gauge('smartmeter_radio_lqi', 'Wi-SUN radio link quality indicator')
RSSI = Gauge('smartmeter_radio_rssi_dbm', 'Wi-SUN received signal strength in dBm')
UP = Gauge('smartmeter_device_up', '1 if latest collection succeeded')
LAST_SUCCESS = Gauge('smartmeter_last_scrape_timestamp_seconds', 'Last successful collection timestamp')
DURATION = Gauge('smartmeter_scrape_duration_seconds', 'Latest collection duration in seconds')
ERRORS = Counter('smartmeter_scrape_errors_total', 'Total collection failures')
SCRAPES = Counter('smartmeter_scrapes_total', 'Total collection attempts')

def _set(metric, value, *labels):
    if value is None: return
    try:
        (metric.labels(*labels) if labels else metric).set(float(value))
    except (TypeError, ValueError):
        pass

def update(data):
    _set(POWER, data.get('power_w'))
    current = data.get('current') or {}
    _set(CURRENT, current.get('r phase current'), 'R')
    _set(CURRENT, current.get('t phase current'), 'T')
    _set(ENERGY_IMPORT, data.get('energy_import_kwh'))
    _set(ENERGY_EXPORT, data.get('energy_export_kwh'))
    _set(ENERGY_UNIT, data.get('energy_unit_kwh'))
    _set(FIXED_IMPORT, data.get('fixed_import'))
    _set(FIXED_EXPORT, data.get('fixed_export'))
    radio = data.get('radio') or {}
    _set(LQI, radio.get('lqi'))
    _set(RSSI, radio.get('rssi'))
