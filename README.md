# Customer Support AI Agent

An AI-powered, multi-user customer support application built using **Python, Streamlit, Ollama, Qwen3 4B, SQLite and Retrieval-Augmented Generation (RAG)**.

The application combines a locally hosted Large Language Model (LLM), Python business functions, persistent customer data and a policy knowledge base to handle customer enquiries such as order tracking, returns, refunds, delivery and cancellation policies.

The project demonstrates how Generative AI and agentic workflows can be integrated with application logic, database operations and knowledge retrieval to build a practical customer-support solution. The current implementation includes a LangGraph workflow that classifies requests and routes order enquiries, policy questions, and unclear or unsupported requests.

## Project Overview

Customer support teams frequently handle repetitive enquiries involving order status, delivery updates, returns and refunds.

This project provides an AI-powered interface where customers can authenticate, ask questions in natural language, retrieve order information and receive answers grounded in the available customer-support knowledge base.

The application uses Ollama for LLM execution, SQLite for persistent data and ChromaDB for vector-based knowledge retrieval.

## Key Features

### 1. Local LLM Integration
- Integrates Qwen3 4B through Ollama.
- Connects the Python application to the local model.
- Supports natural-language customer interactions.
- Includes an optional Ollama Cloud configuration.

### 2. Customer Authentication and Security
- Customer registration and login.
- Authenticated customer sessions.
- Customer-specific data access.
- Conversation ownership validation.
- Order lookup authorization to prevent cross-customer access.

### 3. Order Management and Tool Calling
- Integrates LLM tool calling with Python business functions.
- Uses a Python dispatcher to execute predefined tools.
- Retrieves order information from the SQLite database.
- Validates order IDs.
- Checks customer-to-order ownership before returning order information.

### 4. Persistent Database Integration
- SQLite database for application data.
- SQLAlchemy-based database models and operations.
- Persistent customer and order records.
- Persistent conversation and message history.

### 5. Retrieval-Augmented Generation (RAG)
- Uses ChromaDB as the vector database.
- Uses Sentence Transformers (`all-MiniLM-L6-v2`) for text embeddings.
- Loads customer-support policies from a Markdown knowledge-base document.
- Splits policy content into searchable chunks.
- Retrieves relevant information based on customer questions.
- Uses document fingerprinting to avoid unnecessary re-indexing when the source document has not changed.
- Caches the embedding model for reuse.

### 6. Policy-Grounded Customer Support
The knowledge base currently covers:

- Order tracking
- Delivery policy
- Return policy
- Refund policy
- Cancellation policy
- Customer support escalation

The assistant is instructed not to invent unsupported policy details. When the knowledge base does not contain the requested information, it directs customers to human support.

### 7. LangGraph Agent Orchestration
- Uses LangGraph `StateGraph` to coordinate the customer-support workflow.
- Maintains shared state for customer ID, query, intent, response, tool result, clarification and escalation status.
- Classifies incoming requests before routing them.
- Routes order-tracking requests to the authenticated order lookup node.
- Routes policy and general-support questions to the RAG policy-query node.
- Routes unclear or unsupported requests to clarification or human-support fallback.
- Uses the authenticated customer ID supplied by the application, not an identity inferred by the LLM.

### 8. Streamlit Customer Interface
- Interactive customer-support chat interface.
- Login and registration workflow.
- Customer session management.
- Persistent conversation history.
- New conversation functionality.
- Order-related and policy-related enquiries.
- AI provider and model information in the interface.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Customer-facing interface |
| Ollama | Local LLM execution |
| Qwen3 4B | Language model |
| Ollama Python SDK | Model integration |
| SQLite | Persistent data storage |
| SQLAlchemy | Database models and operations |
| ChromaDB | Vector database |
| Sentence Transformers | Text embeddings |
| all-MiniLM-L6-v2 | Embedding model |
| RAG | Knowledge retrieval and grounded responses |
| LangGraph | Stateful agent workflow orchestration |
| Pytest | Automated testing |
| pytest-cov / Coverage.py | Code coverage measurement |
| Pydantic | Data validation support |
| Git & GitHub | Version control |
| VS Code | Development environment |

## Application Architecture

The application follows a modular architecture:

1. **Presentation Layer:** Streamlit interface for customer interaction.
2. **Authentication Layer:** Registration, login and session management.
3. **Agent Layer:** LLM interaction, Python tools and business-function execution.
4. **Database Layer:** SQLite persistence, customer records, orders and conversations.
5. **Knowledge Retrieval Layer:** ChromaDB indexing, embeddings and policy retrieval.
6. **Workflow Orchestration Layer:** LangGraph state, classification, conditional routing, order lookup, policy-query and fallback nodes.
7. **LLM Layer:** Ollama and Qwen3 4B for natural-language understanding and response generation.

## AI Agent Workflow

### LangGraph Workflow

1. The authenticated customer submits a message through Streamlit.
2. The application passes the authenticated customer ID and query into LangGraph state.
3. The classification node identifies the request intent and whether clarification is needed.
4. Conditional routing sends the request to the relevant node:
   - `ORDER_TRACKING` → order-tracking node.
   - Policy and general-support intents → policy-query node using RAG.
   - Unclear or unsupported intents → fallback node.
5. The order-tracking node extracts the order ID and calls the Python lookup function with the authenticated customer ID.
6. The lookup validates customer-to-order ownership before returning order details.
7. The policy-query node retrieves policy chunks from ChromaDB and supplies the context to Qwen3 4B.
8. If policy information is unavailable, the model response is empty, or an error occurs, the workflow can request human support.
9. LangGraph returns the response and workflow metadata to the application.

The current design is one coordinated customer-support workflow with classification, order-tracking, policy-query and fallback nodes. It should not be described as multiple independent autonomous agents.

## Project Structure

The project is organized into modular application components. The following represents the main structure; individual test and migration files may evolve as development continues.

```text
customer-support-ai-agent/
│
├── app/
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── intent_classifier.py
│   │   ├── tools.py
│   │   └── langgraph_agent/
│   │       ├── __init__.py
│   │       ├── nodes.py
│   │       ├── state.py
│   │       └── workflow.py
│   │
│   ├── database/
│   │   ├── __init__.py
│   │   ├── chat_repository.py
│   │   ├── connection.py
│   │   ├── init_db.py
│   │   ├── models.py
│   │   └── seed_db.py
│   │
│   └── rag/
│       ├── __init__.py
│       └── knowledge_base.py
│
├── Knowledge_Base/
│   └── support_policies.md
│
├── Assets/
│
├── streamlit_app.py
├── interactive_agent.py
├── requirements.txt
├── .gitignore
├── README.md
├── test_langgraph_nodes_edge_cases.py
├── test_langgraph_rag.py
├── test_langgraph_workflow.py
├── test_langgraph_workflow_automated.py
└── other test_*.py files
```

Generated local database and vector-index files are excluded from Git using `.gitignore`.

## Installation and Setup

### Prerequisites

- Python 3.11 or compatible version
- Ollama installed
- Git
- Visual Studio Code (recommended)

### Step 1: Clone the Repository

```bash
git clone https://github.com/nithinkishore/customer-support-ai-agent.git

cd customer-support-ai-agent
```

### Step 2: Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv

.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Install Ollama

Download Ollama:

https://ollama.com/download

Pull the Qwen3 4B model:

```bash
ollama pull qwen3:4b
```

Ensure Ollama is running locally before launching the application.

### Step 5: Launch the Application

```bash
streamlit run streamlit_app.py
```

Open the application in your browser:

```text
http://localhost:8501
```

Register a customer account or log in to begin interacting with the assistant.

The database initialization and knowledge-base indexing are handled by the application initialization workflow.

## Knowledge Base Configuration

The current policy document is:

```text
Knowledge_Base/support_policies.md
```

It contains the policies used by the RAG workflow.

To update the customer-support policies:

1. Edit `support_policies.md`.
2. Save the document.
3. Restart or refresh the application as required.
4. The indexing workflow checks the document fingerprint and re-indexes when the source changes.

The assistant should not invent policy details that are absent from the knowledge base.

## Testing and Validation

The application has been validated through manual Streamlit interactions, component-level tests and automated LangGraph workflow tests.

| Test Area | Validation |
|---|---|
| LangGraph workflow | Classification, conditional routing and node execution |
| Order lookup | Valid order, missing order ID and order-ID extraction |
| Order security | Authenticated customer ID passed to the order lookup |
| RAG workflow | Policy retrieval and grounded response path |
| Unsupported policy | Escalation when retrieved context does not support an answer |
| Error handling | RAG / LLM exception handling and empty model response |
| Clarification | Unclear requests route to fallback without running RAG |
| Unknown intent | Human-support fallback |
| Classification | Rule-based classification without LLM fallback |

### Latest LangGraph Automated Test Result

- **13 automated tests passed.**
- **100% statement coverage** for the `app.agent.langgraph_agent` package in the latest targeted test run.
- Coverage in that run: `nodes.py` 100%, `state.py` 100%, `workflow.py` 100%, and `__init__.py` 100%.

These figures apply specifically to the LangGraph package and the targeted test command; they are not a claim of 100% coverage for the entire application.

## Performance Observations

Response times vary depending on model initialization, hardware resources, query complexity and retrieval operations.

During local testing, the following response times were observed:

- Return-policy question: approximately 6–12 seconds in separate tests.
- Refund-policy question: approximately 5–6 seconds in separate tests.
- Unsupported warranty question: less than 1 second in one test.

These are individual observations, not formal benchmark results or guaranteed response times.

## Current Scope and Limitations

The current application is a working local prototype and is not yet a production-ready customer-support platform.

Implemented:
- Local LLM integration with Ollama and Qwen3 4B.
- Customer authentication and session management.
- SQLite database persistence.
- Conversation and message history.
- Customer-specific order authorization.
- Python business-function / tool calling.
- RAG-based policy retrieval with ChromaDB.
- LangGraph stateful workflow orchestration.
- Intent classification and conditional routing.
- Order-tracking, policy-query and fallback nodes.
- Clarification and human-support escalation paths.
- Streamlit customer interface.
- Automated LangGraph tests with 100% package-level statement coverage in the latest targeted run.

Not yet established as production capabilities:
- Public cloud deployment.
- Production-grade monitoring and observability.
- Formal load and scalability testing.
- Comprehensive independent security audit.
- Production integrations with external order-management systems.
- Live human-agent handoff integration.
- Production-grade evaluation of retrieval relevance and answer quality.

## Future Enhancements

1. Improve retrieval relevance evaluation and add safeguards for low-confidence retrieved context.
2. Integrate a real human-agent handoff and escalation-management system.
3. Integrate external CRM and order-management systems.
4. Add application monitoring, logging and analytics.
5. Conduct formal load, scalability and security testing.
6. Implement secure cloud deployment.
7. Add an administrative dashboard for customer-support operations.

## Business Value

The project demonstrates how AI agents can support business operations by:

- Automating repetitive customer enquiries.
- Connecting natural-language requests to deterministic business functions.
- Providing policy-grounded customer responses.
- Maintaining customer-specific conversation history.
- Protecting access to customer and order information.
- Reducing manual effort for routine support activities.
- Establishing a modular foundation for enterprise AI customer-service solutions.

## Author

**Nithin Kishore R S**

AI Project Manager | Automotive Embedded Software | Generative AI | Agentic AI | PMP Certified

LinkedIn: https://www.linkedin.com/in/nithinkishorers

GitHub: https://github.com/nithinkishore

Project Repository: https://github.com/nithinkishore/customer-support-ai-agent

---

*This project is being developed as a practical portfolio initiative to demonstrate the application of Generative AI, Retrieval-Augmented Generation and agentic workflows to real-world business processes.*
