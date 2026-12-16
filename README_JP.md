# Prometheus B-route Smart Meter Exporter

[![Docker Build and Push](https://github.com/maron-gt123/prometheus-b_route-smart-meter-exporter/actions/workflows/docker-b-route-smart-meter.yml/badge.svg)](https://github.com/maron-gt123/prometheus-b_route-smart-meter-exporter/actions/workflows/docker-b-route-smart-meter.yml)

日本のスマートメーターが提供する **Bルートサービス** を利用して電力情報を取得し、Prometheus形式のメトリクスとして公開するExporterです。

ECHONET Liteプロトコルを利用してスマートメーターと通信し、瞬時電力、電流、積算電力量などの情報を取得します。

取得した情報はPrometheusからスクレイプできるため、Grafanaなどの監視・可視化システムと連携できます。

## Features

- **Bルート通信**
  - Wi-SUNを利用したスマートメーターとの通信
  - `momonga` ライブラリを利用したBルートセッション管理
  - ECHONET Liteによる計測情報の取得

- **Prometheus対応**
  - HTTP `/metrics` エンドポイントを提供
  - Prometheus形式で計測値を公開
  - 取得状態、最終取得時刻、取得処理時間などの監視メトリクス

- **取得項目の個別制御**
  - YAMLによる設定管理
  - `smart_meter.capabilities` で取得対象を個別に有効・無効化
  - スマートメーターが対応していない項目を取得対象から除外可能

- **Docker対応**
  - Dockerイメージによる実行
  - GitHub Actionsによるビルド・イメージ公開の自動化

- **Grafana連携**
  - Prometheusをデータソースとして利用可能
  - 電力・電流・積算電力量などの時系列監視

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
- Bルートサービスの利用登録が完了したスマートメーター
- Bルート認証情報
  - ID
  - Password
- Wi-SUN通信アダプター
- シリアル通信が利用可能なLinux環境
- Prometheus（メトリクスを収集する場合）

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

各モジュールの役割は以下のとおりです。

| Module | Responsibility |
|---|---|
| `main.py` | アプリケーション起動、定期的なデータ取得処理 |
| `config.py` | YAML設定の読み込みと管理 |
| `b_route.py` | Bルートセッションおよび通信管理 |
| `echonet_lite.py` | ECHONET Liteによるデータ取得 |
| `smart_meter.py` | スマートメーター情報の取得処理 |
| `metrics.py` | Prometheusメトリクスの定義と更新 |

※ 実際の配置はDockerビルド構成に合わせてください。

## Configuration

本Exporterでは、`config.yaml` を設定管理の唯一の情報源として使用します。

通信設定、Bルート認証情報、取得対象の制御、Exporterの動作設定をYAMLで管理します。

### Configuration Example

```yaml
exporter:
  host: "0.0.0.0"
  port: 9107
  interval: 30

smart_meter:
  serial:
    # Wi-SUNアダプターのシリアルデバイス
    port: "/dev/ttyUSB0"
    baudrate: 115200

  b_route:
    # Bルート認証情報
    id: "YOUR_B_ROUTE_ID"
    password: "YOUR_B_ROUTE_PASSWORD"

  capabilities:
    # 瞬時電力
    power_w: true

    # 瞬時電流
    current: true

    # 積算電力量（正方向）
    energy_import_kwh: true

    # 積算電力量単位
    energy_unit_kwh: true

    # 定時積算電力量（正方向）
    fixed_import: true

    # その他の取得項目は対応状況に応じて設定
```

※ 上記は設定項目の説明用サンプルです。実際のキー名、シリアル通信パラメーター、認証情報の形式は、リポジトリ内の `config.yaml` および設定実装を正としてください。

### Capabilities

`smart_meter.capabilities` では、スマートメーターから取得する計測項目を個別に制御できます。

| Value | Description |
|---|---|
| `true` | 対象項目の取得を有効化 |
| `false` | 対象項目の取得を無効化 |

スマートメーターの機種や契約・設置環境によって、取得できる情報は異なります。

例えば、太陽光発電設備を利用していない環境では、逆方向の積算電力量など、利用環境によって不要となる情報があります。

取得できない項目を一律にエラーとして扱うのではなく、設定によって取得対象から除外できる設計としています。

**重要:** `capabilities` は、スマートメーターの対応状況に合わせて設定してください。無効化した項目は取得対象になりません。

## Metrics

ExporterはHTTP `/metrics` エンドポイントでPrometheus形式のメトリクスを公開します。

### Electrical Measurements

| Metric | Description | Unit |
|---|---|---|
| `smartmeter_power_watts` | 瞬時電力 | W |
| `smartmeter_current_amperes` | 瞬時電流 | A |
| `smartmeter_energy_import_kwh` | 積算電力量（正方向） | kWh |
| `smartmeter_energy_export_kwh` | 積算電力量（逆方向） | kWh |
| `smartmeter_energy_unit_kwh` | 積算電力量の計量単位 | kWh |
| `smartmeter_fixed_import_kwh` | 定時積算電力量（正方向） | kWh |
| `smartmeter_fixed_export_kwh` | 定時積算電力量（逆方向） | kWh |

### Communication Measurements

| Metric | Description |
|---|---|
| `smartmeter_radio_lqi` | Wi-SUN通信のLQI |
| `smartmeter_radio_rssi` | Wi-SUN通信のRSSI |

### Exporter Status

| Metric | Description |
|---|---|
| `smartmeter_device_up` | データ取得処理の成功状態 |
| `smartmeter_last_scrape_timestamp_seconds` | 最後に成功した取得時刻 |
| `smartmeter_scrape_duration_seconds` | データ取得処理時間 |
| `smartmeter_scrapes_total` | データ取得処理の実行回数 |
| `smartmeter_scrape_errors_total` | データ取得処理のエラー回数 |

### Current Measurement

瞬時電流は相ごとにラベルを付けて公開します。

```promql
smartmeter_current_amperes{phase="R"}
smartmeter_current_amperes{phase="T"}
```

### Device Status

`smartmeter_device_up` はデータ取得処理の成功状態を表します。

- `1`: データ取得処理が正常に完了
- `0`: データ取得処理が失敗

なお、個別の任意項目が取得できない場合でも、必須項目の取得が成功していれば `1` となる場合があります。

### Optional Metrics

取得対象として設定されていない項目や、スマートメーターから値が取得できない任意項目は、メトリクスとして公開されない場合があります。

そのため、Prometheus上で常にすべてのメトリクスが存在することを前提としないでください。

## Running

### Python Environment

Python環境で直接実行する場合は、依存ライブラリをインストールします。

```bash
pip install -r requirements.txt
```

設定ファイルを配置したうえでExporterを起動します。

```bash
python app/main.py
```

起動後、デフォルトでは以下のURLでメトリクスを確認できます。

```text
http://localhost:9107/metrics
```

確認例:

```bash
curl http://localhost:9107/metrics
```

### Docker

Dockerイメージをビルドします。

```bash
docker build -t prometheus-b-route-smart-meter-exporter .
```

実行例:

```bash
docker run -d \
  --name b-route-smart-meter-exporter \
  --restart unless-stopped \
  --device=/dev/ttyUSB0:/dev/ttyUSB0 \
  -p 9107:9107 \
  -v ./config.yaml:/app/config/config.yaml:ro \
  prometheus-b-route-smart-meter-exporter
```

シリアルデバイスのパスやコンテナ内の設定ファイルパスは、実際のDockerfileおよび実行環境に合わせてください。

## Prometheus Configuration

Prometheusのスクレイプ設定例です。

```yaml
scrape_configs:
  - job_name: "b-route-smart-meter"
    scrape_interval: 60s

    static_configs:
      - targets:
          - "b-route-smart-meter-exporter:9107"
```

Exporter内部の取得間隔とPrometheusのスクレイプ間隔は独立しています。

Exporter側で取得した値をPrometheusが定期的にスクレイプする構成です。

## Grafana

GrafanaではPrometheusをデータソースとして登録し、以下のような情報を可視化できます。

- 瞬時電力の推移
- R相・T相の瞬時電流
- 積算電力量の推移
- Wi-SUN通信状態
- データ取得成功状態
- 最終取得時刻
- データ取得処理時間
- 取得エラー回数

### Query Examples

瞬時電力:

```promql
smartmeter_power_watts
```

瞬時電流:

```promql
smartmeter_current_amperes
```

積算電力量:

```promql
smartmeter_energy_import_kwh
```

瞬時電力の5分間平均:

```promql
avg_over_time(smartmeter_power_watts[5m])
```

Exporterの取得エラー:

```promql
rate(smartmeter_scrape_errors_total[5m])
```

## Data Collection Behavior

本Exporterでは、スマートメーターとの通信およびデータ取得処理を一定間隔で実行します。

- デフォルトの取得間隔は30秒です。
- 設定可能な最小取得間隔は5秒です。
- デフォルトのHTTP待受ポートは9107です。
- データ取得処理の開始時に取得状態を失敗状態に設定します。
- データ取得が正常に完了すると成功状態に更新します。
- 取得処理で例外が発生した場合はエラーカウンターを増加させ、ログに記録します。

任意項目については、取得対象の設定やスマートメーター側の対応状況に応じて取得します。

## Security

Bルート認証情報は重要な情報です。

以下の点に注意してください。

- `config.yaml` に含まれるBルートIDとPasswordをGitリポジトリに公開しないでください。
- 認証情報を含む設定ファイルは適切なアクセス権限で管理してください。
- Docker環境では設定ファイルを外部からマウントする運用を推奨します。
- シリアルデバイスへのアクセス権限は必要最小限にしてください。

## License

License information will be added separately.