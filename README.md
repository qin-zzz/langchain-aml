# Langchain-AML

This project builds an automated Anti-Money Laundering (AML) detection workflow using LangGraph and an LLM (LLaMA-3 via Groq). It simulates how compliance teams:
- processes transactions history and customer data 
- checks for suspicious patterns
- indicate the next step (File a report, human review, or mark as low risk).

## Implementation

Each node of the workflow analyzes different AML aspects. They are:

- Document analysis (LLM-based): fake invoices, shell companies, darknet links, etc.

- Geographic risk: flags high-risk or tax-haven countries in transaction flow.

- Behavioral analysis: structuring (many small transactions under $10k) or uniform transfers.

- Crypto risk analysis: mixers, darknet wallets, or new wallets.

- Sanctions screening: counterparties against blacklists.

- PEP screening: if customer is politically exposed.

- Enhanced Due Diligence (EDD): LLM-driven deeper analysis of PEP/sanctions/risk factors.

- Risk scoring: weighted score combining sanctions, PEP, crypto, geography, docs, and alerts.

- SAR generation: files report if needed.

- Human review: routes borderline cases to compliance officers.

## Setup
1. Install relevent packages
```sh
!pip install langgraph langchain-groq
```
2. Go to `config.py` and replace with your groq api key
```
api_key="<YOUR-GROQ-API-KEY>"
```

## Example 
```yml
AML Analysis Report
========================================
Final Risk Score: 85/100
Decision Path: start → crypto_analysis → edd → score_risk → generate_sar

🚨 Triggered Alerts:
- STRUCTURING_PATTERN
- UNIFORM_TRANSACTIONS

🔍 LLM Analysis Findings:
Document Risks:
  ['INVOICE_MISMATCH', 'SHELL_COMPANY']

📄 SAR Generated: 8f2a91bce4d3
```

## Reference
- [Anti-money laundering and countering the financing of terrorism at EU level
](https://finance.ec.europa.eu/financial-crime/anti-money-laundering-and-countering-financing-terrorism-eu-level_en)
- [Artificial intelligence for anti-money laundering: a review and extension
](https://link.springer.com/article/10.1007/s42521-020-00023-1)

