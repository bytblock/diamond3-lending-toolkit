#!/usr/bin/env python3
"""Repay borrowed assets to lending protocols via Diamond 3."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from web3 import Web3
from config import (
    get_web3, get_account, DIAMOND3_PROXY, LENDING_PROTOCOLS, TOKENS,
    MAX_GAS_PRICE_GWEI, MAX_PRIORITY_FEE_GWEI
)
from contracts.diamond3 import Diamond3Contract
from contracts.aave_v3 import AaveV3Protocol
from utils.helpers import (
    parse_units, build_transaction, sign_and_send_transaction,
    wait_for_transaction, console, display_position_table
)
from utils.rpc import check_rpc_health

# ERC20 ABI for approval
ERC20_ABI = [
    {
        "constant": False,
        "inputs": [
            {"name": "_spender", "type": "address"},
            {"name": "_value", "type": "uint256"}
        ],
        "name": "approve",
        "outputs": [{"name": "", "type": "bool"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [
            {"name": "_owner", "type": "address"},
            {"name": "_spender", "type": "address"}
        ],
        "name": "allowance",
        "outputs": [{"name": "", "type": "uint256"}],
        "type": "function"
    },
]

# Interest rate modes
INTEREST_RATE_MODE_STABLE = 1
INTEREST_RATE_MODE_VARIABLE = 2

# Max uint256 for repaying full debt
MAX_UINT256 = 2**256 - 1

def approve_token(w3: Web3, token_address: str, spender: str, amount: int, account):
    """Approve token spending."""
    token_contract = w3.eth.contract(
        address=Web3.to_checksum_address(token_address),
        abi=ERC20_ABI
    )

    current_allowance = token_contract.functions.allowance(
        account.address, spender
    ).call()

    if current_allowance >= amount:
        console.print(f"[green]Token already approved[/green]")
        return

    console.print(f"[yellow]Approving tokens...[/yellow]")

    tx = build_transaction(
        w3, account.address, MAX_GAS_PRICE_GWEI, MAX_PRIORITY_FEE_GWEI
    )

    approve_tx = token_contract.functions.approve(
        spender, amount
    ).build_transaction(tx)

    tx_hash = sign_and_send_transaction(w3, approve_tx, account.key.hex())
    receipt = wait_for_transaction(w3, tx_hash)

    if receipt["status"] == 1:
        console.print("[green]Token approved successfully![/green]")
    else:
        raise Exception("Token approval failed")

def repay_to_protocol(
    protocol_name: str,
    token_symbol: str,
    amount: float,
    decimals: int = 18,
    interest_rate_mode: int = INTEREST_RATE_MODE_VARIABLE,
    repay_all: bool = False
):
    """
    Repay borrowed tokens to lending protocol via Diamond 3.

    Args:
        protocol_name: Protocol name (aave_v3, compound_v3, spark, morpho)
        token_symbol: Token symbol (USDC, WETH, DAI, etc.)
        amount: Amount to repay (in human-readable format)
        decimals: Token decimals (default 18, USDC/USDT = 6)
        interest_rate_mode: 1 for stable, 2 for variable (Aave only)
        repay_all: Repay full debt (uses max uint256)
    """
    try:
        # Initialize
        w3 = get_web3()
        check_rpc_health(w3)
        account = get_account(w3)

        console.print(f"[cyan]Repaying {amount if not repay_all else 'ALL'} {token_symbol} to {protocol_name}...[/cyan]")
        console.print(f"[cyan]Account: {account.address}[/cyan]")

        # Get addresses
        if protocol_name not in LENDING_PROTOCOLS:
            raise ValueError(f"Unknown protocol: {protocol_name}")

        protocol_address = LENDING_PROTOCOLS[protocol_name]["pool"]
        token_address = TOKENS.get(token_symbol)

        if not token_address:
            raise ValueError(f"Unknown token: {token_symbol}")

        # Convert amount to wei
        amount_wei = MAX_UINT256 if repay_all else parse_units(amount, decimals)

        # Show current position
        if protocol_name == "aave_v3":
            aave = AaveV3Protocol(
                w3,
                LENDING_PROTOCOLS["aave_v3"]["pool"],
                LENDING_PROTOCOLS["aave_v3"]["pool_data_provider"]
            )
            account_data = aave.get_user_account_data(account.address)
            console.print("\n[yellow]Current Position:[/yellow]")
            display_position_table(account_data)

        # Initialize Diamond 3 contract
        diamond3 = Diamond3Contract(w3, DIAMOND3_PROXY)

        # Step 1: Approve Diamond 3 to spend tokens
        # Use a reasonable amount for approval if repaying all
        approval_amount = parse_units(amount * 1.1, decimals) if not repay_all else MAX_UINT256
        approve_token(w3, token_address, DIAMOND3_PROXY, approval_amount, account)

        # Step 2: Repay through Diamond 3
        console.print(f"[yellow]Repaying {amount if not repay_all else 'ALL'} {token_symbol}...[/yellow]")

        tx = build_transaction(
            w3, account.address, MAX_GAS_PRICE_GWEI, MAX_PRIORITY_FEE_GWEI
        )

        repay_tx = diamond3.repay(
            protocol_address,
            token_address,
            amount_wei,
            interest_rate_mode,
            account.address
        ).build_transaction(tx)

        # Sign and send
        tx_hash = sign_and_send_transaction(w3, repay_tx, account.key.hex())
        receipt = wait_for_transaction(w3, tx_hash)

        if receipt["status"] == 1:
            console.print(f"[green]Successfully repaid {amount if not repay_all else 'ALL'} {token_symbol}![/green]")
            console.print(f"[green]Transaction: {tx_hash}[/green]")

            # Show updated health factor
            if protocol_name == "aave_v3":
                account_data = aave.get_user_account_data(account.address)
                console.print("\n[yellow]Updated Position:[/yellow]")
                display_position_table(account_data)
        else:
            console.print("[red]Repayment failed![/red]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise

if __name__ == "__main__":
    # Example: Repay 0.5 ETH to Aave V3
    repay_to_protocol(
        protocol_name="aave_v3",
        token_symbol="WETH",
        amount=0.5,
        decimals=18,
        interest_rate_mode=INTEREST_RATE_MODE_VARIABLE,
        repay_all=False  # Set True to repay all debt
    )
