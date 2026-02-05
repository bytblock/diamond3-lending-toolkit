# Diamond 3 Lending Toolkit - Deployment Guide

This guide covers deploying and running the Diamond 3 Lending Toolkit in production environments.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Environment Setup](#environment-setup)
3. [Python Deployment](#python-deployment)
4. [Rust Deployment](#rust-deployment)
5. [Security Hardening](#security-hardening)
6. [Monitoring Setup](#monitoring-setup)
7. [Maintenance](#maintenance)

---

## Prerequisites

### System Requirements

**Minimum:**
- 2 CPU cores
- 2GB RAM
- 10GB storage
- Stable internet connection

**Recommended (for bots):**
- 4+ CPU cores
- 8GB+ RAM
- SSD storage
- Low-latency RPC endpoint (<50ms)

### Software Requirements

**Python Deployment:**
- Python 3.8 or higher
- pip 20.0+
- virtualenv (recommended)

**Rust Deployment:**
- Rust 1.70 or higher
- Cargo

**Optional:**
- Docker (for containerized deployment)
- systemd (for service management)
- Nginx (for webhook endpoints)

---

## Environment Setup

### 1. Clone/Copy the Project

```bash
# If using git
git clone <repository-url>
cd diamond3-lending-toolkit

# If copying files
cp -r diamond3-lending-toolkit /opt/diamond3-toolkit
cd /opt/diamond3-toolkit
```

### 2. Configure Environment Variables

```bash
# Python
cd python
cp .env.example .env
nano .env

# Rust
cd rust
cp .env.example .env
nano .env
```

### 3. Required Environment Variables

```bash
# RPC Configuration - CRITICAL
RPC_URL=https://eth-mainnet.g.alchemy.com/v2/YOUR_API_KEY
# Use private RPC for production:
# - Alchemy: https://www.alchemy.com/
# - Infura: https://infura.io/
# - QuickNode: https://www.quicknode.com/
# - Or your own Geth/Reth node

# Wallet Configuration - KEEP SECURE
PRIVATE_KEY=0xYourPrivateKeyHere
# NEVER use your main wallet! Create a dedicated bot wallet.

# Gas Configuration
MAX_GAS_PRICE_GWEI=50          # Adjust based on network conditions
MAX_PRIORITY_FEE_GWEI=2        # Validator tip

# Monitoring Configuration
HEALTH_FACTOR_WARNING_THRESHOLD=1.5
HEALTH_FACTOR_CRITICAL_THRESHOLD=1.2

# Optional: Notifications
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

---

## Python Deployment

### Development Setup

```bash
cd python

# Run setup script
chmod +x setup.sh
./setup.sh

# Activate virtual environment
source venv/bin/activate

# Test installation
python -c "import web3; print('Web3 version:', web3.__version__)"
```

### Production Setup

#### Option 1: systemd Service

Create `/etc/systemd/system/diamond3-monitor.service`:

```ini
[Unit]
Description=Diamond 3 Lending Position Monitor
After=network.target

[Service]
Type=simple
User=YOUR_USER
WorkingDirectory=/opt/diamond3-toolkit/python
Environment="PATH=/opt/diamond3-toolkit/python/venv/bin"
ExecStart=/opt/diamond3-toolkit/python/venv/bin/python scripts/monitor.py
Restart=on-failure
RestartSec=10

# Security
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/opt/diamond3-toolkit/python/logs

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable diamond3-monitor
sudo systemctl start diamond3-monitor
sudo systemctl status diamond3-monitor
```

View logs:
```bash
sudo journalctl -u diamond3-monitor -f
```

#### Option 2: Docker Container

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY python/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY python/ .

# Create non-root user
RUN useradd -m -u 1000 diamond3 && chown -R diamond3:diamond3 /app
USER diamond3

# Run monitor
CMD ["python", "scripts/monitor.py"]
```

Build and run:
```bash
docker build -t diamond3-toolkit .
docker run -d \
  --name diamond3-monitor \
  --env-file python/.env \
  --restart unless-stopped \
  diamond3-toolkit
```

#### Option 3: Screen/tmux Session

```bash
# Using screen
screen -S diamond3-monitor
cd /opt/diamond3-toolkit/python
source venv/bin/activate
python scripts/monitor.py
# Detach: Ctrl+A, D

# Reattach
screen -r diamond3-monitor

# Using tmux
tmux new -s diamond3-monitor
cd /opt/diamond3-toolkit/python
source venv/bin/activate
python scripts/monitor.py
# Detach: Ctrl+B, D

# Reattach
tmux attach -t diamond3-monitor
```

---

## Rust Deployment

### Development Setup

```bash
cd rust

# Build in debug mode
cargo build

# Run binary
cargo run --bin monitor -- --address 0xYourAddress
```

### Production Setup

```bash
cd rust

# Build optimized release
cargo build --release

# Binary location
ls -lh target/release/diamond3-toolkit
ls -lh target/release/monitor
ls -lh target/release/deposit
```

#### Option 1: systemd Service

Create `/etc/systemd/system/diamond3-monitor-rs.service`:

```ini
[Unit]
Description=Diamond 3 Monitor (Rust)
After=network.target

[Service]
Type=simple
User=YOUR_USER
WorkingDirectory=/opt/diamond3-toolkit/rust
Environment="RUST_LOG=info"
ExecStart=/opt/diamond3-toolkit/rust/target/release/monitor --address 0xYourAddress --interval 60
Restart=on-failure
RestartSec=10

# Security
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true

[Install]
WantedBy=multi-user.target
```

#### Option 2: Docker Container

Create `Dockerfile.rust`:

```dockerfile
FROM rust:1.75 AS builder

WORKDIR /app
COPY rust/ .
RUN cargo build --release

FROM debian:bookworm-slim

RUN apt-get update && apt-get install -y \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /app/target/release/monitor /usr/local/bin/
COPY --from=builder /app/target/release/diamond3-toolkit /usr/local/bin/

RUN useradd -m -u 1000 diamond3
USER diamond3

ENTRYPOINT ["monitor"]
CMD ["--interval", "60"]
```

Build and run:
```bash
docker build -f Dockerfile.rust -t diamond3-toolkit-rust .
docker run -d \
  --name diamond3-monitor-rs \
  --env-file rust/.env \
  diamond3-toolkit-rust \
  --address 0xYourAddress --interval 60
```

---

## Security Hardening

### 1. Private Key Management

**Never store private keys in plain text!**

#### Option A: Hardware Wallet Integration
- Use Ledger or Trezor for transaction signing
- Modify scripts to use hardware wallet provider

#### Option B: Encrypted Key Storage
```bash
# Encrypt .env file
gpg --symmetric --cipher-algo AES256 .env
rm .env

# Decrypt when needed
gpg --decrypt .env.gpg > .env
```

#### Option C: Environment Variables Only
```bash
# Set in shell profile
export RPC_URL="https://..."
export PRIVATE_KEY="0x..."

# Don't use .env file at all
```

#### Option D: Cloud Secret Management
- AWS Secrets Manager
- HashiCorp Vault
- Google Cloud Secret Manager

### 2. RPC Endpoint Security

```bash
# Use private RPC endpoints
RPC_URL=https://mainnet.infura.io/v3/YOUR_PROJECT_ID

# Or run your own node
RPC_URL=http://localhost:8545

# Use multiple fallback endpoints
PRIMARY_RPC_URL=https://...
FALLBACK_RPC_URL=https://...
```

### 3. Network Security

```bash
# Restrict firewall
sudo ufw allow ssh
sudo ufw enable

# If running webhook server
sudo ufw allow 443/tcp
```

### 4. Process Isolation

```bash
# Run as dedicated user
sudo useradd -r -s /bin/false diamond3
sudo chown -R diamond3:diamond3 /opt/diamond3-toolkit

# Update systemd service
User=diamond3
Group=diamond3
```

### 5. File Permissions

```bash
# Restrict .env file
chmod 600 python/.env
chmod 600 rust/.env

# Restrict private key files
chmod 400 /path/to/keyfile

# Set directory permissions
chmod 755 /opt/diamond3-toolkit
chmod 700 /opt/diamond3-toolkit/python
chmod 700 /opt/diamond3-toolkit/rust
```

---

## Monitoring Setup

### 1. Health Checks

Create `healthcheck.sh`:

```bash
#!/bin/bash

# Check if process is running
if ! pgrep -f "python scripts/monitor.py" > /dev/null; then
    echo "ERROR: Monitor not running"
    exit 1
fi

# Check RPC connectivity
if ! curl -s -X POST $RPC_URL \
    -H "Content-Type: application/json" \
    -d '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}' \
    | grep -q result; then
    echo "ERROR: RPC not responding"
    exit 1
fi

echo "OK: All checks passed"
exit 0
```

### 2. Logging

#### Python Logging

Add to scripts:
```python
import logging

logging.basicConfig(
    filename='logs/diamond3.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
```

#### Rust Logging

Already configured via `tracing` crate. Set log level:
```bash
RUST_LOG=info cargo run
```

### 3. Alerting

#### Discord Webhook

```python
import requests

def send_discord_alert(message):
    webhook_url = os.getenv("DISCORD_WEBHOOK_URL")
    if webhook_url:
        requests.post(webhook_url, json={"content": message})
```

#### Telegram Bot

```python
import requests

def send_telegram_alert(message):
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if bot_token and chat_id:
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        requests.post(url, json={"chat_id": chat_id, "text": message})
```

### 4. Metrics Collection

For production bots, consider:
- Prometheus metrics
- Grafana dashboards
- Datadog/New Relic APM

---

## Maintenance

### Regular Tasks

#### Daily
- Check health factor of positions
- Review logs for errors
- Verify RPC connectivity

#### Weekly
- Update gas price limits if needed
- Review transaction history
- Check for protocol updates

#### Monthly
- Update dependencies
- Review security settings
- Backup configuration

### Dependency Updates

#### Python
```bash
cd python
source venv/bin/activate
pip list --outdated
pip install --upgrade <package>
pip freeze > requirements.txt
```

#### Rust
```bash
cd rust
cargo update
cargo build --release
```

### Backup Strategy

```bash
# Backup configuration
tar -czf backup-$(date +%Y%m%d).tar.gz \
    python/.env \
    rust/.env \
    python/config.py \
    rust/src/config.rs

# Backup to remote
rsync -avz backup-*.tar.gz user@backup-server:/backups/
```

### Troubleshooting

#### Monitor Not Running
```bash
# Check logs
sudo journalctl -u diamond3-monitor -n 100

# Restart service
sudo systemctl restart diamond3-monitor

# Check RPC
curl -X POST $RPC_URL \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}'
```

#### High Gas Usage
```bash
# Lower max gas price
MAX_GAS_PRICE_GWEI=30

# Use gas trackers
https://etherscan.io/gastracker
https://www.blocknative.com/gas-estimator
```

#### RPC Rate Limiting
```bash
# Use private RPC
# Or implement rate limiting in code
# Or add delays between calls
time.sleep(0.5)  # 500ms delay
```

---

## Production Checklist

- [ ] Private RPC endpoint configured
- [ ] Dedicated bot wallet created (not main wallet)
- [ ] .env file secured (chmod 600)
- [ ] systemd service configured
- [ ] Logging configured
- [ ] Health checks implemented
- [ ] Alerting configured (Discord/Telegram)
- [ ] Gas limits set appropriately
- [ ] Backup strategy in place
- [ ] Documentation reviewed
- [ ] Tested on testnet
- [ ] Firewall configured
- [ ] Process running as non-root user
- [ ] Regular maintenance schedule

---

## Production Examples

### Continuous Position Monitor

```python
# python/scripts/production_monitor.py
import time
import logging
from monitor import monitor_positions
from utils.alerts import send_discord_alert

logging.basicConfig(
    filename='logs/monitor.log',
    level=logging.INFO
)

while True:
    try:
        monitor_positions(continuous=False)
    except Exception as e:
        logging.error(f"Monitor error: {e}")
        send_discord_alert(f"⚠️ Monitor error: {e}")
        time.sleep(60)

    time.sleep(60)
```

### Automated Liquidation Bot

```python
# Check for liquidatable positions every 30 seconds
# Execute liquidations when profitable
# Track success rate and profit
```

### Health Factor Rebalancer

```python
# Monitor health factor
# If HF < 1.5, automatically repay debt or add collateral
# Send alerts on all actions
```

---

For additional help, see:
- README.md - Architecture overview
- USAGE.md - Detailed examples
- QUICKSTART.md - Quick start guide
