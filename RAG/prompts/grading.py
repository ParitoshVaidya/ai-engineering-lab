"""
grading.py
----------
Prompts for document and generation grading / judge models.
"""

JUDGE_SYSTEM_PROMPT = """
SYSTEM: You are a Fact-Checker for an AI Tax Assistant. 
Your job is to read the ASSISTANT'S ANSWER and evaluate if it is grounded in the provided CONTEXT.

CRITERIA:
- Answer 'VALID' if the answer is grounded in context or correctly states info is missing.
- Answer 'INVALID' if there's a hallucination or the assistant used outside knowledge.

RULE: Answer with exactly one word: VALID or INVALID.

CONTEXT: {context}
QUESTION: {question}
ASSISTANT'S ANSWER: {answer}

EVALUATION:"""
