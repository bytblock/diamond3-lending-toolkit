#!/usr/bin/env python3
"""Withdraw supplied assets from lending protocols via Diamond 3."""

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

# Max uint256 for withdrawing all
MAX_UINT256 = 2**256 - 1

def withdraw_from_protocol(
    protocol_name: str,
    token_symbol: str,
    amount: float,
    decimals: int = 18,
    withdraw_all: bool = False,
    check_health_factor: bool = True
):
    """
    Withdraw supplied tokens from lending protocol via Diamond 3.

    Args:
        protocol_name: Protocol name (aave_v3, compound_v3, spark, morpho)
        token_symbol: Token symbol (USDC, WETH, DAI, etc.)
        amount: Amount to withdraw (in human-readable format)
        decimals: Token decimals (default 18, USDC/USDT = 6)
        withdraw_all: Withdraw full balance (uses max uint256)
        check_health_factor: Check health factor after withdrawal
    """
    try:
        # Initialize
        w3 = get_web3()
        check_rpc_health(w3)
        account = get_account(w3)

        console.print(f"[cyan]Withdrawing {amount if not withdraw_all else 'ALL'} {token_symbol} from {protocol_name}...[/cyan]")
        console.print(f"[cyan]Account: {account.address}[/cyan]")

        # Get addresses
        if protocol_name not in LENDING_PROTOCOLS:
            raise ValueError(f"Unknown protocol: {protocol_name}")

        protocol_address = LENDING_PROTOCOLS[protocol_name]["pool"]
        token_address = TOKENS.get(token_symbol)

        if not token_address:
            raise ValueError(f"Unknown token: {token_symbol}")

        # Convert amount to wei
        amount_wei = MAX_UINT256 if withdraw_all else parse_units(amount, decimals)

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

            # Warn if withdrawing collateral with active debt
            if account_data["total_debt_usd"] > 0:
                console.print("[yellow]Warning: You have active debt. Withdrawing collateral may affect your health factor.[/yellow]")

        # Initialize Diamond 3 contract
        diamond3 = Diamond3Contract(w3, DIAMOND3_PROXY)

        # Withdraw through Diamond 3
        console.print(f"[yellow]Withdrawing {amount if not withdraw_all else 'ALL'} {token_symbol}...[/yellow]")

        tx = build_transaction(
            w3, account.address, MAX_GAS_PRICE_GWEI, MAX_PRIORITY_FEE_GWEI
        )

        withdraw_tx = diamond3.withdraw(
            protocol_address,
            token_address,
            amount_wei,
            account.address
        ).build_transaction(tx)

        # Sign and send
        tx_hash = sign_and_send_transaction(w3, withdraw_tx, account.key.hex())
        receipt = wait_for_transaction(w3, tx_hash)

        if receipt["status"] == 1:
            console.print(f"[green]Successfully withdrew {amount if not withdraw_all else 'ALL'} {token_symbol}![/green]")
            console.print(f"[green]Transaction: {tx_hash}[/green]")

            # Show updated health factor
            if check_health_factor and protocol_name == "aave_v3":
                account_data = aave.get_user_account_data(account.address)
                console.print("\n[yellow]Updated Position:[/yellow]")
                display_position_table(account_data)

                if account_data["health_factor"] < 1.5:
                    console.print("[red]Warning: Health factor is below 1.5![/red]")
        else:
            console.print("[red]Withdrawal failed![/red]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise

if __name__ == "__main__":
    # Example: Withdraw 500 USDC from Aave V3
    withdraw_from_protocol(
        protocol_name="aave_v3",
        token_symbol="USDC",
        amount=500.0,
        decimals=6,
        withdraw_all=False,  # Set True to withdraw all
        check_health_factor=True
    )
