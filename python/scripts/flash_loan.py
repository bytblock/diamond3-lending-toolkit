#!/usr/bin/env python3
"""Execute flash loans through Aave V3."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from web3 import Web3
from config import (
    get_web3, get_account, LENDING_PROTOCOLS, TOKENS,
    MAX_GAS_PRICE_GWEI, MAX_PRIORITY_FEE_GWEI
)
from utils.helpers import (
    parse_units, build_transaction, sign_and_send_transaction,
    wait_for_transaction, console
)
from utils.rpc import check_rpc_health

# Aave V3 Pool ABI for flash loans
AAVE_V3_FLASH_LOAN_ABI = [
    {
        "inputs": [
            {"internalType": "address", "name": "receiverAddress", "type": "address"},
            {"internalType": "address[]", "name": "assets", "type": "address[]"},
            {"internalType": "uint256[]", "name": "amounts", "type": "uint256[]"},
            {"internalType": "uint256[]", "name": "interestRateModes", "type": "uint256[]"},
            {"internalType": "address", "name": "onBehalfOf", "type": "address"},
            {"internalType": "bytes", "name": "params", "type": "bytes"},
            {"internalType": "uint16", "name": "referralCode", "type": "uint16"}
        ],
        "name": "flashLoan",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "address", "name": "receiverAddress", "type": "address"},
            {"internalType": "address[]", "name": "assets", "type": "address[]"},
            {"internalType": "uint256[]", "name": "amounts", "type": "uint256[]"},
            {"internalType": "bytes", "name": "params", "type": "bytes"},
            {"internalType": "uint16", "name": "referralCode", "type": "uint16"}
        ],
        "name": "flashLoanSimple",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
]

def execute_flash_loan(
    receiver_address: str,
    token_symbols: list,
    amounts: list,
    decimals: list,
    params: bytes = b"",
    simple: bool = False
):
    """
    Execute a flash loan from Aave V3.

    Args:
        receiver_address: Contract address that will receive the flash loan
        token_symbols: List of token symbols to borrow (e.g., ["USDC", "WETH"])
        amounts: List of amounts to borrow (human-readable)
        decimals: List of decimals for each token
        params: Additional parameters to pass to receiver contract
        simple: Use flashLoanSimple (single asset, no interest rate modes)

    Note: The receiver contract MUST implement IFlashLoanReceiver or IFlashLoanSimpleReceiver
    """
    try:
        # Initialize
        w3 = get_web3()
        check_rpc_health(w3)
        account = get_account(w3)

        console.print("[cyan]Preparing flash loan...[/cyan]")
        console.print(f"[cyan]Receiver contract: {receiver_address}[/cyan]")

        # Get token addresses
        assets = []
        amounts_wei = []

        for i, symbol in enumerate(token_symbols):
            token_address = TOKENS.get(symbol)
            if not token_address:
                raise ValueError(f"Unknown token: {symbol}")

            assets.append(token_address)
            amounts_wei.append(parse_units(amounts[i], decimals[i]))

            console.print(f"[cyan]Asset {i+1}: {amounts[i]} {symbol}[/cyan]")

        # Initialize Aave V3 Pool contract
        pool_address = LENDING_PROTOCOLS["aave_v3"]["pool"]
        pool_contract = w3.eth.contract(
            address=Web3.to_checksum_address(pool_address),
            abi=AAVE_V3_FLASH_LOAN_ABI
        )

        # Build transaction
        tx = build_transaction(
            w3, account.address, MAX_GAS_PRICE_GWEI, MAX_PRIORITY_FEE_GWEI
        )

        if simple and len(assets) == 1:
            # Use flashLoanSimple for single asset
            console.print("[yellow]Executing simple flash loan...[/yellow]")

            flash_loan_tx = pool_contract.functions.flashLoanSimple(
                Web3.to_checksum_address(receiver_address),
                assets,
                amounts_wei,
                params,
                0  # referral code
            ).build_transaction(tx)

        else:
            # Use flashLoan for multiple assets or complex scenarios
            console.print("[yellow]Executing flash loan...[/yellow]")

            # Interest rate modes (0 = no debt, 1 = stable, 2 = variable)
            # For standard flash loan arbitrage, use 0 (pay back in same transaction)
            interest_rate_modes = [0] * len(assets)

            flash_loan_tx = pool_contract.functions.flashLoan(
                Web3.to_checksum_address(receiver_address),
                assets,
                amounts_wei,
                interest_rate_modes,
                account.address,  # onBehalfOf
                params,
                0  # referral code
            ).build_transaction(tx)

        # Estimate gas (flash loans can be expensive)
        try:
            gas_estimate = w3.eth.estimate_gas(flash_loan_tx)
            flash_loan_tx["gas"] = int(gas_estimate * 1.3)  # 30% buffer
            console.print(f"[yellow]Estimated gas: {gas_estimate:,}[/yellow]")
        except Exception as e:
            console.print(f"[yellow]Gas estimation failed: {e}[/yellow]")
            console.print("[yellow]Using default gas limit: 1,000,000[/yellow]")
            flash_loan_tx["gas"] = 1000000

        # Sign and send
        tx_hash = sign_and_send_transaction(w3, flash_loan_tx, account.key.hex())
        receipt = wait_for_transaction(w3, tx_hash, timeout=300)  # 5 min timeout

        if receipt["status"] == 1:
            console.print("[green]Flash loan executed successfully![/green]")
            console.print(f"[green]Transaction: {tx_hash}[/green]")
            console.print(f"[green]Gas used: {receipt['gasUsed']:,}[/green]")
        else:
            console.print("[red]Flash loan failed![/red]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise

def calculate_flash_loan_premium(amount: float, premium_bps: int = 9) -> float:
    """
    Calculate flash loan premium.

    Args:
        amount: Loan amount
        premium_bps: Premium in basis points (default 9 = 0.09%)

    Returns:
        Premium amount
    """
    return amount * (premium_bps / 10000)

if __name__ == "__main__":
    console.print("[yellow]Flash Loan Script - Template[/yellow]")
    console.print("[yellow]This script requires a deployed receiver contract.[/yellow]")
    console.print("[yellow]The receiver must implement IFlashLoanReceiver or IFlashLoanSimpleReceiver.[/yellow]\n")

    # Example: Flash loan 1M USDC
    receiver_contract = "0x0000000000000000000000000000000000000000"  # Replace with your receiver contract
    token_symbols = ["USDC"]
    amounts = [1000000.0]  # 1M USDC
    decimals = [6]  # USDC decimals

    # Calculate premium
    premium = calculate_flash_loan_premium(amounts[0])
    console.print(f"[cyan]Flash loan amount: {amounts[0]:,.2f} {token_symbols[0]}[/cyan]")
    console.print(f"[cyan]Premium (0.09%): {premium:,.2f} {token_symbols[0]}[/cyan]")
    console.print(f"[cyan]Total to repay: {amounts[0] + premium:,.2f} {token_symbols[0]}[/cyan]\n")

    if receiver_contract == "0x0000000000000000000000000000000000000000":
        console.print("[red]Error: Please set your receiver contract address![/red]")
        sys.exit(1)

    # Uncomment to execute
    # execute_flash_loan(
    #     receiver_address=receiver_contract,
    #     token_symbols=token_symbols,
    #     amounts=amounts,
    #     decimals=decimals,
    #     params=b"",  # Custom params for your receiver contract
    #     simple=True  # Use simple flash loan for single asset
    # )
