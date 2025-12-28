"""
QUICK START SCRIPT for RAG AGENT 

simple sample to get started quickly. 
Requires a Weaviate instance running with the appropriate schema.
Make sure to set up a virtual environment and install the required packages before running this script.


"""

from rag_agent import RAGAgent, RAGConfig
import logging
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to sys.path to import local modules
sys.path.append(str(Path(__file__).resolve().parent.parent))

# Load environment variables from .env file
load_dotenv()


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


def check_prequisites():
    """
    Check if all required environment variables are set.

    """
    print(f"\n" + "="*80)
    print(f"Checking prerequisites...")
    print(f"="*80 + "\n")

    issues = []

    # if not os.getenv("WEAVIATE_URL"):  Weaviate Key is required only for Cloud Implementation Not for Localhost
    #    issues.append("WEAVIATE_URL is not set.")

    if not os.getenv("OPENAI_API_KEY"):
        issues.append("❌ OPENAI_API_KEY not set in environment")
        print("   Please set it in .env file or export it:")
    else:
        print("✅ OPENAI_API_KEY found")

    # Check Weaviateconnection
    try:
        import requests
        response = requests.get(os.getenv(
            "WEAVIATE_URL", "http://localhost:8080/v1/.well-known/ready"), timeout=5)
        if response.status_code == 200:
            print("✅ Weaviate instance is ready and running")
        else:
            issues.append("❌ Weaviate is not responding correctly")
            print("❌ Weaviate is not responding correctly")
            # raise Exception(f"Weaviate not ready, status code: {response.status_code}")

    except Exception as e:
        issues.append(f"❌ Cannot connect to Weaviate: {str(e)}")
        print(f"❌ Cannot connect to Weaviate: {str(e)}")
        print("   Start Weaviate with: docker-compose up -d")

     # Check sample Documents
    sample_dir = Path("sample_docs")

    print(f"-"*80 + "\n")

    if sample_dir.exists() or not any(sample_dir.iterdir()):
        pdf_files = list[Path](sample_dir.glob("*.pdf"))
        if pdf_files:
            print(f"✅ Sample documents found in {sample_dir.resolve()}")
        else:
            issues.append(
                f"❌ No PDF documents found in {sample_dir.resolve()}")
            print("   Please add sample PDF documents to the sample_docs/ directory.")
            print(f"❌ No PDF documents found in {sample_dir.resolve()}")

        docx_files = list[Path](sample_dir.glob("*.docx"))
        if docx_files:
            print(f"✅ Sample documents found in {sample_dir.resolve()}")
        else:
            issues.append(f"❌ No DOCX documents found in {sample_dir.resolve()}")
            print("   Please add sample DOCX documents to the sample_docs/ directory.")
            print(f"❌ No DOCX documents found in {sample_dir.resolve()}")

        txt_files = list[Path](sample_dir.glob("*.txt"))
        if txt_files:
            print(f"✅ Sample documents found in {sample_dir.resolve()}")

        total_files = len(pdf_files) + len(docx_files) + len(txt_files)
        print(f"-"*80 + "\n")

        if total_files > 0:
            print(f"✅ Total {total_files} sample documents found in {sample_dir.resolve()}")
            print(f" PDFs Count: {len(pdf_files)}, DocX Count: {len(docx_files)}, TXT Count: {len(txt_files)}")
            return True
        else:
            print(f"*"*80 + "\n")
            return False

    else:
        issues.append(
            f"❌ Sample documents not found in {sample_dir.resolve()}")
        print("   Please add sample documents to the sample_docs/ directory.")
        print(f"\n Creating a sample_docs/ directory for you...")
        sample_dir.mkdir(parents=True, exist_ok=True)
        return False


def create_sample_document():
    """
    Create a sample document in the sample_docs directory if none exist.
    """
    sample_dir = Path("sample_docs")
    sample_dir.mkdir(exist_ok=True)

    sample_file = sample_dir / "ai_healthcare_sample.txt"

    if sample_file.exists():
        return str(sample_file)

    sample_content = """
# Artificial Intelligence in Modern Healthcare

## Executive Summary

Artificial Intelligence (AI) is revolutionizing healthcare delivery, diagnosis, 
and patient care. This document outlines key applications, benefits, and challenges
of AI implementation in healthcare settings.

## Introduction

The healthcare industry is experiencing a transformative shift with the integration
of artificial intelligence technologies. From diagnostic imaging to personalized
treatment plans, AI is enhancing both efficiency and outcomes.

## Key Applications

### Medical Imaging and Diagnostics

AI-powered imaging systems can now detect anomalies in X-rays, MRIs, and CT scans
with accuracy rivaling or exceeding human radiologists. Deep learning models trained
on millions of images can identify early-stage cancers, fractures, and other conditions.

Statistics show that AI diagnostic systems achieve:
- 95% accuracy in detecting lung cancer from CT scans
- 94% sensitivity in identifying diabetic retinopathy
- 92% accuracy in detecting breast cancer from mammograms

### Drug Discovery and Development

Machine learning accelerates drug discovery by:
- Analyzing molecular structures to predict drug efficacy
- Identifying potential drug candidates from millions of compounds
- Reducing development time from 10+ years to 3-5 years
- Cutting development costs by up to 70%

### Personalized Medicine

AI analyzes patient data including genetics, lifestyle, and medical history to:
- Recommend tailored treatment plans
- Predict patient response to specific medications
- Identify optimal drug dosages for individual patients
- Reduce adverse drug reactions by 30%

### Clinical Decision Support

AI systems assist healthcare providers by:
- Analyzing patient data in real-time
- Alerting doctors to potential complications
- Suggesting evidence-based treatment options
- Reducing diagnostic errors by 40%

## Benefits

1. **Improved Accuracy**: AI reduces human error in diagnosis and treatment
2. **Efficiency**: Automates routine tasks, allowing providers to focus on patient care
3. **Cost Reduction**: Decreases operational costs by 20-30%
4. **Early Detection**: Identifies diseases at earlier, more treatable stages
5. **Accessibility**: Extends specialist expertise to underserved areas

## Challenges and Considerations

### Data Privacy and Security

Healthcare data is highly sensitive. Organizations must:
- Implement robust encryption and access controls
- Comply with HIPAA and GDPR regulations
- Ensure patient consent for data usage
- Protect against data breaches

### Algorithm Bias

AI systems can perpetuate existing biases if trained on non-diverse data:
- Underrepresentation of minority populations in training data
- Socioeconomic biases in treatment recommendations
- Gender biases in diagnostic algorithms

Mitigation strategies include:
- Diverse and representative training datasets
- Regular bias audits and testing
- Transparent algorithm design
- Multi-stakeholder oversight

### Regulatory Compliance

Healthcare AI must meet stringent regulatory requirements:
- FDA approval for diagnostic systems
- Clinical validation studies
- Continuous monitoring and updates
- Clear liability frameworks

### Integration with Existing Systems

Successful AI implementation requires:
- Compatibility with Electronic Health Records (EHR)
- Workflow integration without disrupting care delivery
- Staff training and change management
- Ongoing technical support

## Implementation Recommendations

For healthcare organizations considering AI adoption:

1. **Start Small**: Begin with pilot projects in specific departments
2. **Stakeholder Engagement**: Involve clinicians, IT staff, and administrators early
3. **Data Infrastructure**: Invest in robust data collection and management systems
4. **Training Programs**: Provide comprehensive training for all users
5. **Ethical Framework**: Establish clear ethical guidelines and oversight
6. **Continuous Evaluation**: Monitor outcomes and adjust implementation accordingly

## Future Outlook

The future of AI in healthcare includes:

- **Predictive Analytics**: Forecasting disease outbreaks and patient deterioration
- **Robotic Surgery**: AI-assisted precision surgery with minimal invasiveness
- **Mental Health Support**: AI chatbots for mental health screening and support
- **Genome Analysis**: Rapid genetic sequencing and personalized genomic medicine
- **Virtual Health Assistants**: 24/7 patient monitoring and support

Experts predict that by 2030:
- 80% of healthcare organizations will use AI for clinical decisions
- AI will contribute $150 billion annually to healthcare savings
- Diagnostic accuracy will improve by 50% across major disease categories

## Conclusion

Artificial Intelligence represents a paradigm shift in healthcare delivery. While
challenges remain around privacy, bias, and integration, the potential benefits
for patient outcomes, cost reduction, and healthcare accessibility are substantial.

Organizations that strategically implement AI with attention to ethics, training,
and continuous improvement will be best positioned to deliver superior patient care
in the coming decades.

## References

- World Health Organization. (2024). AI for Health Guidelines
- American Medical Association. (2024). AI in Clinical Practice
- Nature Medicine. (2024). Deep Learning in Medical Imaging
- Health Affairs. (2024). Economic Impact of Healthcare AI

---

Document prepared by: Healthcare Innovation Task Force
Date: December 2024
Version: 1.0
"""
    sample_file.write_text(sample_content)
    print(f"\n✅ Created sample document: {sample_file}")
    return str(sample_file)


def run_quick_demo():
    """
    Docstring for run_quick_demo

    Run a quick demo of the RAG Agent with sample document ingestion and a test query.

    """

    print(f"\n" + "="*80)
    print(f"Running Quick Demo... RAG AGENT ")
    print(f"="*80 + "\n")

    # Check prerequisites
    if not check_prequisites():
        print("Please resolve the above issues and try again.")
        return False

    try:
        # Initialize configuration
        print(" ✅ Initializing RAG Agent Configuration...")
        config = RAGConfig(
            weaviate_url=os.getenv("WEAVIATE_URL", "http://localhost:8080"),
            collection_name="QuickStartDemo",
            embedding_model="sentence-transformers/all-MiniLM-L6-v2",
            llm_model="gpt-4o-mini",
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            chunk_size=1000,
            chunk_overlap=200,
            top_k_results=5,
        )

        # Initialize RAG Agent
        print("🤖 Initializing RAG Agent...")
        agent = RAGAgent(config)
        print("✅ RAG Agent initialized\n")

        # Get documents
        sample_dir = Path("sample_docs")
        documents = []

        # look for user documents
        for ext in ["*.pdf", "*.docx", "*.txt"]:
            documents.extend([str(f) for f in sample_dir.glob(ext)])

        # If no documents, create a sample
        if not documents:
            print("📄 No documents found, creating sample document...")
            sample_doc = create_sample_document()
            documents = [sample_doc]

        print(f"📚 Found {len(documents)} document(s) to process\n")

        # Ingest documents
        print("⚙️  Processing and ingesting documents...")
        print("   (This may take a minute for the first run...)")
        agent.ingest_documents(documents)
        print("✅ Documents ingested successfully\n")

        # Demo queries
        print("="*80)
        print("ASKING QUESTIONS")
        print("="*80 + "\n")

        demo_questions = [
            "What is this document about? Provide a brief summary.",
            "What are the key applications of AI mentioned in the document?",
            "What challenges or concerns are discussed?",
            "What are the main recommendations?"
        ]

        for i, question in enumerate(demo_questions, 1):
            print(f"\n💭 Question {i}: {question}")
            print("-" * 80)

            response = agent.query(question, return_sources=True)

            print(f"🤖 Answer:\n{response['answer']}\n")

            if 'sources' in response and response['sources']:
                print(f"📚 Sources used: {len(response['sources'])}")
                # Show first source
                first_source = response['sources'][0]
                print(
                    f"   → {first_source['metadata'].get('file_name', 'Unknown')}")

            print()

        # Interactive mode
        print("="*80)
        print("INTERACTIVE MODE")
        print("="*80)
        print("\nYou can now ask your own questions!")
        print("Type 'quit' or 'exit' to end the session.\n")

        while True:
            try:
                question = input("💭 Your question: ").strip()

                if question.lower() in ['quit', 'exit', 'q']:
                    print("\n👋 Thank you for using the RAG Agent!")
                    break

                if not question:
                    continue

                print()
                response = agent.query(question)
                print(f"🤖 Answer:\n{response['answer']}\n")

            except KeyboardInterrupt:
                print("\n\n👋 Session interrupted. Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error: {str(e)}\n")

        # Cleanup
        agent.close()

        print("\n" + "="*80)
        print("DEMO COMPLETED")
        print("="*80)
        print("\nNext steps:")
        print("1. Add your own PDF/DOCX files to sample_docs/")
        print("2. Explore advanced_examples.py for more features")
        print("3. Check README.md for detailed documentation")
        print("4. Customize configuration in .env file")
        print("\n")

        return True

    except Exception as e:
        logger.error(f"Error during demo: {str(e)}", exc_info=True)
        print(f"\n❌ Demo failed: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Check that Weaviate is running: docker-compose ps")
        print("2. Verify your OpenAI API key is set correctly")
        print("3. Check logs in rag_agent.log")
        return False


if __name__ == "__main__":
    success = run_quick_demo()
    sys.exit(0 if success else 1)
