from dataclasses import dataclass, asdict
from typing import Optional
from datetime import datetime

@dataclass
class Transaction:
    id: int
    product: str
    customer: str
    amount: float
    timestamp: str  # ISO-8601

    def to_dict(self):
        return asdict(self)
