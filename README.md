**Semantic GraphRAG Engine**
A Graph Retrieval-Augmented Generation(GraphRAG) system that combines semantic vector search, Knowledge graph traversal, and Large Language graph traversal, and Large Language Models(LLMs) to answer question using document and graph evidence.

**Features**
PDF and Markdown document ingestion.
Document parsing and semantic chunking.
Entity extraction for Systems, Resouces, and Roles.
Canonical URN-based entity references.
Vector embeddings using BAAI/bge-small-en-v1.5.
Neo4j graph database and native Vector search.
Hybrid retrieval combining vector similarity and graph expansion.
Configurable graph expansion (1 or 2 hops).
Local LLM answer generation using Ollama and qwen2.5:3b.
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

**Requirements**
Python 3.11 or newer
Neo4j Aura database
Ollama
Git


**Installation**
Clone the repository: git clone https://github.com/Mahavir036/edte-rag-service.git
cd edte-rag-service

Create a virtual environment : python -m venv .venv

Activate it on Windows : .venv\Scripts\Activate.ps1

Install dependencies : pip install -e .



**Configuration**
Create a .env file in the project root and configure your Neo4j database connection.

Required configuration : NEO4J_URI=your_neo4j_uri
NEO4J_USERNAME=your_neo4j_username
NEO4J_PASSWORD=your_neo4j_password

Keep your actual credentials private. Never commit .env to GitHub.

Make sure Ollama is installed and the required model is available: ollama pull qwen2.5:3b


**Running the Application**

Start the FastAPI server : python -m uvicorn src.main:app --reload

Open the Web interface : http://127.0.0.1:8000/

Open interactive API documentation: http://127.0.0.1:8000/docs



**API Endpoints**
1. Document Ingestion : POST /api/v1/rag/ingest

Upload and processes a document, extracts entities, generates embeddings and stores the information in Neo4j.

2. Question Answering : POST /api/v1/rag/query

Example request:
{
  "question": "Which roles are mentioned in the billing system?",
  "top_k": 3,
  "expand_graph_hops": 1
}

The responce includes:
Generated answer
Retrieved source chunks
Similarity scores
Text snippets
Graph context
Related entities and relationships


**Testing**
Run unit and integration tests:
  pytest -q

Run code quality checks:
   ruff check .


**Current Verification**
34 automated tests passing.
Ruff checks passing.
Neo4j database connectivity verified.
Vector retrieval and graph expansion tested.
FastAPI endpoints tested successfully.
Web interface tested successfully.

**Project Repository**
https://github.com/Mahavir036/edte-rag-service






