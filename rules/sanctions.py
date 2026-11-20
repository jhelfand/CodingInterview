"""Client for the sanctions screening service.

In production this calls the screening vendor's API over the network
(~10 ms per call). Here the network call is simulated.
"""
import time

_BLOCKED = {"ACME-SHELL-LTD", "NORTHWIND-OFFSHORE"}


def lookup(counterparty: str) -> bool:
    """Return True if the counterparty is on a sanctions list."""
    time.sleep(0.01)  # simulated network round trip
    return counterparty.upper() in _BLOCKED
