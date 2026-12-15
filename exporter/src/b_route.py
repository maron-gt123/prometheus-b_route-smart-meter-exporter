"""RL7023 Stick-D/IPS B-route session wrapper using momonga."""
import momonga

class BRouteSession:
    def __init__(self, config):
        self.config = config
        self.context = None
        self.meter = None

    def __enter__(self):
        serial_cfg = self.config['smart_meter']['serial']
        auth = self.config['smart_meter']['b_route']
        self.context = momonga.Momonga(
            auth['id'], auth['password'],
            serial_cfg.get('port', '/dev/ttyUSB_power'),
            baudrate=int(serial_cfg.get('baudrate', 115200)),
        )
        self.meter = self.context.__enter__()
        return self

    def __exit__(self, exc_type, exc, tb):
        return self.context.__exit__(exc_type, exc, tb)

    def read(self):
        if self.meter is None:
            raise RuntimeError('B-route session is not connected')
        return self.meter
