"""
Advanced RAG Agent Examples
Demonstrates various use cases and patterns
"""

import logging
from rag_agent import RAGAgent, RAGConfig
import os
import sys
from pathlib import Path
from typing import List
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))


# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class AdvancedRAGExamples:
    """Advanced examples and patterns for RAG Agent"""

    def __init__(self):
        """Initialize with configuration from environment"""
        self.config = RAGConfig(
            weaviate_url=os.getenv("WEAVIATE_URL", "http://localhost:8080"),
            collection_name=os.getenv("COLLECTION_NAME", "DocumentsRAG"),
            embedding_model=os.getenv(
                "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"),
            llm_model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            # use_openai_embeddings=os.getenv("USE_OPENAI_EMBEDDINGS", "false").lower() == "true",
            chunk_size=int(os.getenv("CHUNK_SIZE", "1000")),
            chunk_overlap=int(os.getenv("CHUNK_OVERLAP", "200")),
            top_k_results=int(os.getenv("TOP_K_RESULTS", "5"))
        )

        self.rag_agent = RAGAgent(self.config)

    def example1_basic_qa(self, documents: List[str]):
        """
        Example 1: Basic Question-Answering
        Ingest documents and ask simple questions
        """
        print("\n" + "="*80)
        print("EXAMPLE 1: Basic Question-Answering")
        print("="*80 + "\n")

        # Ingest documents
        print("📄 Ingesting documents...")
        self.rag_agent.ingest_documents(documents)
        print("✅ Documents ingested successfully\n")

        # Ask questions
        questions = [
            "What is this document about?",
            "What are the main topics covered?",
            "Can you provide a brief summary?"
        ]

        for i, question in enumerate(questions, 1):
            print(f"\n💭 Question {i}: {question}")
            response = self.rag_agent.query(question)
            print(f"🤖 Answer: {response['answer']}\n")

            if 'sources' in response:
                print(f"📚 Used {len(response['sources'])} source(s)")

    def example2_specific_information_extraction(self):
        """
        Example 2: Extracting Specific Information
        Finding specific data points from documents
        """
        print("\n" + "="*80)
        print("EXAMPLE 2: Specific Information Extraction")
        print("="*80 + "\n")

        # Questions targeting specific information
        specific_questions = [
            "What dates or deadlines are mentioned in the documents?",
            "Are there any statistics or numbers mentioned?",
            "What recommendations or action items are listed?",
            "Who are the key people or organizations mentioned?"
        ]

        for question in specific_questions:
            print(f"\n💭 Query: {question}")
            response = self.rag_agent.query(question, return_sources=True)
            print(f"🤖 Answer: {response['answer']}\n")

    def example3_comparative_analysis(self):
        """
        Example 3: Comparative Analysis
        Comparing information across multiple documents
        """
        print("\n" + "="*80)
        print("EXAMPLE 3: Comparative Analysis")
        print("="*80 + "\n")

        comparison_questions = [
            "What are the similarities between the documents?",
            "What are the key differences in the approaches discussed?",
            "How do the recommendations vary across documents?"
        ]

        for question in comparison_questions:
            print(f"\n💭 Comparison Query: {question}")
            response = self.rag_agent.query(question)
            print(f"🤖 Analysis: {response['answer']}\n")

    def example4_multi_hop_reasoning(self):
        """
        Example 4: Multi-hop Reasoning
        Questions requiring information from multiple parts
        """
        print("\n" + "="*80)
        print("EXAMPLE 4: Multi-hop Reasoning")
        print("="*80 + "\n")

        complex_questions = [
            "Based on the problems identified and the solutions proposed, what would be the expected outcomes?",
            "How do the different sections of the document relate to each other?",
            "What are the implications of the findings mentioned in the document?"
        ]

        for question in complex_questions:
            print(f"\n💭 Complex Query: {question}")
            response = self.rag_agent.query(question)
            print(f"🤖 Reasoning: {response['answer']}\n")

    def example5_source_attribution(self):
        """
        Example 5: Source Attribution
        Demonstrating source tracking and citation
        """
        print("\n" + "="*80)
        print("EXAMPLE 5: Source Attribution and Citation")
        print("="*80 + "\n")

        question = "What are the main findings or conclusions?"
        print(f"💭 Question: {question}\n")

        response = self.rag_agent.query(question, return_sources=True)
        print(f"🤖 Answer: {response['answer']}\n")

        if 'sources' in response:
            print(f"\n📚 SOURCE DOCUMENTS ({len(response['sources'])} found):")
            print("-" * 80)
            for i, source in enumerate(response['sources'], 1):
                print(f"\nSource {i}:")
                print(
                    f"  File: {source['metadata'].get('file_name', 'Unknown')}")
                print(
                    f"  Type: {source['metadata'].get('element_type', 'Unknown')}")
                print(
                    f"  Chunk ID: {source['metadata'].get('chunk_id', 'Unknown')}")
                print(f"  Preview: {source['content']}")

    def example6_iterative_refinement(self):
        """
        Example 6: Iterative Query Refinement
        Following up on previous answers
        """
        print("\n" + "="*80)
        print("EXAMPLE 6: Iterative Query Refinement")
        print("="*80 + "\n")

        # Initial broad question
        initial_question = "What are the key topics in these documents?"
        print(f"💭 Initial Query: {initial_question}")
        response1 = self.rag_agent.query(initial_question)
        print(f"🤖 Answer: {response1['answer']}\n")

        # Follow-up questions
        follow_ups = [
            "Can you elaborate on the first topic mentioned?",
            "What evidence supports these points?",
            "Are there any counterarguments presented?"
        ]

        for question in follow_ups:
            print(f"\n💭 Follow-up: {question}")
            response = self.rag_agent.query(question)
            print(f"🤖 Answer: {response['answer']}\n")

    def cleanup(self):
        """Cleanup resources"""
        self.rag_agent.close()


def create_sample_documents():
    """
    Create sample documents for testing
    Returns paths to sample documents
    """
    sample_dir = Path("/home/claude/sample_docs")
    sample_dir.mkdir(exist_ok=True)

    # Create a sample text file (simulating PDF content)
    sample_file = sample_dir / "sample_document.txt"

    sample_content = """
    Artificial Intelligence in Healthcare
    
    Introduction
    Artificial Intelligence (AI) is revolutionizing healthcare delivery and patient outcomes.
    Machine learning algorithms are now capable of diagnosing diseases with accuracy
    comparable to human experts.
    
    Key Applications
    1. Medical Imaging: AI algorithms can detect anomalies in X-rays, MRIs, and CT scans
    2. Drug Discovery: Machine learning accelerates the identification of promising drug candidates
    3. Personalized Medicine: AI analyzes patient data to recommend tailored treatment plans
    
    Challenges
    - Data Privacy: Ensuring patient data remains secure and confidential
    - Algorithm Bias: Addressing biases in training data that could affect diagnoses
    - Regulatory Compliance: Meeting healthcare regulations and standards
    
    Recommendations
    Healthcare organizations should invest in AI infrastructure while maintaining
    ethical guidelines and patient privacy. Collaboration between clinicians and
    data scientists is essential for successful AI implementation.
    
    Conclusion
    AI has the potential to transform healthcare, but careful implementation
    and ongoing evaluation are crucial for success.
    """

    sample_file.write_text(sample_content)

    print(f"\n✅ Created sample document at: {sample_file}")
    print("📝 Note: For full functionality, add your own PDF and DOCX files to /home/claude/sample_docs/")

    return [str(sample_file)]


def main():
    """Main execution function"""

    # Validate configuration
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  WARNING: OPENAI_API_KEY not set in environment")
        print("Please set it in .env file or export it:")
        print("export OPENAI_API_KEY='your-key-here'")
        sys.exit(1)

    try:
        print("\n" + "="*80)
        print("RAG AGENT ADVANCED EXAMPLES")
        print("="*80)

        # Initialize examples
        examples = AdvancedRAGExamples()

        # Get or create sample documents
        documents = create_sample_documents()

        # You can add your own documents here
        # documents.extend([
        #     "/path/to/your/document1.pdf",
        #     "/path/to/your/document2.docx",
        # ])

        # Run examples
        print("\n🚀 Starting examples...\n")

        # Example 1: Basic QA
        examples.example1_basic_qa(documents)

        # Example 2: Specific Information Extraction
        examples.example2_specific_information_extraction()

        # Example 3: Comparative Analysis
        examples.example3_comparative_analysis()

        # Example 4: Multi-hop Reasoning
        examples.example4_multi_hop_reasoning()

        # Example 5: Source Attribution
        examples.example5_source_attribution()

        # Example 6: Iterative Refinement
        examples.example6_iterative_refinement()

        # Cleanup
        examples.cleanup()

        print("\n" + "="*80)
        print("✅ ALL EXAMPLES COMPLETED SUCCESSFULLY")
        print("="*80 + "\n")

    except Exception as e:
        logger.error(f"Error running examples: {str(e)}", exc_info=True)
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
