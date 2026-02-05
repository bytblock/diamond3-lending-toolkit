"""Compound V3 protocol interaction module."""

from typing import Dict, Any
from web3 import Web3
from web3.contract import Contract
from ..utils.helpers import format_units, console
from ..utils.rpc import call_contract_function

# Minimal Compound V3 Comet ABI
COMPOUND_V3_COMET_ABI = [
    {
        "inputs": [{"internalType": "address", "name": "account", "type": "address"}],
        "name": "borrowBalanceOf",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "address", "name": "account", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "address", "name": "account", "type": "address"}],
        "name": "collateralBalanceOf",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "address", "name": "account", "type": "address"}],
        "name": "isLiquidatable",
        "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "getUtilization",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "getSupplyRate",
        "outputs": [{"internalType": "uint64", "name": "", "type": "uint64"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "getBorrowRate",
        "outputs": [{"internalType": "uint64", "name": "", "type": "uint64"}],
        "stateMutability": "view",
        "type": "function"
    },
]

class CompoundV3Protocol:
    """Wrapper for Compound V3 protocol interactions."""

    def __init__(self, w3: Web3, comet_address: str):
        """Initialize Compound V3 protocol."""
        self.w3 = w3
        self.comet: Contract = w3.eth.contract(
            address=Web3.to_checksum_address(comet_address),
            abi=COMPOUND_V3_COMET_ABI
        )
        self.address = comet_address

    def get_borrow_balance(self, account: str) -> int:
        """Get borrow balance for account."""
        try:
            return call_contract_function(
                self.comet.functions.borrowBalanceOf,
                Web3.to_checksum_address(account)
            )
        except Exception as e:
            console.print(f"[red]Error getting borrow balance: {e}[/red]")
            raise

    def get_supply_balance(self, account: str) -> int:
        """Get supply balance for account."""
        try:
            return call_contract_function(
                self.comet.functions.balanceOf,
                Web3.to_checksum_address(account)
            )
        except Exception as e:
            console.print(f"[red]Error getting supply balance: {e}[/red]")
            raise

    def get_collateral_balance(self, account: str) -> int:
        """Get collateral balance for account."""
        try:
            return call_contract_function(
                self.comet.functions.collateralBalanceOf,
                Web3.to_checksum_address(account)
            )
        except Exception as e:
            console.print(f"[red]Error getting collateral balance: {e}[/red]")
            raise

    def is_liquidatable(self, account: str) -> bool:
        """Check if account is liquidatable."""
        try:
            return call_contract_function(
                self.comet.functions.isLiquidatable,
                Web3.to_checksum_address(account)
            )
        except Exception as e:
            console.print(f"[red]Error checking liquidation status: {e}[/red]")
            raise

    def get_utilization(self) -> float:
        """Get protocol utilization rate."""
        try:
            utilization = call_contract_function(self.comet.functions.getUtilization)
            return format_units(utilization, 18)
        except Exception as e:
            console.print(f"[red]Error getting utilization: {e}[/red]")
            raise

    def get_supply_rate(self) -> float:
        """Get supply rate."""
        try:
            rate = call_contract_function(self.comet.functions.getSupplyRate)
            return self.calculate_apy(rate)
        except Exception as e:
            console.print(f"[red]Error getting supply rate: {e}[/red]")
            raise

    def get_borrow_rate(self) -> float:
        """Get borrow rate."""
        try:
            rate = call_contract_function(self.comet.functions.getBorrowRate)
            return self.calculate_apy(rate)
        except Exception as e:
            console.print(f"[red]Error getting borrow rate: {e}[/red]")
            raise

    def calculate_apy(self, rate: int) -> float:
        """Calculate APY from Compound V3 rate."""
        # Compound V3 uses per-second rates with 18 decimals
        rate_per_second = format_units(rate, 18)
        seconds_per_year = 365 * 24 * 60 * 60
        apy = (1 + rate_per_second) ** seconds_per_year - 1
        return apy * 100  # Convert to percentage

    def get_user_position(self, account: str) -> Dict[str, Any]:
        """Get complete user position on Compound V3."""
        try:
            supply_balance = self.get_supply_balance(account)
            borrow_balance = self.get_borrow_balance(account)
            collateral_balance = self.get_collateral_balance(account)
            is_liquidatable = self.is_liquidatable(account)

            return {
                "supply_balance": supply_balance,
                "borrow_balance": borrow_balance,
                "collateral_balance": collateral_balance,
                "is_liquidatable": is_liquidatable,
                "supply_apy": self.get_supply_rate(),
                "borrow_apy": self.get_borrow_rate(),
            }
        except Exception as e:
            console.print(f"[red]Error getting user position: {e}[/red]")
            raise
