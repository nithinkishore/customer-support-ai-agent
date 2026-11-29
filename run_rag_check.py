
from app.rag.knowledge_base import (
    index_knowledge_base,
    search_knowledge_base
)

print("=" * 60)
print("CUSTOMER SUPPORT - REAL RAG INTEGRATION TEST")
print("=" * 60)

# Step 1: Index the actual policy document
print("\nSTEP 1: Indexing knowledge base...")

count = index_knowledge_base()

print(f"Indexed chunks: {count}")

# Step 2: Ask real questions
questions = [
    "How many days do customers have to return a product?",
    "How long do refunds take?",
    "Can I cancel an order after placing it?",
    "How can I track my order?",
    "Do you offer a lifetime warranty?"
]

# Step 3: Retrieve policy information
for number, question in enumerate(questions, start=1):

    print("\n" + "=" * 60)
    print(f"QUESTION {number}: {question}")
    print("=" * 60)

    results = search_knowledge_base(question)

    if results:
        for result in results:
            print("\nRetrieved policy:")
            print(result)
    else:
        print("No relevant policy information retrieved.")

print("\nRAG integration check completed.")
