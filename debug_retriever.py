from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

db = FAISS.load_local(
    "vectorstore",
    embeddings,
    allow_dangerous_deserialization=True
)

query = "What is Dr. Rajesh Kumar's consultation fee?"

docs = db.similarity_search(query, k=5)

print("=" * 80)

for i, doc in enumerate(docs, 1):
    print(f"\nResult {i}")
    print("-" * 80)
    print(doc.page_content)