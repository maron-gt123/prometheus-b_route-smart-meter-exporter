# Prometheus B-route Smart Meter Exporter

[![Docker Build and Push](https://github.com/maron-gt123/prometheus-b_route-smart-meter-exporter/actions/workflows/docker-b-route-smart-meter.yml/badge.svg)](https://github.com/maron-gt123/prometheus-b_route-smart-meter-exporter/actions/workflows/docker-b-route-smart-meter.yml)

A Prometheus exporter that collects electricity consumption data from Japanese smart meters through the **B-route service** and exposes the data as Prometheus metrics.

The exporter communicates with smart meters using the ECHONET Lite protocol to retrieve information such as instantaneous power, current, and cumulative energy consumption.

The collected data is exposed through an HTTP endpoint that Prometheus can scrape, making it possible to monitor and visualize electricity usage with Grafana and other monitoring systems.

## Features

- **B-route Communication**
  - Communicates with smart meters over Wi-SUN.
  - Uses the `momonga` library to manage B-route sessions.
  - Retrieves measurement data using the ECHONET Lite protocol.

- **Prometheus Integration**
  - Provides an HTTP `/metrics` endpoint.
  - Exposes measurement data in Prometheus format.
  - Provides monitoring metrics such as collection status, last successful collection time, and collection duration.

- **Individual Measurement Control**
  - YAML-based configuration management.
  - Individually enables or disables measurement items through `smart_meter.capabilities`.
  - Allows unsupported measurement items to be excluded from collection.

- **Docker Support**
  - Runs as a Docker image.
  - Automates Docker image builds and publishing through GitHub Actions.

- **Grafana Integration**
  - Uses Prometheus as a data source.
  - Enables time-series monitoring of power, current, and cumulative energy consumption.

## Architecture

```text
┌──────────────────────────────┐
│       Smart Meter            │
│                              │
│       B-route Service        │
└──────────────┬───────────────┘
               │
               │ Wi-SUN
               │
┌──────────────▼───────────────┐
│       Wi-SUN Adapter         │
│                              │
│       RL7023 Stick-D         │
└──────────────┬───────────────┘
               │
               │ Serial Communication
               │
┌──────────────▼───────────────┐
│    B-route Smart Meter       │
│          Exporter            │
│                              │
│  ┌────────────────────────┐  │
│  │      momonga           │  │
│  │                        │  │
│  │   B-route Session      │  │
│  └────────────────────────┘  │
│                              │
│  ┌────────────────────────┐  │
│  │      ECHONET Lite      │  │
│  │                        │  │
│  │   Meter Data Reading   │  │
│  └────────────────────────┘  │
│                              │
│  ┌────────────────────────┐  │
│  │   Prometheus Metrics   │  │
│  │                        │  │
│  │      /metrics          │  │
│  └────────────────────────┘  │
└──────────────┬───────────────┘
               │
               │ HTTP :9107
               │
┌──────────────▼───────────────┐
│         Prometheus           │
│                              │
│       Metrics Scraping       │
└──────────────┬───────────────┘
               │
               │
┌──────────────▼───────────────┐
│           Grafana            │
│                              │
│       Visualization          │
└──────────────────────────────┘
```

## Requirements

- Python 3
- A smart meter with B-route service registration completed.
- B-route authentication credentials:
  - ID
  - Password
- Wi-SUN communication adapter.
- Linux environment with serial communication support.
- Prometheus (if metric collection is required).

## Project Structure

```text
exporter/
├── Dockerfile
├── requirements.txt
├── src/
│   └── ...
└── app/
    ├── main.py
    ├── config.py
    ├── b_route.py
    ├── echonet_lite.py
    ├── smart_meter.py
    └── metrics.py

app/
└── config/
    └── config.yaml
```

The responsibilities of each module are as follows.

| Module | Responsibility |
|---|---|
| `main.py` | Application startup and periodic data collection |
| `config.py` | YAML configuration loading and management |
| `b_route.py` | B-route session and communication management |
| `echonet_lite.py` | Data retrieval using ECHONET Lite |
| `smart_meter.py` | Smart meter data collection |
| `metrics.py` | Prometheus metric definitions and updates |

*Note: The actual directory structure should match the Docker build configuration.*

## Configuration

This exporter uses `config.yaml` as the single source of truth for configuration management.

Communication settings, B-route authentication credentials, measurement collection options, and exporter runtime settings are managed through YAML.

### Configuration Example

```yaml
exporter:
  host: "0.0.0.0"
  port: 9107
  interval: 30

smart_meter:
  serial:
    # Serial device for the Wi-SUN adapter
    port: "/dev/ttyUSB0"
    baudrate: 115200

  b_route:
    # B-route authentication credentials
    id: "YOUR_B_ROUTE_ID"
    password: "YOUR_B_ROUTE_PASSWORD"

  capabilities:
    # Instantaneous power
    power_w: true

    # Instantaneous current
    current: true

    # Cumulative energy consumption (forward direction)
    energy_import_kwh: true

    # Cumulative energy measurement unit
    energy_unit_kwh: true

    # Fixed-interval cumulative energy consumption (forward direction)
    fixed_import: true

    # Configure other measurement items according to device support
```

*Note: This is an illustrative configuration example. The actual configuration keys, serial communication parameters, and credential format should follow the `config.yaml` and configuration implementation in this repository.*

### Capabilities

The `smart_meter.capabilities` section allows individual control over which measurement items are collected from the smart meter.

| Value | Description |
|---|---|
| `true` | Enables collection of the corresponding measurement item. |
| `false` | Disables collection of the corresponding measurement item. |

Available measurement items vary depending on the smart meter model, service configuration, and installation environment.

For example, in environments without solar power generation equipment, certain measurements, such as reverse-direction cumulative energy consumption, may be unnecessary.

Rather than treating every unavailable measurement as an error, this exporter allows users to exclude unnecessary or unsupported measurement items through configuration.

**Important:** Configure `capabilities` according to the measurement items supported by your smart meter. Disabled items are excluded from collection.

## Metrics

The exporter exposes Prometheus metrics through the HTTP `/metrics` endpoint.

### Electrical Measurements

| Metric | Description | Unit |
|---|---|---|
| `smartmeter_power_watts` | Instantaneous power | W |
| `smartmeter_current_amperes` | Instantaneous current | A |
| `smartmeter_energy_import_kwh` | Cumulative energy consumption (forward direction) | kWh |
| `smartmeter_energy_export_kwh` | Cumulative energy consumption (reverse direction) | kWh |
| `smartmeter_energy_unit_kwh` | Cumulative energy measurement unit | kWh |
| `smartmeter_fixed_import_kwh` | Fixed-interval cumulative energy consumption (forward direction) | kWh |
| `smartmeter_fixed_export_kwh` | Fixed-interval cumulative energy consumption (reverse direction) | kWh |

### Communication Measurements

| Metric | Description |
|---|---|
| `smartmeter_radio_lqi` | Wi-SUN communication LQI |
| `smartmeter_radio_rssi` | Wi-SUN communication RSSI |

### Exporter Status

| Metric | Description |
|---|---|
| `smartmeter_device_up` | Data collection status |
| `smartmeter_last_scrape_timestamp_seconds` | Timestamp of the last successful collection |
| `smartmeter_scrape_duration_seconds` | Data collection duration |
| `smartmeter_scrapes_total` | Total number of data collection attempts |
| `smartmeter_scrape_errors_total` | Total number of data collection errors |

### Current Measurement

Instantaneous current is exposed with a label identifying each phase.

```promql
smartmeter_current_amperes{phase="R"}
smartmeter_current_amperes{phase="T"}
```

### Device Status

`smartmeter_device_up` represents the success status of the data collection process.

- `1`: Data collection completed successfully.
- `0`: Data collection failed.

An unavailable optional measurement does not necessarily cause the entire collection process to fail. If the required measurements are collected successfully, the status may remain `1`.

### Optional Metrics

Measurement items that are not enabled in the configuration, or values that cannot be retrieved from the smart meter, may not be exposed as metrics.

Therefore, do not assume that all metrics will always be present in Prometheus.

## Running

### Python Environment

To run the exporter directly in a Python environment, install the required dependencies.

```bash
pip install -r requirements.txt
```

After placing the configuration file in the appropriate location, start the exporter.

```bash
python app/main.py
```

Once started, metrics can be accessed at the following default URL:

```text
http://localhost:9107/metrics
```

Example:

```bash
curl http://localhost:9107/metrics
```

### Docker

Build the Docker image.

```bash
docker build -t prometheus-b-route-smart-meter-exporter .
```

Example:

```bash
docker run -d \
  --name b-route-smart-meter-exporter \
  --restart unless-stopped \
  --device=/dev/ttyUSB0:/dev/ttyUSB0 \
  -p 9107:9107 \
  -v ./config.yaml:/app/config/config.yaml:ro \
  prometheus-b-route-smart-meter-exporter
```

Adjust the serial device path and configuration file mount path according to your actual Dockerfile and runtime environment.

## Prometheus Configuration

The following is an example Prometheus scrape configuration.

```yaml
scrape_configs:
  - job_name: "b-route-smart-meter"
    scrape_interval: 60s

    static_configs:
      - targets:
          - "b-route-smart-meter-exporter:9107"
```

The exporter's internal data collection interval and Prometheus scrape interval are independent.

The exporter periodically retrieves data from the smart meter, and Prometheus periodically scrapes the collected metrics.

## Grafana

By registering Prometheus as a data source in Grafana, you can visualize and monitor the following information:

- Instantaneous power consumption over time.
- Instantaneous current for R and T phases.
- Cumulative energy consumption.
- Wi-SUN communication status.
- Data collection status.
- Last successful collection time.
- Data collection duration.
- Data collection error count.

### Query Examples

Instantaneous power:

```promql
smartmeter_power_watts
```

Instantaneous current:

```promql
smartmeter_current_amperes
```

Cumulative energy consumption:

```promql
smartmeter_energy_import_kwh
```

Five-minute average instantaneous power:

```promql
avg_over_time(smartmeter_power_watts[5m])
```

Data collection error rate:

```promql
rate(smartmeter_scrape_errors_total[5m])
```

## Data Collection Behavior

The exporter periodically communicates with the smart meter and retrieves measurement data at a configured interval.

- The default data collection interval is 30 seconds.
- The minimum configurable collection interval is 5 seconds.
- The default HTTP listening port is 9107.
- The collection status is initially set to a failure state when a collection cycle starts.
- The status is updated to success when data collection completes successfully.
- If an exception occurs during collection, the error counter is incremented and the exception is recorded in the application logs.

Optional measurement items are collected according to the configured capabilities and the smart meter's supported functionality.

## Security

B-route authentication credentials are sensitive information.

Please observe the following security practices:

- Never commit `config.yaml` containing B-route IDs or passwords to a public Git repository.
- Store configuration files containing authentication credentials with appropriate access permissions.
- When running in Docker, mounting the configuration file externally is recommended.
- Grant only the minimum permissions required to access the serial device.

## License

License information will be added separately.