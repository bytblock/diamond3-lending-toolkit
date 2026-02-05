#!/usr/bin/env python3
"""Deposit (supply) assets to lending protocols via Diamond 3."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from web3 import Web3
from config import (
    get_web3, get_account, DIAMOND3_PROXY, LENDING_PROTOCOLS, TOKENS,
    MAX_GAS_PRICE_GWEI, MAX_PRIORITY_FEE_GWEI
)
from contracts.diamond3 import Diamond3Contract
from utils.helpers import (
    parse_units, build_transaction, sign_and_send_transaction,
    wait_for_transaction, console
)
from utils.rpc import check_rpc_health, get_token_balance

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

def approve_token(w3: Web3, token_address: str, spender: str, amount: int, account):
    """Approve token spending."""
    token_contract = w3.eth.contract(
        address=Web3.to_checksum_address(token_address),
        abi=ERC20_ABI
    )

    # Check current allowance
    current_allowance = token_contract.functions.allowance(
        account.address, spender
    ).call()

    if current_allowance >= amount:
        console.print(f"[green]Token already approved (allowance: {current_allowance})[/green]")
        return

    console.print(f"[yellow]Approving {amount} tokens...[/yellow]")

    # Build approval transaction
    tx = build_transaction(
        w3, account.address, MAX_GAS_PRICE_GWEI, MAX_PRIORITY_FEE_GWEI
    )

    approve_tx = token_contract.functions.approve(
        spender, amount
    ).build_transaction(tx)

    # Sign and send
    tx_hash = sign_and_send_transaction(w3, approve_tx, account.key.hex())
    receipt = wait_for_transaction(w3, tx_hash)

    if receipt["status"] == 1:
        console.print("[green]Token approved successfully![/green]")
    else:
        raise Exception("Token approval failed")

def deposit_to_protocol(
    protocol_name: str,
    token_symbol: str,
    amount: float,
    decimals: int = 18
):
    """
    Deposit (supply) tokens to lending protocol via Diamond 3.

    Args:
        protocol_name: Protocol name (aave_v3, compound_v3, spark, morpho)
        token_symbol: Token symbol (USDC, WETH, DAI, etc.)
        amount: Amount to deposit (in human-readable format)
        decimals: Token decimals (default 18, USDC/USDT = 6)
    """
    try:
        # Initialize
        w3 = get_web3()
        check_rpc_health(w3)
        account = get_account(w3)

        console.print(f"[cyan]Depositing {amount} {token_symbol} to {protocol_name}...[/cyan]")
        console.print(f"[cyan]From account: {account.address}[/cyan]")

        # Get addresses
        if protocol_name not in LENDING_PROTOCOLS:
            raise ValueError(f"Unknown protocol: {protocol_name}")

        protocol_address = LENDING_PROTOCOLS[protocol_name]["pool"]
        token_address = TOKENS.get(token_symbol)

        if not token_address:
            raise ValueError(f"Unknown token: {token_symbol}")

        # Convert amount to wei
        amount_wei = parse_units(amount, decimals)

        # Initialize Diamond 3 contract
        diamond3 = Diamond3Contract(w3, DIAMOND3_PROXY)

        # Step 1: Approve Diamond 3 to spend tokens
        approve_token(w3, token_address, DIAMOND3_PROXY, amount_wei, account)

        # Step 2: Supply through Diamond 3
        console.print(f"[yellow]Supplying {amount} {token_symbol}...[/yellow]")

        tx = build_transaction(
            w3, account.address, MAX_GAS_PRICE_GWEI, MAX_PRIORITY_FEE_GWEI
        )

        supply_tx = diamond3.supply(
            protocol_address,
            token_address,
            amount_wei,
            account.address,
            0  # referral code
        ).build_transaction(tx)

        # Sign and send
        tx_hash = sign_and_send_transaction(w3, supply_tx, account.key.hex())
        receipt = wait_for_transaction(w3, tx_hash)

        if receipt["status"] == 1:
            console.print(f"[green]Successfully deposited {amount} {token_symbol}![/green]")
            console.print(f"[green]Transaction: {tx_hash}[/green]")
        else:
            console.print("[red]Deposit failed![/red]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise

if __name__ == "__main__":
    # Example: Deposit 1000 USDC to Aave V3
    deposit_to_protocol(
        protocol_name="aave_v3",
        token_symbol="USDC",
        amount=1000.0,
        decimals=6  # USDC has 6 decimals
    )
