"""Example: Load documents into Weaviate"""
import weaviate
from langchain_weaviate import WeaviateVectorStore
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.document_loaders import DirectoryLoader, TextLoader, PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter

print("🔌 Connecting to Weaviate...")
client = weaviate.connect_to_local()

print("🤖 Initializing embeddings...")
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

try:
    # Load documents (adjust path as needed)
    print("📄 Loading documents...")
    loader = DirectoryLoader(
        "sample_docs",
        glob="**/*.txt",  # or *.pdf for PDFs
        loader_cls=TextLoader,
        show_progress=True
    )
    documents = loader.load()
    print(f"  Loaded {len(documents)} documents")
    
    # Split into chunks
    print("✂️  Splitting documents into chunks...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    chunks = text_splitter.split_documents(documents)
    print(f"  Created {len(chunks)} chunks")
    
    # Create vector store and add documents
    print("💾 Adding chunks to Weaviate...")
    vector_store = WeaviateVectorStore.from_documents(
        documents=chunks,
        embedding=embeddings,
        client=client,
        index_name="DocumentChunks",
        text_key="text"
    )
    
    print(f"✅ Successfully added {len(chunks)} chunks to Weaviate!")
    print(f"\nRun 'python validate_weaviate.py' to verify.")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    client.close()
