# Diamond 3 Lending Toolkit

A comprehensive toolkit for interacting with Diamond 3 (Yield) protocol and major Ethereum lending protocols including Aave V3, Compound V3, Spark, and Morpho.

## Features

- **Multi-Protocol Support**: Aave V3, Compound V3, Spark, Morpho Blue
- **Complete Operations**: Deposit, Borrow, Repay, Withdraw, Flash Loans, Liquidations
- **Position Monitoring**: Real-time health factor tracking and alerts
- **Dual Implementation**: Python (web3.py) and Rust (Alloy)
- **Private RPC Support**: Configurable RPC endpoints for production use
- **Gas Optimization**: Configurable gas limits and priority fees
- **Safety Features**: Health factor checks, dry-run modes, transaction simulation

## Project Structure

```
diamond3-lending-toolkit/
├── python/                 # Python implementation
│   ├── contracts/          # Contract interaction modules
│   │   ├── diamond3.py     # Diamond 3 contract
│   │   ├── aave_v3.py      # Aave V3 protocol
│   │   ├── compound_v3.py  # Compound V3 protocol
│   │   └── abis/           # Contract ABIs
│   ├── scripts/            # Operation scripts
│   │   ├── deposit.py      # Deposit/supply assets
│   │   ├── borrow.py       # Borrow assets
│   │   ├── repay.py        # Repay debt
│   │   ├── withdraw.py     # Withdraw supplied assets
│   │   ├── flash_loan.py   # Execute flash loans
│   │   ├── liquidate.py    # Liquidate positions
│   │   └── monitor.py      # Monitor positions
│   ├── utils/              # Utility functions
│   │   ├── helpers.py      # General helpers
│   │   └── rpc.py          # RPC utilities with retry
│   ├── config.py           # Configuration
│   ├── requirements.txt    # Python dependencies
│   └── .env.example        # Environment template
├── rust/                   # Rust implementation
│   ├── src/
│   │   ├── contracts/      # Contract interfaces
│   │   ├── operations/     # Operation modules
│   │   ├── utils/          # Utilities
│   │   ├── bin/            # Binary executables
│   │   ├── config.rs       # Configuration
│   │   └── lib.rs          # Library root
│   ├── Cargo.toml          # Rust dependencies
│   └── .env.example        # Environment template
├── README.md               # This file
└── USAGE.md                # Detailed usage guide
```

## Quick Start

### Python Setup

```bash
cd python

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings:
#   - RPC_URL: Your Ethereum RPC endpoint
#   - PRIVATE_KEY: Your wallet private key (keep secure!)
#   - MAX_GAS_PRICE_GWEI: Maximum gas price (default: 50)

# Run a script
python scripts/monitor.py
```

### Rust Setup

```bash
cd rust

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Build the project
cargo build --release

# Run a binary
cargo run --bin monitor -- --address 0xYourAddress
```

## Core Contracts

### Diamond 3 (Yield)
- **Address**: `0xf043F73B4856aCe79Fb0A63bcA12f061C98E3535`
- **Purpose**: Unified interface for multiple lending protocols

### Supported Protocols

#### Aave V3
- **Pool**: `0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2`
- **Data Provider**: `0x7B4EB56E7CD4b454BA8ff71E4518426369a138a3`
- **Oracle**: `0x54586bE62E3c3580375aE3723C145253060Ca0C2`

#### Compound V3
- **USDC Comet**: `0xc3d688B66703497DAA19211EEdff47f25384cdc3`
- **ETH Comet**: `0xA17581A9E3356d9A858b789D68B4d866e593aE94`

#### Spark Protocol
- **Pool**: `0xC13e21B648A5Ee794902342038FF3aDAB66BE987`
- **Data Provider**: `0xFc21d6d146E6086B8359705C8b28512a983db0cb`

#### Morpho Blue
- **Morpho**: `0xBBBBBbbBBb9cC5e90e3b3Af64bdAF62C37EEFFCb`

## Key Features

### Position Monitoring
- Real-time health factor tracking
- Configurable warning thresholds
- Multi-protocol support
- Continuous monitoring mode
- Alert notifications

### Safety Features
- **Health Factor Checks**: Automatic checks before risky operations
- **Dry Run Mode**: Test transactions without execution
- **Gas Estimation**: Automatic gas estimation with configurable buffers
- **RPC Retry Logic**: Automatic retry with exponential backoff
- **Transaction Confirmation**: Wait for transaction confirmation with timeout

### Gas Optimization
- Configurable max gas price
- Priority fee configuration
- Gas estimation with safety buffer
- Batch operation support (planned)

## Security Considerations

1. **Private Key Storage**: Never commit `.env` files with private keys
2. **RPC Endpoints**: Use private RPC endpoints for production
3. **Gas Limits**: Set reasonable max gas prices to avoid overpaying
4. **Health Factor**: Monitor positions regularly to avoid liquidation
5. **Flash Loan Receivers**: Only use audited receiver contracts
6. **Liquidations**: Test thoroughly on testnet first

## Environment Variables

```bash
# Required
RPC_URL=https://eth-mainnet.g.alchemy.com/v2/YOUR_API_KEY
PRIVATE_KEY=your_private_key_here

# Optional (with defaults)
MAX_GAS_PRICE_GWEI=50
MAX_PRIORITY_FEE_GWEI=2
HEALTH_FACTOR_WARNING_THRESHOLD=1.5
HEALTH_FACTOR_CRITICAL_THRESHOLD=1.2
```

## Common Operations

### Deposit USDC to Aave V3
```python
python scripts/deposit.py
# Edit the script to set: protocol_name="aave_v3", token="USDC", amount=1000
```

### Borrow ETH from Aave V3
```python
python scripts/borrow.py
# Edit the script to set: protocol_name="aave_v3", token="WETH", amount=0.5
```

### Monitor Your Position
```python
python scripts/monitor.py
# For continuous monitoring, set continuous=True in the script
```

### Repay Debt
```python
python scripts/repay.py
# Set repay_all=True to repay entire debt
```

## Development

### Python
```bash
# Install dev dependencies
pip install pytest black flake8

# Run tests
pytest

# Format code
black .
```

### Rust
```bash
# Run tests
cargo test

# Format code
cargo fmt

# Lint
cargo clippy
```

## Architecture

### Python Stack
- **web3.py**: Ethereum interaction
- **eth-account**: Transaction signing
- **rich**: Terminal UI
- **python-dotenv**: Environment management

### Rust Stack
- **Alloy**: Modern Ethereum library (ethers-rs successor)
- **tokio**: Async runtime
- **clap**: CLI argument parsing
- **tracing**: Logging
- **serde**: Serialization

## Roadmap

- [ ] Complete Rust implementation with full RPC integration
- [ ] Add Compound V3 full support
- [ ] Implement Morpho Blue operations
- [ ] Add flash loan example contracts
- [ ] Multi-chain support (Optimism, Arbitrum, Base)
- [ ] Batch operations for gas optimization
- [ ] Advanced liquidation strategies
- [ ] Integration tests with mainnet fork
- [ ] Web dashboard for monitoring

## Resources

- [Diamond 3 Documentation](https://docs.diamondprotocol.io)
- [Aave V3 Docs](https://docs.aave.com/developers/v/2.0/)
- [Compound V3 Docs](https://docs.compound.finance/)
- [Alloy Documentation](https://alloy.rs)

## License

MIT License - see LICENSE file for details

## Disclaimer

This toolkit is for educational purposes. Always test on testnet first. The authors are not responsible for any financial losses incurred through the use of this software. DeFi protocols involve significant risk. Only use funds you can afford to lose.

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Submit a pull request

## Support

For issues and questions:
- Open a GitHub issue
- Check existing documentation
- Review example scripts in `/python/scripts` and `/rust/src/bin`
