# Diamond 3 Lending Toolkit - Usage Guide

This guide provides detailed examples and workflows for using the Diamond 3 Lending Toolkit.

## Table of Contents
1. [Setup](#setup)
2. [Basic Operations](#basic-operations)
3. [Advanced Workflows](#advanced-workflows)
4. [Monitoring](#monitoring)
5. [Flash Loans](#flash-loans)
6. [Liquidations](#liquidations)
7. [Troubleshooting](#troubleshooting)

---

## Setup

### Python Environment Setup

```bash
# Navigate to Python directory
cd python

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env

# Edit .env file
nano .env  # or your preferred editor
```

### Environment Configuration

Your `.env` file should contain:

```bash
# RPC Configuration - Use a private RPC for production
RPC_URL=https://eth-mainnet.g.alchemy.com/v2/YOUR_API_KEY

# Wallet Private Key - KEEP THIS SECURE!
PRIVATE_KEY=0xYourPrivateKeyHere

# Gas Configuration
MAX_GAS_PRICE_GWEI=50          # Max gas price you're willing to pay
MAX_PRIORITY_FEE_GWEI=2        # Priority fee (tip to validators)

# Monitoring Thresholds
HEALTH_FACTOR_WARNING_THRESHOLD=1.5    # Yellow alert
HEALTH_FACTOR_CRITICAL_THRESHOLD=1.2   # Red alert
```

### Rust Environment Setup

```bash
# Navigate to Rust directory
cd rust

# Configure environment
cp .env.example .env
nano .env

# Build the project
cargo build --release

# Binaries will be in target/release/
```

---

## Basic Operations

### 1. Deposit (Supply) Assets

**Scenario**: Supply 1000 USDC to Aave V3 as collateral

**Python**:
```python
# Edit python/scripts/deposit.py

if __name__ == "__main__":
    deposit_to_protocol(
        protocol_name="aave_v3",
        token_symbol="USDC",
        amount=1000.0,
        decimals=6  # USDC has 6 decimals
    )

# Run it
python scripts/deposit.py
```

**What happens**:
1. Connects to Ethereum via your RPC
2. Approves Diamond 3 to spend your USDC
3. Supplies USDC to Aave V3 via Diamond 3
4. Receives aUSDC (interest-bearing token)

**Expected Output**:
```
Depositing 1000.0 USDC to aave_v3...
From account: 0xYourAddress
Token already approved (allowance: 1000000000)
Supplying 1000.0 USDC...
Transaction sent: 0xTxHash...
Waiting for transaction: 0xTxHash...
Transaction successful!
Gas used: 189,234
Successfully deposited 1000.0 USDC!
```

### 2. Borrow Assets

**Scenario**: Borrow 0.5 ETH using your USDC collateral

**Python**:
```python
# Edit python/scripts/borrow.py

if __name__ == "__main__":
    borrow_from_protocol(
        protocol_name="aave_v3",
        token_symbol="WETH",
        amount=0.5,
        decimals=18,
        interest_rate_mode=INTEREST_RATE_MODE_VARIABLE,  # Variable rate
        check_health_factor=True  # Safety check
    )

# Run it
python scripts/borrow.py
```

**What happens**:
1. Checks your current health factor
2. Warns if health factor will drop below threshold
3. Borrows WETH via Diamond 3
4. Shows updated health factor

**Expected Output**:
```
Borrowing 0.5 WETH from aave_v3...
Current Position:
┏━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━┓
┃ Metric               ┃ Value      ┃
┡━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━┩
│ total_collateral_usd │ 1000.50    │
│ total_debt_usd       │ 0.00       │
│ health_factor        │ inf        │
└──────────────────────┴────────────┘

Borrowing 0.5 WETH...
Transaction successful!
Successfully borrowed 0.5 WETH!

Updated Position:
┏━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━┓
┃ Metric               ┃ Value      ┃
┡━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━┩
│ total_collateral_usd │ 1000.50    │
│ total_debt_usd       │ 750.00     │
│ health_factor        │ 1.6672     │
└──────────────────────┴────────────┘
```

### 3. Repay Debt

**Scenario**: Repay 0.25 ETH of your borrowed WETH

**Python**:
```python
# Edit python/scripts/repay.py

if __name__ == "__main__":
    repay_to_protocol(
        protocol_name="aave_v3",
        token_symbol="WETH",
        amount=0.25,
        decimals=18,
        interest_rate_mode=INTEREST_RATE_MODE_VARIABLE,
        repay_all=False  # Set True to repay entire debt
    )

# Run it
python scripts/repay.py
```

**To repay all debt**:
```python
repay_to_protocol(
    protocol_name="aave_v3",
    token_symbol="WETH",
    amount=0.0,  # Amount doesn't matter when repay_all=True
    decimals=18,
    repay_all=True  # Repays entire debt including accrued interest
)
```

### 4. Withdraw Supplied Assets

**Scenario**: Withdraw 500 USDC from your supplied collateral

**Python**:
```python
# Edit python/scripts/withdraw.py

if __name__ == "__main__":
    withdraw_from_protocol(
        protocol_name="aave_v3",
        token_symbol="USDC",
        amount=500.0,
        decimals=6,
        withdraw_all=False,
        check_health_factor=True  # Safety check
    )

# Run it
python scripts/withdraw.py
```

**Important**: If you have active debt, withdrawing collateral will reduce your health factor. The script will warn you if it drops below the warning threshold.

---

## Advanced Workflows

### Workflow 1: Supply USDC, Borrow ETH

**Goal**: Use stable collateral to borrow volatile asset

```python
# Step 1: Supply USDC
python scripts/deposit.py
# Configure: protocol="aave_v3", token="USDC", amount=10000

# Step 2: Check position
python scripts/monitor.py

# Step 3: Borrow ETH (up to 80% LTV)
python scripts/borrow.py
# Configure: protocol="aave_v3", token="WETH", amount=4.0
# With 10k USDC at $1 = $10,000 collateral
# At 80% LTV = $8,000 borrowing power
# At $2,000/ETH = can borrow ~4 ETH

# Step 4: Monitor health factor
python scripts/monitor.py
```

### Workflow 2: Leverage Loop (3x Long ETH)

**Goal**: Increase ETH exposure using borrowed stables

```python
# Starting: 10 ETH worth $20,000 @ $2,000/ETH

# Step 1: Supply 10 ETH to Aave V3
deposit_to_protocol("aave_v3", "WETH", 10.0, 18)

# Step 2: Borrow USDC (80% LTV)
borrow_from_protocol("aave_v3", "USDC", 16000.0, 6)
# Borrowed: $16,000 USDC

# Step 3: Buy ETH with borrowed USDC (off-chain on DEX/CEX)
# Buy 8 ETH with $16,000 at $2,000/ETH

# Step 4: Supply the 8 ETH back to Aave
deposit_to_protocol("aave_v3", "WETH", 8.0, 18)

# Step 5: Borrow more USDC (80% of 8 ETH)
borrow_from_protocol("aave_v3", "USDC", 12800.0, 6)

# Step 6: Buy more ETH with $12,800
# Buy 6.4 ETH

# Step 7: Supply the 6.4 ETH
deposit_to_protocol("aave_v3", "WETH", 6.4, 18)

# Result: 24.4 ETH collateral, $28,800 USDC debt
# Effective leverage: 2.44x
# If ETH goes to $3,000: Collateral = $73,200, Debt = $28,800
# Profit = $73,200 - $28,800 - $20,000 = $24,400 (122% gain vs 50% spot gain)
```

**Risk**: If ETH drops to ~$1,475, health factor < 1.0 and position gets liquidated.

### Workflow 3: Flash Loan Arbitrage

**Scenario**: Exploit price difference between DEXes

```python
# Prerequisites:
# 1. Deploy FlashLoanReceiver contract
# 2. Implement executeOperation() with your arbitrage logic

# Edit python/scripts/flash_loan.py
receiver_contract = "0xYourReceiverContract"

execute_flash_loan(
    receiver_address=receiver_contract,
    token_symbols=["USDC"],
    amounts=[1000000.0],  # Flash loan 1M USDC
    decimals=[6],
    params=encode_abi_packed(["address", "uint256"], [dex_address, min_profit]),
    simple=True
)

# Your receiver contract must:
# 1. Receive 1M USDC
# 2. Execute arbitrage (buy low, sell high)
# 3. Repay 1M USDC + 0.09% premium (900 USDC)
# 4. Keep profit
```

---

## Monitoring

### Single Check

```python
# Check your position once
python scripts/monitor.py
```

### Continuous Monitoring

```python
# Edit python/scripts/monitor.py
monitor_positions(
    account_address=account_address,
    continuous=True,  # Enable continuous mode
    interval=60  # Update every 60 seconds
)

# Run it
python scripts/monitor.py
```

**Output**:
```
Update: 2026-02-05 15:30:00
┏━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━┓
┃ Protocol       ┃ Collateral (USD) ┃ Debt (USD)  ┃ Health Factor┃ Status    ┃
┡━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━┩
│ Aave V3        │ $10,250.00       │ $5,000.00   │ 1.6400       │ HEALTHY   │
│ Compound V3    │ $2,500.00        │ $1,000.00   │ N/A          │ HEALTHY   │
└────────────────┴──────────────────┴─────────────┴──────────────┴───────────┘

Next update in 60 seconds...
```

### Alerts

The monitor will alert you when:
- Health Factor < 1.5 (WARNING)
- Health Factor < 1.2 (CRITICAL)
- Position is liquidatable (Health Factor < 1.0)

---

## Flash Loans

### Prerequisites

1. **Deploy a Receiver Contract**

Example receiver contract (Solidity):

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import "@aave/core-v3/contracts/flashloan/base/FlashLoanSimpleReceiverBase.sol";

contract MyFlashLoanReceiver is FlashLoanSimpleReceiverBase {
    constructor(address provider) FlashLoanSimpleReceiverBase(provider) {}

    function executeOperation(
        address asset,
        uint256 amount,
        uint256 premium,
        address initiator,
        bytes calldata params
    ) external override returns (bool) {
        // Your arbitrage logic here
        // 1. Use the borrowed funds
        // 2. Execute trades
        // 3. Ensure you have amount + premium to repay

        uint256 totalDebt = amount + premium;

        // Approve pool to pull repayment
        IERC20(asset).approve(address(POOL), totalDebt);

        return true;
    }
}
```

2. **Fund the Receiver Contract**

Your receiver must have enough funds to pay the flash loan premium (0.09% on Aave V3).

### Execute Flash Loan

```python
# python/scripts/flash_loan.py

# Simple flash loan (single asset)
execute_flash_loan(
    receiver_address="0xYourReceiverContract",
    token_symbols=["USDC"],
    amounts=[1000000.0],  # 1M USDC
    decimals=[6],
    params=b"",  # Pass params to your receiver
    simple=True
)

# Multi-asset flash loan
execute_flash_loan(
    receiver_address="0xYourReceiverContract",
    token_symbols=["USDC", "WETH"],
    amounts=[1000000.0, 100.0],
    decimals=[6, 18],
    params=b"",
    simple=False  # Use complex flashLoan() function
)
```

### Flash Loan Use Cases

1. **Arbitrage**: Exploit price differences between DEXes
2. **Collateral Swap**: Change collateral type without repaying debt
3. **Self-Liquidation**: Liquidate your own position to avoid penalties
4. **Debt Refinancing**: Move debt to better rates without closing position

---

## Liquidations

### Finding Liquidatable Positions

**Method 1: Monitor Health Factors**

```python
# Create a script to scan multiple addresses
addresses_to_check = [
    "0xAddress1",
    "0xAddress2",
    # ... more addresses
]

for addr in addresses_to_check:
    liquidation_info = check_liquidation_opportunity(w3, "aave_v3", addr)
    if liquidation_info and liquidation_info.get("liquidatable"):
        print(f"Found liquidatable position: {addr}")
```

**Method 2: Use Subgraph/Indexer**

Query Aave V3 subgraph for positions with health factor < 1.0.

### Executing a Liquidation

```python
# python/scripts/liquidate.py

# ALWAYS dry-run first!
liquidate_position(
    protocol_name="aave_v3",
    user_address="0xTargetAddress",
    collateral_symbol="WETH",  # Collateral to seize
    debt_symbol="USDC",        # Debt to repay
    debt_amount=1000.0,        # Amount to repay (max 50% of debt)
    decimals=6,
    receive_atoken=False,      # Receive underlying asset, not aToken
    dry_run=True               # Test without executing
)

# After testing, execute for real
liquidate_position(..., dry_run=False)
```

### Liquidation Profitability

Aave V3 liquidation bonus: 5%

Example:
- Target has $10,000 WETH collateral, $8,500 USDC debt
- Health factor: 0.95 (liquidatable)
- You repay: $4,250 USDC (50% of debt)
- You receive: $4,462.50 worth of WETH (105% of repayment)
- Your profit: $212.50 (5%)
- Minus gas costs: ~$50-100
- Net profit: ~$110-160

**Gas optimization**: Use flash loans to avoid capital requirements.

### Flash Loan Liquidation

```python
# Deploy a liquidation receiver contract that:
# 1. Receives flash loan
# 2. Liquidates position
# 3. Swaps seized collateral for debt token
# 4. Repays flash loan
# 5. Keeps profit

# This requires custom smart contract development
```

---

## Troubleshooting

### Common Issues

#### 1. "Failed to connect to RPC"

**Cause**: Invalid RPC URL or network issue

**Solution**:
```bash
# Test your RPC connection
curl -X POST $RPC_URL \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}'

# Should return current block number
```

#### 2. "Insufficient allowance"

**Cause**: Diamond 3 not approved to spend your tokens

**Solution**: The deposit/repay scripts automatically handle approval, but if you're using custom code:
```python
approve_token(w3, token_address, DIAMOND3_PROXY, amount, account)
```

#### 3. "Transaction failed"

**Possible causes**:
- Insufficient balance
- Slippage (price changed)
- Health factor too low
- Gas price too low

**Solution**:
```python
# Increase gas price
MAX_GAS_PRICE_GWEI=100  # in .env

# Check balance first
balance = w3.eth.get_balance(account.address)
print(f"ETH balance: {w3.from_wei(balance, 'ether')}")
```

#### 4. "Health factor below threshold"

**Cause**: Borrowing too much or collateral value dropped

**Solution**:
```python
# Option 1: Add more collateral
deposit_to_protocol("aave_v3", "USDC", 1000.0, 6)

# Option 2: Repay some debt
repay_to_protocol("aave_v3", "WETH", 0.5, 18)

# Option 3: Withdraw less
```

#### 5. "Gas estimation failed"

**Cause**: Transaction will fail, or complex contract interaction

**Solution**:
```python
# The scripts use fallback gas limits
# Check logs for underlying error

# Manually set gas limit
transaction["gas"] = 500000
```

### Health Factor Management

**Safe ranges**:
- > 2.0: Very safe
- 1.5 - 2.0: Safe
- 1.2 - 1.5: Moderate risk (monitor closely)
- 1.0 - 1.2: High risk (add collateral or repay debt)
- < 1.0: Liquidatable (urgent action required)

**Emergency actions**:
1. Repay debt immediately
2. Supply more collateral
3. Use flash loan to self-liquidate

---

## Best Practices

### Security
1. Use hardware wallet or secure key management for mainnet
2. Test all operations on Goerli/Sepolia testnet first
3. Never commit `.env` files
4. Use private RPC endpoints in production
5. Set reasonable gas limits
6. Enable 2FA on RPC provider accounts

### Gas Optimization
1. Batch operations when possible
2. Monitor gas prices (use etherscan.io/gastracker)
3. Set max gas price to avoid overpaying
4. Consider L2 solutions for frequent operations

### Risk Management
1. Maintain health factor > 1.5
2. Use stop-loss strategies
3. Diversify collateral across protocols
4. Monitor liquidation risk daily
5. Keep reserves for emergency debt repayment

### Monitoring
1. Set up continuous monitoring for large positions
2. Configure alerts (Discord/Telegram webhooks)
3. Monitor protocol APYs for optimization opportunities
4. Track gas costs vs. interest earned

---

## Additional Resources

- [Aave V3 Developer Docs](https://docs.aave.com/developers/v/2.0/)
- [Compound V3 Technical Docs](https://docs.compound.finance/)
- [Ethereum Gas Tracker](https://etherscan.io/gastracker)
- [DeFi Safety Ratings](https://defisafety.com/)

For more examples, check the `/python/scripts` directory.
