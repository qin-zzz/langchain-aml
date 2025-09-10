import datetime
import hashlib

from config import *

def generate_case_id():
    return hashlib.sha256(str(datetime.datetime.now()).encode()).hexdigest()[:12]

def check_pep_database(name: str) -> bool:
    return any(keyword in name.lower() for keyword in ["gov", "minister", "official"])

def check_sanctions_list(entities: List[str]) -> List[str]:
    return [e for e in entities if any(s in e.lower() for s in [s.lower() for s in sanctioned_entities])]
