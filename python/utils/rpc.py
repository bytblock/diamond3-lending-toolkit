"""RPC utility functions for reliable blockchain interactions."""

from typing import Any, Optional
from web3 import Web3
from web3.exceptions import TimeExhausted
import time
from rich.console import Console

console = Console()

class RPCError(Exception):
    """Custom RPC error."""
    pass

def retry_rpc_call(
    func,
    max_retries: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
):
    """Retry RPC call with exponential backoff."""
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries - 1:
                console.print(f"[red]RPC call failed after {max_retries} attempts: {e}[/red]")
                raise RPCError(f"RPC call failed: {e}")

            wait_time = delay * (backoff ** attempt)
            console.print(f"[yellow]RPC call failed (attempt {attempt + 1}/{max_retries}), retrying in {wait_time}s...[/yellow]")
            time.sleep(wait_time)

def get_block_number(w3: Web3) -> int:
    """Get current block number with retry."""
    return retry_rpc_call(lambda: w3.eth.block_number)

def get_balance(w3: Web3, address: str) -> int:
    """Get ETH balance with retry."""
    return retry_rpc_call(lambda: w3.eth.get_balance(address))

def get_token_balance(contract, address: str) -> int:
    """Get ERC20 token balance with retry."""
    return retry_rpc_call(lambda: contract.functions.balanceOf(address).call())

def call_contract_function(func, *args, **kwargs):
    """Call contract function with retry."""
    return retry_rpc_call(lambda: func(*args, **kwargs).call())

def estimate_gas_safe(w3: Web3, transaction: dict) -> Optional[int]:
    """Estimate gas with error handling."""
    try:
        return retry_rpc_call(lambda: w3.eth.estimate_gas(transaction))
    except Exception as e:
        console.print(f"[yellow]Gas estimation failed: {e}[/yellow]")
        return None

def get_transaction_receipt(w3: Web3, tx_hash: str, timeout: int = 120):
    """Get transaction receipt with retry."""
    return retry_rpc_call(
        lambda: w3.eth.wait_for_transaction_receipt(tx_hash, timeout=timeout)
    )

def check_rpc_health(w3: Web3) -> bool:
    """Check RPC connection health."""
    try:
        block_number = get_block_number(w3)
        console.print(f"[green]RPC connected - Current block: {block_number:,}[/green]")
        return True
    except Exception as e:
        console.print(f"[red]RPC health check failed: {e}[/red]")
        return False
