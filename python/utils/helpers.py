"""Utility helper functions."""

from typing import Dict, Any, Optional
from web3 import Web3
from web3.types import TxReceipt
from rich.console import Console
from rich.table import Table
import time

console = Console()

def format_units(amount: int, decimals: int = 18) -> float:
    """Convert wei to human-readable format."""
    return amount / (10 ** decimals)

def parse_units(amount: float, decimals: int = 18) -> int:
    """Convert human-readable amount to wei."""
    return int(amount * (10 ** decimals))

def wait_for_transaction(w3: Web3, tx_hash: str, timeout: int = 120) -> TxReceipt:
    """Wait for transaction confirmation."""
    console.print(f"[yellow]Waiting for transaction: {tx_hash}[/yellow]")

    try:
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=timeout)

        if receipt["status"] == 1:
            console.print(f"[green]Transaction successful![/green]")
            console.print(f"[green]Gas used: {receipt['gasUsed']:,}[/green]")
        else:
            console.print(f"[red]Transaction failed![/red]")

        return receipt
    except Exception as e:
        console.print(f"[red]Error waiting for transaction: {e}[/red]")
        raise

def estimate_gas_with_buffer(w3: Web3, transaction: Dict[str, Any], buffer: float = 1.2) -> int:
    """Estimate gas with buffer."""
    try:
        gas_estimate = w3.eth.estimate_gas(transaction)
        return int(gas_estimate * buffer)
    except Exception as e:
        console.print(f"[yellow]Gas estimation failed: {e}[/yellow]")
        return 500000  # Default fallback

def build_transaction(
    w3: Web3,
    account_address: str,
    max_gas_price_gwei: int = 50,
    max_priority_fee_gwei: int = 2,
    nonce: Optional[int] = None,
) -> Dict[str, Any]:
    """Build transaction parameters."""
    if nonce is None:
        nonce = w3.eth.get_transaction_count(account_address)

    return {
        "from": account_address,
        "nonce": nonce,
        "maxFeePerGas": w3.to_wei(max_gas_price_gwei, "gwei"),
        "maxPriorityFeePerGas": w3.to_wei(max_priority_fee_gwei, "gwei"),
        "chainId": w3.eth.chain_id,
    }

def sign_and_send_transaction(
    w3: Web3,
    transaction: Dict[str, Any],
    private_key: str,
) -> str:
    """Sign and send transaction."""
    try:
        # Estimate gas if not provided
        if "gas" not in transaction:
            transaction["gas"] = estimate_gas_with_buffer(w3, transaction)

        # Sign transaction
        signed_txn = w3.eth.account.sign_transaction(transaction, private_key)

        # Send transaction
        tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)

        console.print(f"[cyan]Transaction sent: {tx_hash.hex()}[/cyan]")

        return tx_hash.hex()
    except Exception as e:
        console.print(f"[red]Transaction failed: {e}[/red]")
        raise

def display_position_table(position_data: Dict[str, Any]):
    """Display position information in a table."""
    table = Table(title="Lending Position")

    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")

    for key, value in position_data.items():
        table.add_row(key, str(value))

    console.print(table)

def calculate_health_factor(
    total_collateral_eth: float,
    total_debt_eth: float,
    liquidation_threshold: float,
) -> float:
    """Calculate health factor."""
    if total_debt_eth == 0:
        return float("inf")

    return (total_collateral_eth * liquidation_threshold) / total_debt_eth

def format_token_amount(amount: int, decimals: int, symbol: str) -> str:
    """Format token amount with symbol."""
    formatted = format_units(amount, decimals)
    return f"{formatted:,.6f} {symbol}"
