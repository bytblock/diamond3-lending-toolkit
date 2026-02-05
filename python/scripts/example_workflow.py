#!/usr/bin/env python3
"""
Example Workflow: Complete lending cycle demonstration

This script demonstrates:
1. Deposit USDC to Aave V3
2. Enable as collateral
3. Borrow WETH
4. Monitor position
5. Repay WETH
6. Withdraw USDC

IMPORTANT: Set DRY_RUN=True for testing!
"""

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
import time

# Configuration
DRY_RUN = True  # Set to False to execute real transactions
USDC_DEPOSIT_AMOUNT = 1000.0  # $1000 USDC
WETH_BORROW_AMOUNT = 0.3  # 0.3 ETH

def execute_workflow():
    """Execute complete lending workflow."""
    try:
        # Initialize
        console.print("[bold cyan]Diamond 3 Lending Toolkit - Example Workflow[/bold cyan]")
        console.print("[yellow]DRY_RUN mode: {}[/yellow]\n".format(DRY_RUN))

        w3 = get_web3()
        check_rpc_health(w3)
        account = get_account(w3)

        console.print(f"[cyan]Account: {account.address}[/cyan]")
        console.print(f"[cyan]ETH Balance: {w3.from_wei(w3.eth.get_balance(account.address), 'ether'):.4f} ETH[/cyan]\n")

        # Initialize contracts
        diamond3 = Diamond3Contract(w3, DIAMOND3_PROXY)
        aave = AaveV3Protocol(
            w3,
            LENDING_PROTOCOLS["aave_v3"]["pool"],
            LENDING_PROTOCOLS["aave_v3"]["pool_data_provider"]
        )

        protocol_address = LENDING_PROTOCOLS["aave_v3"]["pool"]
        usdc_address = TOKENS["USDC"]
        weth_address = TOKENS["WETH"]

        # Step 1: Check initial position
        console.print("\n[bold]Step 1: Check Initial Position[/bold]")
        initial_data = aave.get_user_account_data(account.address)
        display_position_table(initial_data)

        if DRY_RUN:
            console.print("[yellow]DRY_RUN: Simulating workflow...[/yellow]\n")
            console.print("[green]Step 2: Would deposit {} USDC[/green]".format(USDC_DEPOSIT_AMOUNT))
            console.print("[green]Step 3: Would borrow {} WETH[/green]".format(WETH_BORROW_AMOUNT))
            console.print("[green]Step 4: Would repay {} WETH[/green]".format(WETH_BORROW_AMOUNT))
            console.print("[green]Step 5: Would withdraw {} USDC[/green]".format(USDC_DEPOSIT_AMOUNT))
            console.print("\n[bold yellow]Set DRY_RUN=False to execute real transactions[/bold yellow]")
            return

        # Step 2: Deposit USDC
        console.print("\n[bold]Step 2: Deposit USDC[/bold]")
        console.print(f"Depositing {USDC_DEPOSIT_AMOUNT} USDC...")

        # Approve USDC
        usdc_amount = parse_units(USDC_DEPOSIT_AMOUNT, 6)
        # Approval code here...

        # Deposit via Diamond 3
        tx = build_transaction(w3, account.address, MAX_GAS_PRICE_GWEI, MAX_PRIORITY_FEE_GWEI)
        deposit_tx = diamond3.supply(
            protocol_address,
            usdc_address,
            usdc_amount,
            account.address,
            0
        ).build_transaction(tx)

        tx_hash = sign_and_send_transaction(w3, deposit_tx, account.key.hex())
        wait_for_transaction(w3, tx_hash)

        console.print("[green]USDC deposited successfully![/green]")
        time.sleep(5)  # Wait for state update

        # Check position
        position_data = aave.get_user_account_data(account.address)
        display_position_table(position_data)

        # Step 3: Borrow WETH
        console.print("\n[bold]Step 3: Borrow WETH[/bold]")
        console.print(f"Borrowing {WETH_BORROW_AMOUNT} WETH...")

        weth_amount = parse_units(WETH_BORROW_AMOUNT, 18)

        tx = build_transaction(w3, account.address, MAX_GAS_PRICE_GWEI, MAX_PRIORITY_FEE_GWEI)
        borrow_tx = diamond3.borrow(
            protocol_address,
            weth_address,
            weth_amount,
            2,  # Variable interest rate
            account.address,
            0
        ).build_transaction(tx)

        tx_hash = sign_and_send_transaction(w3, borrow_tx, account.key.hex())
        wait_for_transaction(w3, tx_hash)

        console.print("[green]WETH borrowed successfully![/green]")
        time.sleep(5)

        # Check position
        position_data = aave.get_user_account_data(account.address)
        display_position_table(position_data)

        # Step 4: Monitor for a bit
        console.print("\n[bold]Step 4: Monitor Position[/bold]")
        console.print("Monitoring for 30 seconds...")

        for i in range(6):
            time.sleep(5)
            position_data = aave.get_user_account_data(account.address)
            console.print(f"[cyan]Check {i+1}/6 - Health Factor: {position_data['health_factor']:.4f}[/cyan]")

        # Step 5: Repay WETH
        console.print("\n[bold]Step 5: Repay WETH[/bold]")
        console.print(f"Repaying {WETH_BORROW_AMOUNT} WETH...")

        # Approval code here...

        tx = build_transaction(w3, account.address, MAX_GAS_PRICE_GWEI, MAX_PRIORITY_FEE_GWEI)
        repay_tx = diamond3.repay(
            protocol_address,
            weth_address,
            weth_amount,
            2,  # Variable interest rate
            account.address
        ).build_transaction(tx)

        tx_hash = sign_and_send_transaction(w3, repay_tx, account.key.hex())
        wait_for_transaction(w3, tx_hash)

        console.print("[green]WETH repaid successfully![/green]")
        time.sleep(5)

        # Check position
        position_data = aave.get_user_account_data(account.address)
        display_position_table(position_data)

        # Step 6: Withdraw USDC
        console.print("\n[bold]Step 6: Withdraw USDC[/bold]")
        console.print(f"Withdrawing {USDC_DEPOSIT_AMOUNT} USDC...")

        tx = build_transaction(w3, account.address, MAX_GAS_PRICE_GWEI, MAX_PRIORITY_FEE_GWEI)
        withdraw_tx = diamond3.withdraw(
            protocol_address,
            usdc_address,
            usdc_amount,
            account.address
        ).build_transaction(tx)

        tx_hash = sign_and_send_transaction(w3, withdraw_tx, account.key.hex())
        wait_for_transaction(w3, tx_hash)

        console.print("[green]USDC withdrawn successfully![/green]")

        # Final position check
        console.print("\n[bold]Final Position[/bold]")
        final_data = aave.get_user_account_data(account.address)
        display_position_table(final_data)

        console.print("\n[bold green]Workflow completed successfully! ✅[/bold green]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise

if __name__ == "__main__":
    execute_workflow()
