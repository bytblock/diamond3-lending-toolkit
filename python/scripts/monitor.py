#!/usr/bin/env python3
"""Monitor lending positions and health factors across protocols."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from web3 import Web3
from config import (
    get_web3, get_account, LENDING_PROTOCOLS, TOKENS,
    HEALTH_FACTOR_WARNING_THRESHOLD, HEALTH_FACTOR_CRITICAL_THRESHOLD
)
from contracts.aave_v3 import AaveV3Protocol
from contracts.compound_v3 import CompoundV3Protocol
from utils.helpers import console, format_units
from utils.rpc import check_rpc_health
from rich.table import Table
import time
from datetime import datetime

def monitor_aave_v3(w3: Web3, account_address: str) -> dict:
    """Monitor Aave V3 position."""
    try:
        aave = AaveV3Protocol(
            w3,
            LENDING_PROTOCOLS["aave_v3"]["pool"],
            LENDING_PROTOCOLS["aave_v3"]["pool_data_provider"]
        )

        account_data = aave.get_user_account_data(account_address)
        return {
            "protocol": "Aave V3",
            "total_collateral": account_data["total_collateral_usd"],
            "total_debt": account_data["total_debt_usd"],
            "available_borrows": account_data["available_borrows_usd"],
            "health_factor": account_data["health_factor"],
            "ltv": account_data["ltv"],
        }
    except Exception as e:
        console.print(f"[red]Error monitoring Aave V3: {e}[/red]")
        return None

def monitor_compound_v3_usdc(w3: Web3, account_address: str) -> dict:
    """Monitor Compound V3 USDC position."""
    try:
        compound = CompoundV3Protocol(
            w3,
            LENDING_PROTOCOLS["compound_v3"]["usdc"]
        )

        position = compound.get_user_position(account_address)
        supply_usd = format_units(position["supply_balance"], 6)  # USDC decimals
        borrow_usd = format_units(position["borrow_balance"], 6)

        return {
            "protocol": "Compound V3 USDC",
            "supply_balance": supply_usd,
            "borrow_balance": borrow_usd,
            "is_liquidatable": position["is_liquidatable"],
            "supply_apy": position["supply_apy"],
            "borrow_apy": position["borrow_apy"],
        }
    except Exception as e:
        console.print(f"[red]Error monitoring Compound V3: {e}[/red]")
        return None

def display_positions(positions: list):
    """Display all positions in a table."""
    table = Table(title="Lending Positions", show_header=True)

    table.add_column("Protocol", style="cyan")
    table.add_column("Collateral (USD)", style="green")
    table.add_column("Debt (USD)", style="yellow")
    table.add_column("Health Factor", style="magenta")
    table.add_column("Status", style="bold")

    for pos in positions:
        if pos is None:
            continue

        if "health_factor" in pos:
            # Aave-style position
            health_factor = pos["health_factor"]
            status = get_health_status(health_factor)

            table.add_row(
                pos["protocol"],
                f"${pos['total_collateral']:.2f}",
                f"${pos['total_debt']:.2f}",
                f"{health_factor:.4f}",
                status
            )
        elif "is_liquidatable" in pos:
            # Compound-style position
            status = "[red]LIQUIDATABLE[/red]" if pos["is_liquidatable"] else "[green]HEALTHY[/green]"

            table.add_row(
                pos["protocol"],
                f"${pos['supply_balance']:.2f}",
                f"${pos['borrow_balance']:.2f}",
                "N/A",
                status
            )

    console.print(table)

def get_health_status(health_factor: float) -> str:
    """Get health status based on health factor."""
    if health_factor == float("inf"):
        return "[green]NO DEBT[/green]"
    elif health_factor >= HEALTH_FACTOR_WARNING_THRESHOLD:
        return "[green]HEALTHY[/green]"
    elif health_factor >= HEALTH_FACTOR_CRITICAL_THRESHOLD:
        return "[yellow]WARNING[/yellow]"
    else:
        return "[red]CRITICAL[/red]"

def monitor_positions(account_address: str, continuous: bool = False, interval: int = 60):
    """
    Monitor lending positions.

    Args:
        account_address: Address to monitor
        continuous: If True, monitor continuously
        interval: Update interval in seconds (for continuous mode)
    """
    try:
        w3 = get_web3()
        check_rpc_health(w3)

        console.print(f"[cyan]Monitoring positions for: {account_address}[/cyan]\n")

        while True:
            console.print(f"[yellow]Update: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/yellow]")

            positions = []

            # Monitor Aave V3
            aave_position = monitor_aave_v3(w3, account_address)
            if aave_position:
                positions.append(aave_position)

            # Monitor Compound V3 USDC
            compound_position = monitor_compound_v3_usdc(w3, account_address)
            if compound_position:
                positions.append(compound_position)

            # Display all positions
            display_positions(positions)

            # Check for alerts
            for pos in positions:
                if pos is None:
                    continue

                if "health_factor" in pos:
                    hf = pos["health_factor"]
                    if hf != float("inf") and hf < HEALTH_FACTOR_CRITICAL_THRESHOLD:
                        console.print(f"\n[red]ALERT: {pos['protocol']} health factor is CRITICAL: {hf:.4f}[/red]")
                        console.print("[red]Consider repaying debt or adding collateral immediately![/red]\n")
                    elif hf != float("inf") and hf < HEALTH_FACTOR_WARNING_THRESHOLD:
                        console.print(f"\n[yellow]Warning: {pos['protocol']} health factor is low: {hf:.4f}[/yellow]\n")

                if "is_liquidatable" in pos and pos["is_liquidatable"]:
                    console.print(f"\n[red]ALERT: {pos['protocol']} position is LIQUIDATABLE![/red]")
                    console.print("[red]Take action immediately![/red]\n")

            if not continuous:
                break

            console.print(f"[cyan]Next update in {interval} seconds...[/cyan]\n")
            time.sleep(interval)

    except KeyboardInterrupt:
        console.print("\n[yellow]Monitoring stopped by user[/yellow]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise

if __name__ == "__main__":
    # Get account from environment
    try:
        w3 = get_web3()
        account = get_account(w3)
        account_address = account.address
    except Exception as e:
        console.print(f"[red]Error getting account: {e}[/red]")
        console.print("[yellow]Please set PRIVATE_KEY in .env file[/yellow]")
        sys.exit(1)

    # Monitor positions
    # Set continuous=True for continuous monitoring
    monitor_positions(
        account_address=account_address,
        continuous=False,  # Set to True for continuous monitoring
        interval=60  # Update every 60 seconds
    )
