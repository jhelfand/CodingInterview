"""Payments currently waiting in the fraud review queue (synthetic)."""
from api.score import Payment

QUEUE = [
    Payment("PAY-88213", 12_450.00, "USD", "Harbor Logistics", "4829", True, 3),
    Payment("PAY-88219", 980.50, "USD", "Lumen Gaming", "7995", False, 11),
    Payment("PAY-88224", 4_310.00, "USD", "Kestrel Imports", "5999", True, 2),
    Payment("PAY-88230", 62.40, "USD", "Corner Cafe", "5814", False, 14),
    Payment("PAY-88241", 7_800.00, "USD", "ACME-SHELL-LTD", "6051", True, 1),
    Payment("PAY-88247", 215.00, "USD", "Metro Transit", "4111", False, 9),
    Payment("PAY-88252", 15_900.00, "USD", "Oakridge Capital", "6051", False, 4),
    Payment("PAY-88260", 1_120.00, "USD", "Nimbus Travel", "4829", True, 10),
]
