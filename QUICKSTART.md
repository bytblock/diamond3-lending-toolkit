# Diamond 3 Lending Toolkit - Quick Start

Get started with the Diamond 3 Lending Toolkit in 5 minutes.

## Prerequisites

- Python 3.8+ or Rust 1.70+
- Ethereum RPC endpoint (Alchemy, Infura, or private node)
- Wallet private key
- ETH for gas fees
- Tokens to interact with (USDC, WETH, etc.)

## Python Quick Start

### 1. Install Dependencies

```bash
cd python
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
nano .env
```

Edit `.env`:
```
RPC_URL=https://eth-mainnet.g.alchemy.com/v2/YOUR_API_KEY
PRIVATE_KEY=0xYourPrivateKeyHere
```

### 3. Check Your Position

```bash
python scripts/monitor.py
```

### 4. Deposit USDC to Aave V3

Edit `scripts/deposit.py`:
```python
if __name__ == "__main__":
    deposit_to_protocol(
        protocol_name="aave_v3",
        token_symbol="USDC",
        amount=100.0,
        decimals=6
    )
```

Run:
```bash
python scripts/deposit.py
```

### 5. Borrow ETH

Edit `scripts/borrow.py`:
```python
if __name__ == "__main__":
    borrow_from_protocol(
        protocol_name="aave_v3",
        token_symbol="WETH",
        amount=0.05,
        decimals=18
    )
```

Run:
```bash
python scripts/borrow.py
```

### 6. Monitor Continuously

Edit `scripts/monitor.py` to enable continuous mode:
```python
monitor_positions(
    account_address=account_address,
    continuous=True,
    interval=60
)
```

Run:
```bash
python scripts/monitor.py
```

## Rust Quick Start

### 1. Configure Environment

```bash
cd rust
cp .env.example .env
nano .env
```

### 2. Build the Project

```bash
cargo build --release
```

### 3. Run the Monitor

```bash
cargo run --bin monitor -- --address 0xYourAddress
```

### 4. Use the CLI

```bash
# Deposit
cargo run --release -- deposit \
  --protocol aave_v3 \
  --token USDC \
  --amount 100.0 \
  --decimals 6

# Borrow
cargo run --release -- borrow \
  --protocol aave_v3 \
  --token WETH \
  --amount 0.05 \
  --decimals 18

# Monitor continuously (every 60 seconds)
cargo run --release -- monitor \
  --address 0xYourAddress \
  --interval 60
```

## Common Workflows

### Supply and Borrow

1. **Supply USDC as collateral**
   ```bash
   python scripts/deposit.py
   # Configure: protocol="aave_v3", token="USDC", amount=1000
   ```

2. **Check health factor**
   ```bash
   python scripts/monitor.py
   ```

3. **Borrow WETH**
   ```bash
   python scripts/borrow.py
   # Configure: protocol="aave_v3", token="WETH", amount=0.3
   ```

### Close Position

1. **Repay borrowed WETH**
   ```bash
   python scripts/repay.py
   # Set repay_all=True
   ```

2. **Withdraw USDC**
   ```bash
   python scripts/withdraw.py
   # Set withdraw_all=True
   ```

## Safety Tips

1. **Start Small**: Test with small amounts first
2. **Monitor Health Factor**: Keep it above 1.5
3. **Use Testnet**: Test on Goerli/Sepolia before mainnet
4. **Set Gas Limits**: Configure MAX_GAS_PRICE_GWEI in .env
5. **Keep Reserves**: Maintain ETH for gas and emergency actions

## Key Addresses

- **Diamond 3**: `0xf043F73B4856aCe79Fb0A63bcA12f061C98E3535`
- **Aave V3 Pool**: `0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2`
- **Compound V3 USDC**: `0xc3d688B66703497DAA19211EEdff47f25384cdc3`

## Health Factor Guide

- **> 2.0**: Very safe
- **1.5 - 2.0**: Safe
- **1.2 - 1.5**: Monitor closely
- **1.0 - 1.2**: High risk - take action
- **< 1.0**: Liquidatable - urgent!

## Getting Help

- Read [USAGE.md](USAGE.md) for detailed examples
- Check [README.md](README.md) for architecture details
- Review example scripts in `python/scripts/`

## Next Steps

1. Read the [full usage guide](USAGE.md)
2. Explore advanced workflows
3. Set up continuous monitoring
4. Learn about flash loans and liquidations

## Security Reminders

- Never commit `.env` files
- Use hardware wallets for large amounts
- Test on testnet first
- Keep private keys secure
- Monitor positions regularly
