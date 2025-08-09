from dataclasses import dataclass
from typing import Dict, Any

@dataclass
class DeliveryData:
    orders: int
    avg_rating: float
    reviews: int

@dataclass
class SolBankData:
    transfer_count: int
    savings_accounts: int
    account_age_months: int

@dataclass
class UserData:
    username: str
    delivery: DeliveryData
    solbank: SolBankData

    @classmethod
    def from_dict(cls, username: str, data: Dict[str, Any]) -> 'UserData':
        delivery_data = DeliveryData(
            orders=data['delivery']['orders'],
            avg_rating=data['delivery']['avg_rating'],
            reviews=data['delivery']['reviews']
        )
        
        solbank_data = SolBankData(
            transfer_count=data['solbank']['transfer_count'],
            savings_accounts=data['solbank']['savings_accounts'],
            account_age_months=data['solbank']['account_age_months']
        )
        
        return cls(username=username, delivery=delivery_data, solbank=solbank_data) 