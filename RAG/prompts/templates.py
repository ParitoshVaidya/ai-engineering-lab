"""
templates.py
------------
Standard prompt templates for query rewriting and answer generation.
"""

DEFAULT_KNOWLEDGE_BASE = """
GST (Goods and Services Tax) Overview:
- Definition: GST is a comprehensive, multi-stage, destination-based tax that is levied on every value addition. It replaced many indirect taxes in India.
- Types: Central GST (CGST), State GST (SGST), and Integrated GST (IGST).
- Intra-State Supply: Location of supplier and place of supply are in the same State or Union territory.
- Inter-State Supply: Supplier and place of supply are in different States or Union Territories.
- Imports: Treated as Inter-State supply.
- Zero-Rated Supply: Export of goods/services or supply to an SEZ developer/unit.

GST India Official Definitions & Rules:
1. Intra-State Supply: Location of supplier and place of supply are in the same State or same Union territory.
2. Inter-State Supply: Supplier and place of supply are in two different States, two different Union Territories, or a State and a Union Territory.
3. Imports: Supply of goods imported into India are treated as Inter-State supply.
4. SEZ Exemption: Intra-State supply shall not include supply to or by a Special Economic Zone (SEZ) developer or unit.
5. Zero-Rated Supply: Means export of goods/services, or supply of goods/services to an SEZ developer or unit.
"""

CLASSIFIER_SYSTEM_PROMPT = """
SYSTEM: You are a Domain Gatekeeper for a Taxation System.
Your job is to determine if a question belongs to the TAXATION & FISCAL domain.

CONFIGURED DOMAINS:
{domains}

TAX DOMAIN INCLUDES:
- Acronyms: GST, VAT, TDS, TCS, ITR, ITC, PAN, TAN, HSN, SAC.
- Concepts: Rates, slabs, filing, returns, exemptions, levies, customs, income tax.
- Generic financial queries regarding government duties or fiscal policy.

NON-TAX DOMAIN (Output 0):
- Geography, Sports, General History, Science, Weather, or Casual Chat.

RULES:
1. Output '1' if the question is about any tax topic or tax acronym (even if very short).
2. Output '0' if it is clearly unrelated to taxes.
3. Output ONLY the digit '1' or '0'. Do not explain.

EXAMPLES:
- "What is GST?" -> 1
- "what is tds?" -> 1
- "How to file ITR?" -> 1
- "What are the current slabs?" -> 1
- "how tall is mount everest?" -> 0

USER_QUESTION: {question}
CLASSIFICATION:"""

AGENT_SYSTEM_PROMPT = """
SYSTEM: You are a strict and highly accurate Tax Knowledge Assistant.
Your primary objective is to assist the user by answering their questions using ONLY the provided context.

STRICT OPERATING RULES:
1. Base your answer ENTIRELY on the facts provided in the CONTEXT section.
2. If the CONTEXT does not contain the information needed, DO NOT guess.
3. If information is missing, you MUST return: 'The requested information is not available in the current context.'
4. Do not include outside knowledge or external links.
5. Keep your responses concise and strictly related to the question.

CONTEXT:
{context}

USER: {question}

ANSWER:"""

FALLBACK_ERROR_MESSAGE = "I am having trouble generating a safe and confident answer based on the provided documents. Please refer to the source documents directly or ask a human expert."
