**Semantic GraphRAG Engine**
A Graph Retrieval-Augmented Generation(GraphRAG) system developed for the Enterprise Digital Twin Engine university project.

The system combines semantic vector search, knowledge graph traversal and Large Language
Models (LLMs) to answer questions using document and graph evidence.

**Features**
PDF and Markdown document ingestion.
Document parsing and semantic chunking.
Entity extraction for Systems, Resources, and Roles.
Canonical URN-based entity references.
Vector embeddings using BAAI/bge-small-en-v1.5.
Neo4j graph database and native Vector search.
Hybrid retrieval combining vector similarity and graph expansion.
Configurable graph expansion (1 or 2 hops).
Local LLM answer generation using Ollama and Qwen2.5 3B.
FastAPI REST API.
Web interface for questions, answers, source documents, and graph context.
Unit and integration tests.


**Technology Stack**
Component and Technology

Programming Language : Python
API Framework : FastAPI 
Graph Database : Neo4j Aura
Embedding Model : BAAI/bge-small-en-v1.5
LLM : Ollama - Qwen2.5 3B
Vector Search : Neo4j Vector Index
Testing : Pytest 
Code Quality : Ruff
Frontend : HTML , CSS , JavaScript
Deployment : Docker and Docker Compose
CI/CD : GitHub Actions

**Requirements**
Python 3.11 or newer
Neo4j Aura database
Ollama
Git
Docker Desktop (for containerized deployment)


**Installation**

1. Clone the repository: git clone https://github.com/Mahavir036/edte-rag-service.git
cd edte-rag-service

2. Create a virtual environment : python -m venv .venv

Activate it on Windows : .venv\Scripts\Activate.ps1
Activate it on Linux/macOS : source .venv/bin/activate

3. Install dependencies : python -m pip install -e .



**Configuration**

Create a .env file in the project root and configure your Neo4j database connection.

Required configuration : NEO4J_URI=your_neo4j_uri
NEO4J_USERNAME=your_neo4j_username
NEO4J_PASSWORD=your_neo4j_password

Keep your actual credentials private. Never commit .env to GitHub.

**Ollama Setup**
Install Ollama and download the required model: ollama pull qwen2.5:3b

Make sure Ollama is running before starting the application.


**Running the Application**

Start the FastAPI server : python -m uvicorn src.main:app --reload

Available interface:
 Web interface : http://127.0.0.1:8000/
API documentation: http://127.0.0.1:8000/docs
Health check: http://127.0.0.1:8000/health



**API Endpoints**

1. Document Ingestion : POST /api/v1/rag/ingest

Upload and processes a PDF or Markdown document, extracts entities, generates embeddings and stores the information in Neo4j.

Example using curl : curl -X POST "http://127.0.0.1:8000/api/v1/rag/ingest" \
  -F "file=@sample_graph_test.md"


2. Question Answering : POST /api/v1/rag/query
 Endpoint: POST /api/v1/rag/query

Accepts a question and retrieves relevant information using vector similarity and graph expansion before generating an answer with the LLM: 

Example using curl:
curl-X POST "http://127.0.0.1:8000/api/v1/rag/query" \
  -H "Content-Type: application/json" \
  -d ' {
    "question":"Which roles are mentioned in the billing system?",
    "top_k":3,
    "expand_graph_hops": 1
  }'

Example response structure:
{
  "answer":"Generated answer based on retrieved evidence.",
  "sources":[
    {
      "text_snippet": "Relevant source document text...",
      "score":0.89
    }
  ],
  "graph_context": [
    {
      "entity_urn":"urn:role:finance_operator"
    }
  ]
}


The responce includes:
Generated answer
Retrieved source chunks
Similarity scores
Text snippets
Graph context
Related entities and relationships


**Docker Deployment**
Build and start the application using Docker Compose: docker compose up --build

The API will be available at: http://localhost:8000

To stop the containers: docker compose down

The Docker Compose configuration uses the .env file for database credentials and connects to Ollama running on the host machine.


**Testing**
Run unit and integration tests:
  python -m pytest -q

Run tests with coverage:
python -m pytest --cov=src --cov-report=term-missing

Run code quality checks:
   ruff check .

Run static type checking:
mypy src   



**Current Verification**
Latest local verification:

42 automated tests passing.
94% code coverage
Ruff checks passing.
Strict Mypy checks passing.
Neo4j database connectivity verified.
Vector retrieval and graph expansion tested.
FastAPI endpoints tested successfully.
Web interface tested successfully.
Docker deployment tested locally.
GitHub Actions CI workflow passing.

**Project Repository**
https://github.com/Mahavir036/edte-rag-service






