"""Coordinates B-route session and data acquisition."""
import logging

from b_route import BRouteSession
from echonet_lite import read_live_values, read_historical_values

LOG = logging.getLogger(__name__)


def collect(config):
    """Collect one sample using smart_meter.capabilities from config.yaml."""
    smart_meter_cfg = config.get('smart_meter', {})
    capabilities = smart_meter_cfg.get('capabilities', {})

    with BRouteSession(config) as session:
        meter = session.read()
        result = read_live_values(meter, capabilities)

        options = config.get('collection', {})
        if options.get('historical_energy_1', False):
            try:
                result['historical_energy_1'] = read_historical_values(
                    meter, options.get('historical_day', 0))
            except Exception as exc:
                LOG.warning('Historical energy acquisition failed: %s', exc)
        return result
