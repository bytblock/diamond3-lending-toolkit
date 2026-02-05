#!/usr/bin/env python3
"""Borrow assets from lending protocols via Diamond 3."""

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

# Interest rate modes
INTEREST_RATE_MODE_STABLE = 1
INTEREST_RATE_MODE_VARIABLE = 2

def borrow_from_protocol(
    protocol_name: str,
    token_symbol: str,
    amount: float,
    decimals: int = 18,
    interest_rate_mode: int = INTEREST_RATE_MODE_VARIABLE,
    check_health_factor: bool = True
):
    """
    Borrow tokens from lending protocol via Diamond 3.

    Args:
        protocol_name: Protocol name (aave_v3, compound_v3, spark, morpho)
        token_symbol: Token symbol (USDC, WETH, DAI, etc.)
        amount: Amount to borrow (in human-readable format)
        decimals: Token decimals (default 18, USDC/USDT = 6)
        interest_rate_mode: 1 for stable, 2 for variable (Aave only)
        check_health_factor: Check health factor before borrowing
    """
    try:
        # Initialize
        w3 = get_web3()
        check_rpc_health(w3)
        account = get_account(w3)

        console.print(f"[cyan]Borrowing {amount} {token_symbol} from {protocol_name}...[/cyan]")
        console.print(f"[cyan]Account: {account.address}[/cyan]")

        # Get addresses
        if protocol_name not in LENDING_PROTOCOLS:
            raise ValueError(f"Unknown protocol: {protocol_name}")

        protocol_address = LENDING_PROTOCOLS[protocol_name]["pool"]
        token_address = TOKENS.get(token_symbol)

        if not token_address:
            raise ValueError(f"Unknown token: {token_symbol}")

        # Convert amount to wei
        amount_wei = parse_units(amount, decimals)

        # Check health factor before borrowing (Aave V3 only)
        if check_health_factor and protocol_name == "aave_v3":
            aave = AaveV3Protocol(
                w3,
                LENDING_PROTOCOLS["aave_v3"]["pool"],
                LENDING_PROTOCOLS["aave_v3"]["pool_data_provider"]
            )

            account_data = aave.get_user_account_data(account.address)
            console.print("\n[yellow]Current Position:[/yellow]")
            display_position_table(account_data)

            if account_data["health_factor"] < 1.5:
                console.print("[red]Warning: Health factor is below 1.5![/red]")
                response = input("Continue anyway? (yes/no): ")
                if response.lower() != "yes":
                    console.print("[yellow]Borrow cancelled.[/yellow]")
                    return

        # Initialize Diamond 3 contract
        diamond3 = Diamond3Contract(w3, DIAMOND3_PROXY)

        # Borrow through Diamond 3
        console.print(f"[yellow]Borrowing {amount} {token_symbol}...[/yellow]")

        tx = build_transaction(
            w3, account.address, MAX_GAS_PRICE_GWEI, MAX_PRIORITY_FEE_GWEI
        )

        borrow_tx = diamond3.borrow(
            protocol_address,
            token_address,
            amount_wei,
            interest_rate_mode,
            account.address,
            0  # referral code
        ).build_transaction(tx)

        # Sign and send
        tx_hash = sign_and_send_transaction(w3, borrow_tx, account.key.hex())
        receipt = wait_for_transaction(w3, tx_hash)

        if receipt["status"] == 1:
            console.print(f"[green]Successfully borrowed {amount} {token_symbol}![/green]")
            console.print(f"[green]Transaction: {tx_hash}[/green]")

            # Show updated health factor
            if protocol_name == "aave_v3":
                aave = AaveV3Protocol(
                    w3,
                    LENDING_PROTOCOLS["aave_v3"]["pool"],
                    LENDING_PROTOCOLS["aave_v3"]["pool_data_provider"]
                )
                account_data = aave.get_user_account_data(account.address)
                console.print("\n[yellow]Updated Position:[/yellow]")
                display_position_table(account_data)
        else:
            console.print("[red]Borrow failed![/red]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise

if __name__ == "__main__":
    # Example: Borrow 0.5 ETH from Aave V3
    borrow_from_protocol(
        protocol_name="aave_v3",
        token_symbol="WETH",
        amount=0.5,
        decimals=18,
        interest_rate_mode=INTEREST_RATE_MODE_VARIABLE,
        check_health_factor=True
    )
