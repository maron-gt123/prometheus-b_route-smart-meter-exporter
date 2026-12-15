"""Coordinates B-route session and ECHONET Lite acquisition."""
from b_route import BRouteSession
from echonet_lite import read_live_values, read_radio_values, read_historical_values

def collect(config):
    with BRouteSession(config) as session:
        meter = session.read()
        result = read_live_values(meter)
        result['radio'] = read_radio_values(meter)
        options = config.get('collection', {})
        if options.get('historical_energy_1', False):
            result['historical_energy_1'] = read_historical_values(
                meter, options.get('historical_day', 0))
        return result
