import datetime
import json
import nest_asyncio

from workflow import *

def load_sample_cases():
    with open('sample_cases.json', 'r') as f:
        cases = json.load(f)

    # Convert string timestamps back to datetime objects
    for case in cases:
        case['transaction']['timestamp'] = datetime.datetime.fromisoformat(case['transaction']['timestamp'])
        if 'transaction_history' in case['customer']:
            for tx in case['customer']['transaction_history']:
                tx['timestamp'] = datetime.datetime.fromisoformat(tx['timestamp'])
    return cases

nest_asyncio.apply()

# Sample transaction
transaction = {
    "amount": 9500,
    "origin_country": "US",
    "destination_country": "CA",
    "parties": ["retail_chain_inc"],
    "timestamp": "2025-03-27T19:20:16.639571"
}

# Sample customer data
customer = {
    "name": "James Smith",
    "account_age_days": 120,
    "transaction_history": []
}

# Run analysis
analyze(transaction, customer)