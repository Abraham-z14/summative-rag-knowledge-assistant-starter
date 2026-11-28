
# Local RAG-Powered Knowledge Assistant

## Project Overview

A local full-stack AI application that allows employees and support agents to ask questions about an approved internal knowledge base.

The application uses Retrieval-Augmented Generation (RAG) to retrieve relevant document chunks, provide context to a local language model, and return generated answers with source information.

All retrieval and model inference are performed locally.

## User Needs and Scenario

Employees need reliable access to internal onboarding procedures, product support instructions, security guidelines, and workplace policies.

The assistant is designed to:

- Reduce time spent searching internal documentation.
- Provide relevant answers based on approved knowledge.
- Display source documents and supporting excerpts.
- Acknowledge insufficient information instead of inventing answers.
- Help users verify information before making important decisions.

Source-backed answers are important because fluent AI responses are not necessarily accurate. Users must be able to compare generated answers against the original documentation.

## Technology Stack

- Python 3.10
- Flask
- Flask-CORS
- React
- Vite
- ChromaDB
- Ollama
- llama3.2 generation model
- nomic-embed-text embedding model
- Python Requests
- python-dotenv
- Git and GitHub

The original starter architecture has been preserved.

## Application Architecture

```text
React Frontend
      |
      v
Flask Question API
      |
      v
RAG Service
      |
      +--> Ollama Embedding Model
      |
      +--> ChromaDB Vector Retrieval
      |
      +--> Context Relevance Filtering
      |
      +--> Prompt Construction
      |
      +--> Ollama Generation Model
      |
      v
Answer and Retrieved Sources
      |
      v
React Frontend
```

## Project Structure

```text
summative-rag-knowledge-assistant-starter/
├── client/
│   ├── src/
│   │   └── App.jsx
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
├── server/
│   ├── knowledge_base/
│   │   ├── onboarding.txt
│   │   ├── product_support.txt
│   │   ├── security_guidelines.txt
│   │   └── workplace_faq.txt
│   ├── app.py
│   ├── config.py
│   ├── documents.py
│   ├── vector_store.py
│   ├── rag_service.py
│   ├── seed_knowledge_base.py
│   ├── requirements.txt
│   ├── Pipfile
│   └── .env.example
├── .gitignore
└── README.md
```

## Prerequisites

Install the following tools:

- Python 3.10
- Node.js and npm
- Ollama
- Git

A computer with sufficient available memory for local model inference is recommended.

Development and testing were performed using Ubuntu through Windows Subsystem for Linux (WSL).

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Abraham-z14/summative-rag-knowledge-assistant-starter.git
cd summative-rag-knowledge-assistant-starter
```

### 2. Configure the Python backend

```bash
cd server
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Verify dependency compatibility:

```bash
python -m pip check
```

NumPy 1.26.4 and PostHog 3.7.0 are explicitly pinned for compatibility with the provided ChromaDB version.

### 3. Configure environment variables

From the server directory:

```bash
cp .env.example .env
```

The local .env file is excluded from Git.

### 4. Prepare Ollama

Ensure the local Ollama service is running. If necessary, start it in a separate terminal:

```bash
ollama serve
```

Download the required models:

```bash
ollama pull llama3.2
ollama pull nomic-embed-text
```

Verify installed models:

```bash
ollama list
```

Verify service connectivity:

```bash
curl http://localhost:11434/api/tags
```

### 5. Index the knowledge base

From the server directory with the Python virtual environment activated:

```bash
python seed_knowledge_base.py
```

Observed output:

```text
Loaded 4 documents.
Prepared 9 chunks.
Stored 9 chunks in collection 'knowledge_assistant'.
```

The vector database is generated locally and does not need to be committed to GitHub.

Repeated seeding uses stable chunk IDs and upsert operations to avoid duplicating existing records.

### 6. Install frontend dependencies

From the project root:

```bash
cd client
npm install
```

## Environment Configuration

The following values are configured through environment variables.

| Variable | Default | Purpose |
|---|---|---|
| OLLAMA_BASE_URL | http://localhost:11434 | Local model service URL |
| GENERATION_MODEL | llama3.2 | Answer generation |
| EMBEDDING_MODEL | nomic-embed-text | Text embeddings |
| CHROMA_PATH | ./chroma_db | Persistent database location |
| COLLECTION_NAME | knowledge_assistant | Vector collection name |
| KNOWLEDGE_BASE_PATH | ./knowledge_base | Source document directory |
| TOP_K | 3 | Maximum retrieved chunks |
| MAX_RETRIEVAL_DISTANCE | 1.0 | Retrieval relevance threshold |
| TEMPERATURE | 0.2 | Generation temperature |
| CLIENT_ORIGIN | http://localhost:5173 | Allowed frontend origin |
| FLASK_DEBUG | True | Local development debugging |
| ANONYMIZED_TELEMETRY | False | Disable anonymous Chroma telemetry |

Relative paths are resolved from the working directory. Run backend commands from server/.

The retrieval distance threshold is experimental and was selected using observed retrieval distances from the provided knowledge base.

## Running the Application

Use separate terminals for the backend and frontend.

### Terminal 1: Backend

From the project root:

```bash
cd server
source .venv/bin/activate
python -m flask --app app run --port 5555 --no-reload
```

Backend address:

http://127.0.0.1:5555

Health endpoint:

http://127.0.0.1:5555/api/health

Automatic reloading is disabled to reduce unnecessary process duplication on memory-constrained systems.

### Terminal 2: Frontend

From the project root:

```bash
cd client
npm run dev
```

Open the application in a browser:

http://127.0.0.1:5173

Alternatively, use:

http://localhost:5173

The frontend should display "Backend is running."

The Vite development server proxies API requests to Flask on port 5555.

The Flask root URL does not serve a webpage and may return HTTP 404. The React frontend provides the user interface.

### Terminal 3: Diagnostics

A separate terminal can be used for Git commands, testing, and resource monitoring.

Stop the development servers with Ctrl+C in their respective terminals when finished.

## API Documentation

### GET /api/health

Confirms that the Flask backend is running.

Example response:

```json
{
  "status": "ok",
  "message": "Backend is running."
}
```

### POST /api/ask

Accepts a JSON object containing a user question.

Example request:

```json
{
  "question": "What should employees do if they receive a suspicious email?"
}
```

Example response structure:

```json
{
  "answer": "Generated answer based on retrieved context.",
  "sources": [
    {
      "title": "Security Guidelines",
      "source": "security_guidelines.txt",
      "chunk_index": 1,
      "excerpt": "Relevant knowledge base text."
    }
  ]
}
```

The example illustrates the response format. Actual generated answers and retrieved chunks may vary.

### HTTP Status Codes

| Status | Description |
|---|---|
| 200 | Successful answer or insufficient-information response |
| 400 | Missing or invalid question |
| 500 | Unexpected internal error |
| 502 | Local model service communication failure |
| 504 | Local model request timeout |

The API validates that a question is a non-empty string before invoking the RAG workflow.

## RAG Workflow

1. Load the approved text documents.
2. Divide documents into approximately 120-word chunks with 25-word overlap.
3. Generate embeddings using nomic-embed-text.
4. Store embeddings, document text, and source metadata in ChromaDB.
5. Convert the user's question into an embedding.
6. Retrieve the closest available document chunks.
7. Filter chunks using the configured retrieval distance threshold.
8. Construct a prompt containing relevant knowledge base context.
9. Generate an answer using llama3.2.
10. Return the answer and retrieved source excerpts to React.

If no chunks satisfy the relevance threshold, the assistant returns an insufficient-information response without calling the generation model.

Retrieved sources are provided for verification. Their inclusion does not guarantee that every source contributed directly to the generated answer.

## Resource Management

The development computer reported approximately 7.64 GiB of physical RAM, with 3.6 GiB available to the WSL environment.

Initial generation attempts encountered significant memory pressure.

The following optimizations were implemented:

- Unload the embedding model after each embedding request.
- Unload the generation model after each completed generation request.
- Process embedding and generation sequentially.
- Use a 2048-token generation context window.
- Limit generated output to 256 tokens.
- Use a 300-second generation request timeout.
- Disable Flask automatic reloading.

After a successful RAG request, approximately 2.8 GiB of WSL memory was available, and neither model remained loaded.

These changes reduce retained memory usage at the cost of additional model-loading time.

## Testing and Verification

### Backend Verification

The following checks were successfully completed:

- Python dependency compatibility.
- Python syntax validation.
- 768-dimensional embedding generation.
- Loading four knowledge base documents.
- Persistent storage of nine document chunks.
- Reseeding without duplicate records.
- Relevant source retrieval.
- Retrieval result limit protection.
- Standalone local model generation.
- Complete backend RAG execution.

Five dedicated vector retrieval verification cases passed.

Eleven Flask API verification cases passed, including:

- Health endpoint.
- Seven invalid request cases.
- Valid request and response formatting.
- Simulated model connection failure.
- Simulated model timeout.

The Flask API checks used mocked RAG responses where appropriate. Live model integration was tested separately.

### Manual Browser Verification

Three sample questions were submitted through the React interface.

#### Test 1: Dashboard Login

Question:

What should I do if I cannot log into the product dashboard?

Expected source:

product_support.txt

Observed results:

- The frontend submitted the question successfully.
- The backend returned an answer and source excerpts.
- The answer correctly identified email verification and password reset procedures.
- Some additional instructions concerned slow dashboard performance rather than login failures.
- The initial prompt refinement caused an incorrect insufficient-information response.
- Simplifying the prompt restored answer generation.

Assessment: Functional integration with partially accurate grounding.

Observed browser response time: approximately three minutes.

#### Test 2: Suspicious Email

Question:

What should employees do if they receive a suspicious email?

Expected source:

security_guidelines.txt

Observed results:

- The frontend displayed a generated answer.
- The answer correctly advised against clicking suspicious links or downloading attachments.
- The answer correctly recommended reporting the message.
- The answer referenced the Security Guidelines.
- The answer omitted the conditional procedure for employees who had already clicked a suspicious link.

Assessment: Mostly accurate, but incomplete.

#### Test 3: Unsupported Question

Question:

How far away is the moon?

Observed response:

I could not find enough relevant information in the provided knowledge base to answer that question.

Observed results:

- The assistant acknowledged insufficient information.
- No irrelevant supporting sources were displayed.
- No unsupported factual answer was generated.

Assessment: Passed.

### Observed Backend Response Times

Earlier direct RAG service tests produced the following measurements:

| Question | Response Time |
|---|---:|
| Dashboard login | 130.65 seconds |
| Suspicious email | 88.57 seconds |
| Distance to the Moon | 2.26 seconds |

These measurements are hardware-dependent and are not guaranteed performance targets.

### Frontend Build Verification

```bash
npm run build
```

The production build completed successfully.

- Vite version: 5.4.21
- Modules transformed: 31
- Build time: 1.08 seconds

## Refinements Made During Development

- Corrected the embedding API request to use input instead of prompt.
- Added dependency compatibility pins.
- Implemented persistent vector storage.
- Preserved document metadata during retrieval.
- Added configurable retrieval relevance filtering.
- Added input validation and API error handling.
- Optimized local model memory management.
- Refined and simplified grounding instructions.
- Increased source excerpt length to improve verification.
- Verified the complete frontend-to-backend workflow.

## Known Limitations

### Generation Performance

CPU-based generation can take several minutes on systems with limited memory.

### Answer Grounding

The local language model can combine information from different procedures, omit conditional instructions, or incorrectly decline answerable questions.

Retrieved sources may include documents that are semantically related but not directly useful to the answer.

Users should verify important answers against the original source material.

### Retrieval Threshold

The distance threshold was calibrated using a small set of sample questions. It does not guarantee reliable relevance detection for every possible question.

### GPU Discovery

ONNX Runtime reported a GPU discovery warning during development. The warning did not prevent embedding generation, retrieval, or application startup.

### Frontend Dependency Audit

The npm audit reported two vulnerabilities:

- One moderate vulnerability.
- One high vulnerability.

The audit identified an esbuild development-server vulnerability affecting the starter dependency tree.

The automatic forced fix proposed upgrading Vite to a new major version. This was not applied because it could introduce breaking changes to the starter application.

These vulnerabilities remain unresolved. The application is intended only for controlled local development and should not be exposed publicly or used with sensitive information.

## Future Improvements

- Improve document chunking to preserve complete procedures.
- Evaluate more questions to calibrate retrieval thresholds.
- Add a reranking stage for improved source relevance.
- Improve factual grounding and conditional instruction handling.
- Evaluate faster or more capable local models where permitted.
- Add automated regression tests.
- Improve loading indicators for slow generation.
- Review and upgrade vulnerable dependencies with compatibility testing.
- Add stronger answer evaluation and source attribution.

## Git and Maintenance

Development was organized into meaningful implementation milestones.

Generated files and local configuration are excluded from version control, including:

- Python virtual environments.
- Python cache files.
- Local .env configuration.
- Generated Chroma databases.
- Node.js dependencies.
- Generated frontend build files.

The knowledge base, implementation files, dependency specifications, environment template, and documentation are retained in the repository.

## Conclusion

The project demonstrates a functioning local full-stack RAG knowledge assistant integrating React, Flask, ChromaDB, and Ollama.

The application successfully retrieves knowledge base content, generates answers, displays source excerpts, and rejects the tested unsupported question.

Manual verification also identified limitations in answer accuracy, source relevance, generation speed, and dependency security that should be addressed in future development.
