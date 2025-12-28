"""

Complete RAG Agent Implementation with unstructured
python 312  Compatible
Docstring for rag_agent

"""

import os
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import sys

# Core libraries

import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType
from weaviate.classes.query import MetadataQuery

# Unstructured.io fro document processing
from unstructured.partition.auto import partition
from unstructured.chunking.title import chunk_by_title
from unstructured.staging.base import elements_to_json

# Langchain_weaviate for v4 client support
from langchain_weaviate import WeaviateVectorStore
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain_core.documents import Document

# Configuration and Utilities
from dataclasses import dataclass
from datetime import datetime
import warnings
from pydantic import SecretStr

warnings.filterwarnings('ignore')

# Configure logging with best practices
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("rag_agent.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class RAGConfig:
    """
    Configuration class for RAG Agent with sensible defaults

    """
    # Weaviate configuration
    weaviate_url: str = "http://localhost:8080"
    weaviate_api_key: Optional[str] = None
    collection_name: str = "DocumentsRAG"

    # embedding Configuration
    embedding_model: str = "sentence-transformers/all-MiniLm-l6-v2"
    embedding_dimension: int = 384
    use_open_ai_embeddings: bool = False

    # LLM Configuration
    llm_model: str = "gpt-4o-mini"
    llm_temperation: float = 0.0
    llm_max_tokens: int = 1000

    # Document Processing Configuration
    chunk_size: int = 1000
    chunk_overlap: int = 200
    max_charcters: int = 2000
    combine_text_under_n_chars: int = 500

    # retrieval Configuration
    top_k_results: int = 5
    similarity_threshold: float = 0.7
    openai_api_key: Optional[str] = None
    

class DocumentProcessor:
    """
    Process documents using unstructured.io

    """

    def __init__(self, config: RAGConfig):
        self.config = config
        logger.info(
            "Document Processor initialized with config: %s", self.config)

    def process_document(self, file_path: str) -> List[Document]:
        """
        Process a document (PDF/DOCX) using unstructured.io

        and return a list of Langchain Documents

        Args:
            file_path (str): Path to the document file

        Returns:
            List[Document]: List of processed Langchain Documents

        """

        try:
            logger.info("Processing the document existence: %s {file_path}")

            # Validate the file iof it exists
            if not os.path.isfile(file_path):
                logger.error("File not found: %s", file_path)
                raise FileNotFoundError(f"File not found: {file_path}")

            # Partition the document using the unstructured.io

            elements = partition(
                filename=file_path,
                strategy="hi_res",  # High Resolution for better accuracy
                include_page_breaks=True,
                infer_table_structure=True,
            )

            logger.info(
                f"Extracted {len(elements)} elements from document: {file_path}")

            # Chunk the elements by title for semantic coherence
            chunks = chunk_by_title(
                elements,
                max_characters=self.config.max_charcters,
                combine_text_under_n_chars=self.config.combine_text_under_n_chars,
                new_after_n_chars=self.config.chunk_size
            )

            logger.info(f"Created {len(chunks)} chunks from elements")

            # Convert to Langchain Documents
            documents = []

            for idx, chunk in enumerate[Any](chunks):
                doc = Document(
                    page_content=chunk.get("text", ""),
                    metadata={
                        "source": file_path,
                        "chunk_id": idx,
                        "element_type": chunk.category,
                        "processed_at": datetime.now().isoformat(),
                        "file_name": Path(file_path).name
                    }
                )

                documents.append(doc)

            logger.info(
                f"Successfully Processed {file_path} into {len(documents)} documents")
            return documents

        except Exception as e:
            logger.error(
                f"Error Processing document {file_path}: {str(e)}", exc_info=True)
            raise

    def process_multiple_documents(self, file_paths: List[str]) -> List[Document]:
        """
        Process multiple documents and return a list of Langchain Documents
        """
        all_documents = []
        for file_path in file_paths:
            try:
                logger.info("Starting processing for document: %s", file_path)
                docs = self.process_document(file_path)
                all_documents.extend(docs)
                logger.info("Completed processing for document: %s", file_path)

            except Exception as e:
                logger.error("Failed to process document %s: %s",
                             file_path, str(e))
                continue
        logger.info("Processed a total of %d documents from %d files",
                    len(all_documents), len(file_paths))

        return all_documents

    # def process_single_document(self, file_path: str) -> List[Document]:


class WeaviateManager:
    """
    Manage Weaviate Vector Store Operations Integration

    """

    def __init__(self, config: RAGConfig):
        self.config = config
        self.client = None
        self.embeddings = None
        self.vector_store = None  # self._initialize_vector_store()
        self._initialize_client()
        self._initialize_embeddings()

    def _initialize_client(self):
        """

        Initialize Weaviate Client with authentication if provided

        """
        try:
            logger.info(
                f"connecting to Weaviate at {self.config.weaviate_url}")

            # Connect to Weaviate with or without API key
            if self.config.weaviate_api_key:
                # auth = Auth(api_key=self.config.weaviate_api_key)
                self.client = weaviate.connect_to_wcs(
                    cluster_url=self.config.weaviate_url,
                    auth_credentials=Auth.api_key(
                        self.config.weaviate_api_key),
                )
            else:
                self.client = weaviate.connect_to_local(
                    host="localhost",
                    port=8080
                )

            logger.info(
                "Successfully Connected to weaviate - Weaviate Client initialized successfully")

            # Create collection if it doesn't exist
            self._create_collection()

        except Exception as e:
            logger.error("Failed to connect to weaviate ; Error initializing Weaviate Client: %s", str(
                e), exc_info=True)

            raise

    def _initialize_embeddings(self):
        """
        logger.info(
            "Weaviate Vector Store initialized with config: %s", self.config)
        Initialize Embeddings based on configuration

        """
        try:
            if self.config.use_open_ai_embeddings:
                logger.info("Using OpenAI Embeddings")
                if self.config.openai_api_key is not None:
                    self.embeddings = OpenAIEmbeddings(api_key=SecretStr(
                        # ="text-embedding-3-small"
                        self.config.openai_api_key), model=self.config.embedding_model)
                else:
                    raise ValueError(
                        "OpenAI API key is required when use_open_ai_embeddings is True")
            else:
                logger.info(
                    "Using HuggingFace Embeddings : {self.config.embedding_model}")

                self.embeddings = HuggingFaceEmbeddings(
                    model_name=self.config.embedding_model,
                    # or "cuda" if GPU is available
                    model_kwargs={"device": "cpu"},
                    encode_kwargs={"normalize_embeddings": True}
                )

            logger.info("Embeddings initialized successfully")

        except Exception as e:
            logger.error("Error initializing Embeddings: %s",
                         str(e), exc_info=True)
            raise

    def _create_collection(self):
        """
        Create Weaviate Collection if it doesn't exist

        """
        try:
            # check if collection exists
            if not self.client is None:
                if self.client.collections.exists(self.config.collection_name):
                    logger.info(
                        f"Weaviate collection:'{self.config.collection_name}' already exists")
                return
            logger.info(
                f"creating collection '{self.config.collection_name}'")

            # Create Collection with vectorizer configuration
            if not self.client is None:
                self.client.collections.create(
                    name=self.config.collection_name,
                    vectorizer_config=Configure.Vectorizer.none(),  # We'll provide vectors externally
                    properties=[
                        Property(name="text", data_type=DataType.TEXT),
                        Property(name="source", data_type=DataType.TEXT),
                        Property(name="chunk_id", data_type=DataType.INT),
                        Property(name="element_type", data_type=DataType.TEXT),
                        Property(name="processed_at", data_type=DataType.TEXT),
                        Property(name="file_name", data_type=DataType.TEXT),
                    ]
                )

            logger.info(
                "Weaviate collection '{self.config.collection_name}' created successfully")

        except Exception as e:
            logger.error(
                f"Failed to create collection:{str(e)}", exc_info=True)
            raise

    def add_documents(self, documents: List[Document]) -> None:
        """
        Add documents to Weaviate vector Collection
        :param self: Description
        :param documents: Description
        :type documents: List[Document]
        """

        try:
            logger.info(
                f"Adding {len(documents)} documents to Weaviate collection '{self.config.collection_name}'")

            # Initialize Langchain Weaviate Vector Store
            if not self.vector_store:
                if self.client is None:
                    raise ValueError("Weaviate client is not initialized")
                self.vector_store = WeaviateVectorStore(
                    client=self.client,
                    index_name=self.config.collection_name,
                    text_key="text",
                    embedding=self.embeddings
                )

            # Add documents to the vector store
            self.vector_store.add_documents(documents)

            logger.info(
                f"Successfully added {len(documents)} documents to Weaviate collection '{self.config.collection_name}'")

        except Exception as e:
            logger.error(
                f"Error adding documents to Weaviate: {str(e)}", exc_info=True)
            raise

    def get_retriever(self, search_type: str = "similarity", **kwargs):
        """
        Get a retriever from the Weaviate vector store
        """

        try:
            if not self.vector_store:
                """ # Initialize vector store if not already done"""
                if self.client is None:
                    raise ValueError("Weaviate client is not initialized")
                self.vector_store = WeaviateVectorStore(
                    client=self.client,
                    index_name=self.config.collection_name,
                    text_key="text",
                    embedding=self.embeddings
                )

            retriever_kwargs = {
                "search_type": search_type,
                "search_kwargs": {"k": self.config.top_k_results}
            }

            retriever_kwargs.update(kwargs)

            logger.info(f"Creating retriever with args: {retriever_kwargs}")

        except Exception as e:
            logger.error(f"Error creating retriever: {str(e)}", exc_info=True)

        if self.vector_store is not None:
            # return self.vector_store.as_retriever(**retriever_kwargs)
            retriever = self.vector_store.as_retriever(
                search_type="similarity",
                search_kwargs={"k": 4}
            )
        else:
            # Handle case where vector_store is not initialized
            raise ValueError("Vector store is not initialized")

        return retriever

    def close(self):
        """
        Close the Weaviate client connection
        """
        try:
            if self.client:
                self.client.close()
                logger.info(
                    "Weaviate client connection closed successfully")
        except Exception as e:
            logger.error(
                f"Error closing Weaviate client connection: {str(e)}", exc_info=True)


class RAGAgent:

    """

    Complete RAG Agent with query capabilities  integrating document processing, Weaviate vector store, and LLM

    """

    def __init__(self, config: RAGConfig):
        self.config = config
        self.vector_store = WeaviateManager(config)
        self.doc_processor = DocumentProcessor(config)
        self.qa_chain = None
        self._initialize_llm()

    def _initialize_llm(self):
        """
        Docstring for _initialize_llm

        param self: Description
        """
        try:
            if not self.config.openai_api_key:
                raise ValueError("OpenAI API key is required to initialize the LLM")

            logger.info(
                f"Initializing LLM '{self.config.llm_model}' with temperature {self.config.llm_temperation}")

            # Initialize the LLM

            if not self.config.openai_api_key is None:
                self.llm = ChatOpenAI(
                    model=self.config.llm_model,
                    temperature=self.config.llm_temperation,
                    # max_tokens=self.config.llm_max_tokens,
                    max_completion_tokens=self.config.llm_max_tokens,
                    api_key=SecretStr(self.config.openai_api_key)
                )
            else:
                raise ValueError(
                    "OpenAI API key is required to initialize the LLM")

            logger.info("LLM initialized successfully")

        except Exception as e:
            logger.error(
                f"Error initializing LLM: {str(e)}", exc_info=True)
            raise

    def ingest_documents(self, file_paths: List[str]) -> None:
        """
        Ingest multiple documents into the Weaviate vector store
        :param self: Description
        :param file_paths: Description
        :type file_paths: List[str]

        Args:
            file_paths (List[str]): List of document file paths to ingest

        """
        try:
            logger.info(
                f"Starting document ingestion of {len(file_paths)} documents")

            # Process documents
            documents = self.doc_processor.process_multiple_documents(
                file_paths)

            if not documents:
                logger.warning("No documents were processed for ingestion")

            return

            # Add documents to Weaviate Vector Store
            self.vector_store.add_documents(documents)

            logger.info(
                f"Completed ingestion of {len(file_paths)} documents")

        except Exception as e:
            logger.error(
                f"Error ingesting documents: {str(e)}", exc_info=True)
            raise

    def _create_qa_chain(self):
        """
        Create a RetrievalQA chain using the LLM and Weaviate retriever
        """

        # Custom prompt template for better responses

        prompt_template = """You are an intelligent assistant helping users find information from documents.
Use the following pieces of context to answer the question at the end. 
If you don't know the answer based on the context, just say that you don't know, don't try to make up an answer.
Provide detailed answers when relevant information is available in the context.

Context:
{context}

Question: {question}

Helpful Answer:"""
        prompt = PromptTemplate(
            template=prompt_template,
            input_variables=["context", "question"]
        )

        # get Retriever from Weaviate Vector Store
        retriever = self.vector_store.get_retriever()

        # Create RetrievalQA chain

        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=retriever,
            return_source_documents=True,
            chain_type_kwargs={"prompt": prompt}
        )

        logger.info(
            "Retrieval QA chain created successfully with custom prompt")

    def query(self, question: str, return_sources: bool = True) -> Dict[str, Any]:
        """
        Query the RAG Agent with a question and get an answer with optional source documents
        Args:
            question (str): The question to ask the RAG Agent
            return_sources (bool, optional): Whether to return source documents. Defaults to True.
        Returns:
            Dict[str, Any]: A dictionary containing the answer and optionally source documents
        """

        try:
            logger.info(f"Processing query :{question}")

            # Create QA chain if not already created
            if not self.qa_chain:
                self._create_qa_chain()

            # Execute query
            if not self.qa_chain is None:
                result = self.qa_chain.invoke({"query": question})

            response = {
                "question": question,
                "answer": result["result"],
                "timestamp": datetime.now().isoformat()
            }

            if return_sources and "source_documents" in result:
                response["sources"] = [
                    {
                        "content": doc.page_content[:200] + "...",
                        "metadata": doc.metadata,
                    }
                    for doc in result["source_documents"]
                ]

            logger.info(f"Query Processed successfully")
            return response
        except Exception as e:
            logger.error(
                f"Error processing query: {str(e)}", exc_info=True)
            raise

    def close(self):
        """
        Close resources held by the RAG Agent
        """
        try:
            self.vector_store.close()
            logger.info("RAG Agent resources closed successfully")

        except Exception as e:
            logger.error(
                f"Error closing RAG Agent resources: {str(e)}", exc_info=True)


def main():
    """
    Main function to demonstrate RAG Agent functionality
    """

    # Configuration
    config = RAGConfig(
        weaviate_url="http://localhost:8080",
        collection_name="DocumentsRAG",
        embedding_model="sentence-transformers/all-MiniLm-l6-v2",
        llm_model="gpt-4o-mini",
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        chunk_size=1000,
        chunk_overlap=200,
        top_k_results=5,
        # use_open_ai_embeddings=True
    )

    try:
        # Initialize RAG Agent
        logger.info("Initializing RAG Agent with config: %s", config)

        rag_agent = RAGAgent(config)

        # Sample document paths ( update these with your actual files)
        document_paths = [
            "/home/clause/sample_docs/document1.pdf",
            "/home/clause/sample_docs/document2.docx"
        ]

        # Ingest sample documents
        logger.info("Ingesting documents....")
        rag_agent.ingest_documents(document_paths)

        # Query examples
        questions = [
            "What is the main topic discussed in document1?",
            "Can you Summarize the key points findings from document2.",
            "what reccomendations are mentioned in document1?"
        ]

        for question in questions:
            logger.info(f"\nQuestion: {question}")
            response = rag_agent.query(question)
            logger.info(f"Answer: {response['answer']}")

            if "sources" in response:
                logger.info(f"Sources used: {len(response['sources'])}")

        # Cleanup
        rag_agent.close()
        logger.info("RAG Agent demo completed Successfully")

    except Exception as e:
        logger.error(
            f"demo Failed : Error in RAG Agent demo: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    # Run the main function to demonstrate RAG Agent functionality
    main()
