import torch
from sentence_transformers import CrossEncoder

# Check GPU
print("CUDA available:", torch.cuda.is_available())

if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))

# Load reranker
print("\nLoading reranker model...")

model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2", device="cuda")

print("Model loaded successfully!")

# Test query and document chunks
query = "What are the accessibility requirements?"

chunks = [
    "The document discusses accessibility requirements for digital content.",
    "Climate change has significant effects on global health.",
    "Screen readers require properly structured headings and alternative text.",
    "The global economy experienced significant growth.",
]

# Prepare query-document pairs
pairs = [[query, chunk] for chunk in chunks]

# Generate relevance scores
scores = model.predict(pairs)

# Sort by relevance
ranked_results = sorted(zip(chunks, scores), key=lambda x: x[1], reverse=True)

print("\nReranked results:")

for chunk, score in ranked_results:
    print(f"\nScore: {score:.4f}")
    print(f"Chunk: {chunk}")
