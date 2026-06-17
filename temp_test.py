import sys
import os

from app import get_chatbot_answer

test_queries = [
    "Principal",
    "Who is the Principal of the college?",
    "Is veg or non-veg food available?",
    "Is cafeteria available?",
    "What is the fee for BTech?",
    "What is the fee for BCA?",
    "What is the fee for MBA?",
    "Is there a girls hostel?",
    "What is the average placement package?",
    "Who is Narendra Modi?",
    "Is online admission available?",
    "Tell me about placements"
]

print("--- TESTING CURRENT get_chatbot_answer ---")
for query in test_queries:
    ans = get_chatbot_answer(query)
    is_fallback = "I don't have information about that" in ans
    print(f"Query: '{query}'")
    print(f"  Is Fallback: {is_fallback}")
    print(f"  Answer: {ans}")
    print("-" * 50)
