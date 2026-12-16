import logging
import time

from prometheus_client import start_http_server

from config import load_config
from smart_meter import collect
import metrics

LOG = logging.getLogger('smartmeter_exporter')


def run(cfg):
    interval = max(
        5,
        int(cfg.get('collection', {}).get('interval_seconds', 30))
    )

    while True:
        started = time.monotonic()
        metrics.SCRAPES.inc()

        try:
            values = collect(cfg)

            metrics.update(values)

            metrics.UP.set(1)
            metrics.LAST_SUCCESS.set(time.time())

            LOG.info(
                'Collection succeeded: power=%s W import=%s kWh',
                values.get('power_w'),
                values.get('energy_import_kwh')
            )

        except Exception:
            metrics.UP.set(0)
            metrics.ERRORS.inc()
            LOG.exception('Smart meter collection failed')

        finally:
            metrics.DURATION.set(time.monotonic() - started)

        time.sleep(interval)


def main():
    cfg = load_config()

    logging.basicConfig(
        level=getattr(
            logging,
            cfg.get('logging', {}).get('level', 'INFO').upper(),
            logging.INFO
        ),
        format='%(asctime)s %(levelname)s %(name)s: %(message)s'
    )

    # Register only metrics enabled in config.yaml.
    capabilities = cfg.get('smart_meter', {}).get('capabilities', {})
    metrics.initialize(capabilities)

    exporter = cfg.get('exporter', {})
    host = exporter.get('host', '0.0.0.0')
    port = int(exporter.get('port', 9107))

    start_http_server(port, addr=host)

    LOG.info(
        'Metrics listening on %s:%d/metrics',
        host,
        port
    )

    run(cfg)


if __name__ == '__main__':
    main()
