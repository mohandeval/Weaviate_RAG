"""Test script to verify Weaviate integration"""
import weaviate
from langchain_weaviate import WeaviateVectorStore
from langchain_community.embeddings import HuggingFaceEmbeddings

print("Connecting to Weaviate...")
client = weaviate.connect_to_local()
print(f"Client type: {type(client)}")
print(f"Client class: {client.__class__.__name__}")

print("\nInitializing embeddings...")
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

print("\nCreating WeaviateVectorStore...")
try:
    vector_store = WeaviateVectorStore(
        client=client,
        index_name="TestCollection",
        text_key="text",
        embedding=embeddings
    )
    print("✅ WeaviateVectorStore created successfully!")
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    client.close()
