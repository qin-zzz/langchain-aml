from langchain_groq import ChatGroq

high_risk_countries = ["IR", "KP", "SY", "CU", "MM", "RU"]
tax_havens = ["KY", "VG", "BM", "PA", "MT", "AE"]
sanctioned_entities = ["narcotics_cartel_xyz", "terror_group_abc", "sanctioned_russian_bank"]
darknet_markets = ["AlphaMarket", "Dark0d3", "Hydra"]

llm = ChatGroq(
    model="deepseek-r1-distill-llama-70b",
    temperature=0,
    max_tokens=None,
    reasoning_format="parsed",
    timeout=None,
    max_retries=2,
    api_key="<YOUR-GROQ-API-KEY>"
    # other params...
)
