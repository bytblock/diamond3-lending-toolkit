#!/usr/bin/env python3
"""Liquidate undercollateralized positions through Diamond 3."""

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
from contracts.compound_v3 import CompoundV3Protocol
from utils.helpers import (
    parse_units, build_transaction, sign_and_send_transaction,
    wait_for_transaction, console, format_units, display_position_table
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

    console.print(f"[yellow]Approving tokens for liquidation...[/yellow]")

    tx = build_transaction(
        w3, account.address, MAX_GAS_PRICE_GWEI, MAX_PRIORITY_FEE_GWEI
    )

    approve_tx = token_contract.functions.approve(
        spender, amount
    ).build_transaction(tx)

    tx_hash = sign_and_send_transaction(w3, approve_tx, account.key.hex())
    receipt = wait_for_transaction(w3, tx_hash)

    if receipt["status"] == 1:
        console.print("[green]Token approved![/green]")
    else:
        raise Exception("Token approval failed")

def check_liquidation_opportunity(
    w3: Web3,
    protocol_name: str,
    user_address: str
) -> dict:
    """
    Check if a user is liquidatable and calculate potential profit.

    Returns:
        dict with liquidation info or None if not liquidatable
    """
    try:
        if protocol_name == "aave_v3":
            aave = AaveV3Protocol(
                w3,
                LENDING_PROTOCOLS["aave_v3"]["pool"],
                LENDING_PROTOCOLS["aave_v3"]["pool_data_provider"]
            )

            account_data = aave.get_user_account_data(user_address)

            if account_data["health_factor"] < 1.0:
                console.print(f"[green]Liquidation opportunity found![/green]")
                console.print(f"[green]Health factor: {account_data['health_factor']:.4f}[/green]")
                console.print(f"[green]Total debt: ${account_data['total_debt_usd']:.2f}[/green]")
                console.print(f"[green]Total collateral: ${account_data['total_collateral_usd']:.2f}[/green]")

                return {
                    "liquidatable": True,
                    "health_factor": account_data["health_factor"],
                    "total_debt": account_data["total_debt_usd"],
                    "total_collateral": account_data["total_collateral_usd"],
                }
            else:
                console.print(f"[yellow]Position is healthy (HF: {account_data['health_factor']:.4f})[/yellow]")
                return {"liquidatable": False}

        elif protocol_name == "compound_v3":
            compound = CompoundV3Protocol(
                w3,
                LENDING_PROTOCOLS["compound_v3"]["usdc"]
            )

            is_liquidatable = compound.is_liquidatable(user_address)

            if is_liquidatable:
                console.print("[green]Compound V3 position is liquidatable![/green]")
                return {"liquidatable": True}
            else:
                console.print("[yellow]Compound V3 position is healthy[/yellow]")
                return {"liquidatable": False}

    except Exception as e:
        console.print(f"[red]Error checking liquidation: {e}[/red]")
        return None

def liquidate_position(
    protocol_name: str,
    user_address: str,
    collateral_symbol: str,
    debt_symbol: str,
    debt_amount: float,
    decimals: int = 18,
    receive_atoken: bool = False,
    dry_run: bool = True
):
    """
    Liquidate an undercollateralized position via Diamond 3.

    Args:
        protocol_name: Protocol name (aave_v3, compound_v3, spark)
        user_address: Address of the user to liquidate
        collateral_symbol: Symbol of collateral asset to seize
        debt_symbol: Symbol of debt asset to repay
        debt_amount: Amount of debt to repay (in human-readable format)
        decimals: Debt token decimals
        receive_atoken: Receive aToken instead of underlying (Aave only)
        dry_run: If True, only simulate (don't execute)

    Note: Max liquidation is typically 50% of user's debt
    """
    try:
        # Initialize
        w3 = get_web3()
        check_rpc_health(w3)
        account = get_account(w3)

        console.print(f"[cyan]Liquidation Details:[/cyan]")
        console.print(f"[cyan]Target: {user_address}[/cyan]")
        console.print(f"[cyan]Protocol: {protocol_name}[/cyan]")
        console.print(f"[cyan]Debt to repay: {debt_amount} {debt_symbol}[/cyan]")
        console.print(f"[cyan]Collateral to seize: {collateral_symbol}[/cyan]")

        # Check if position is liquidatable
        liquidation_info = check_liquidation_opportunity(w3, protocol_name, user_address)

        if not liquidation_info or not liquidation_info.get("liquidatable"):
            console.print("[yellow]Position is not liquidatable. Aborting.[/yellow]")
            return

        if dry_run:
            console.print("[yellow]DRY RUN MODE - Not executing liquidation[/yellow]")
            return

        # Get addresses
        if protocol_name not in LENDING_PROTOCOLS:
            raise ValueError(f"Unknown protocol: {protocol_name}")

        protocol_address = LENDING_PROTOCOLS[protocol_name]["pool"]
        collateral_address = TOKENS.get(collateral_symbol)
        debt_address = TOKENS.get(debt_symbol)

        if not collateral_address or not debt_address:
            raise ValueError("Unknown token symbol")

        # Convert amount to wei
        debt_amount_wei = parse_units(debt_amount, decimals)

        # Initialize Diamond 3 contract
        diamond3 = Diamond3Contract(w3, DIAMOND3_PROXY)

        # Step 1: Approve Diamond 3 to spend debt tokens
        approve_token(w3, debt_address, DIAMOND3_PROXY, debt_amount_wei, account)

        # Step 2: Execute liquidation
        console.print("[yellow]Executing liquidation...[/yellow]")

        tx = build_transaction(
            w3, account.address, MAX_GAS_PRICE_GWEI, MAX_PRIORITY_FEE_GWEI
        )

        liquidation_tx = diamond3.liquidation_call(
            protocol_address,
            collateral_address,
            debt_address,
            user_address,
            debt_amount_wei,
            receive_atoken
        ).build_transaction(tx)

        # Estimate gas
        try:
            gas_estimate = w3.eth.estimate_gas(liquidation_tx)
            liquidation_tx["gas"] = int(gas_estimate * 1.3)
            console.print(f"[yellow]Estimated gas: {gas_estimate:,}[/yellow]")
        except Exception as e:
            console.print(f"[yellow]Gas estimation failed: {e}[/yellow]")
            console.print("[yellow]Using default gas: 500,000[/yellow]")
            liquidation_tx["gas"] = 500000

        # Sign and send
        tx_hash = sign_and_send_transaction(w3, liquidation_tx, account.key.hex())
        receipt = wait_for_transaction(w3, tx_hash, timeout=180)

        if receipt["status"] == 1:
            console.print("[green]Liquidation successful![/green]")
            console.print(f"[green]Transaction: {tx_hash}[/green]")
            console.print(f"[green]Gas used: {receipt['gasUsed']:,}[/green]")

            # Calculate profit (simplified)
            liquidation_bonus = 0.05  # 5% typical bonus
            repaid_value = debt_amount
            seized_value = debt_amount * (1 + liquidation_bonus)
            profit = seized_value - repaid_value

            console.print(f"\n[green]Estimated profit: ${profit:.2f}[/green]")
        else:
            console.print("[red]Liquidation failed![/red]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise

if __name__ == "__main__":
    console.print("[yellow]Liquidation Script - Handle with care![/yellow]")
    console.print("[yellow]Always run in dry_run mode first.[/yellow]\n")

    # Example: Check and liquidate an Aave V3 position
    target_user = "0x0000000000000000000000000000000000000000"  # Replace with target address

    if target_user == "0x0000000000000000000000000000000000000000":
        console.print("[red]Please set a target user address[/red]")
        sys.exit(1)

    # First, check the position
    w3 = get_web3()
    liquidation_info = check_liquidation_opportunity(w3, "aave_v3", target_user)

    if liquidation_info and liquidation_info.get("liquidatable"):
        # Uncomment to execute liquidation
        # liquidate_position(
        #     protocol_name="aave_v3",
        #     user_address=target_user,
        #     collateral_symbol="WETH",
        #     debt_symbol="USDC",
        #     debt_amount=1000.0,  # Repay up to 50% of debt
        #     decimals=6,  # USDC decimals
        #     receive_atoken=False,
        #     dry_run=True  # Set to False to execute
        # )
        pass
