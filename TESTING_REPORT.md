# Customer Support AI Agent — Software Testing & Quality Report

**Project:** Customer Support AI Agent  
**Testing Date:** 30 November 2026  
**Testing Status:** Passed  
**Automated Tests:** 49 Passed  
**Code Coverage:** 97%

---

## 1. Executive Summary

The Customer Support AI Agent underwent automated testing, database validation, security testing, live Streamlit application testing and targeted LangGraph workflow testing.

The previously recorded application test baseline covered authentication, intent classification, AI tool execution, database operations, Retrieval-Augmented Generation (RAG), conversation management and customer-level order authorization. A subsequent targeted LangGraph test run validated the new workflow orchestration, including order tracking, policy RAG, clarification, fallback and error-handling paths.

The historical application-wide test and coverage figures below are retained as the previously recorded baseline. They have not been recalculated as part of the latest targeted LangGraph run.

### Overall Test Results

| Metric | Result |
|---|---:|
| Previously recorded application-wide tests | 49 |
| Previously recorded application-wide tests passed | 49 |
| Previously recorded application-wide failures | 0 |
| Previously recorded application-wide coverage | 97% |
| Previously recorded statements measured | 258 |
| Previously recorded uncovered statements | 7 |
| Previously recorded execution time | 193.97 seconds |
| Latest targeted LangGraph tests | 13 |
| Latest targeted LangGraph tests passed | 13 |
| Latest targeted LangGraph tests failed | 0 |
| Latest targeted LangGraph package coverage | 100% |
| Latest targeted LangGraph statements measured | 87 |
| Latest targeted LangGraph uncovered statements | 0 |
| Latest targeted LangGraph execution time | 31.93 seconds |

**Outcome:** The previously recorded application-wide baseline passed all 49 tests. The subsequent targeted LangGraph run also passed all 13 tests, with 100% statement coverage for the LangGraph package. These are separate test runs; they are not presented as a newly verified combined total.

---

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.11.4 |
| AI model | Qwen3 4B Instruct |
| AI runtime | Ollama |
| Application framework | Streamlit |
| Database | SQLite |
| ORM | SQLAlchemy |
| RAG | ChromaDB |
| Testing framework | Pytest 9.2.0 |
| Code coverage | Coverage.py 7.1.5 |
| Environment | Windows / Python Virtual Environment |
| Workflow orchestration | LangGraph |
| LangGraph automated testing | Pytest |
| LangGraph coverage | Coverage.py / pytest-cov |

---

## 3. Automated Testing Scope

The automated test suite covers the following functional areas.

| No. | Testing area | Validation |
|---|---|---|
| 1 | Authentication | Customer registration, login and password verification |
| 2 | Intent classification | Classification of customer support requests |
| 3 | AI tool calling | Order lookup and tool execution |
| 4 | Database connection | Session management and connection cleanup |
| 5 | Database models | Customer, order and conversation models |
| 6 | Chat repository | Conversation creation, message persistence and ownership |
| 7 | RAG | Knowledge retrieval and customer support policy content |
| 8 | Database initialization | Database table creation |
| 9 | Database seeding | Sample order insertion and updates |
| 10 | Security | Customer-level access restrictions |
| 11 | Exception handling | Database errors and transaction rollback |

---

## 4. Module-wise Code Coverage

The following results were generated using the Pytest coverage report.

| Application module | Coverage |
|---|---:|
| Authentication | 91% |
| Intent classifier | 100% |
| Agent tools | 100% |
| Chat repository | 100% |
| Database connection | 100% |
| Database initialization | 88% |
| Database models | 100% |
| Database seeding | 97% |
| RAG knowledge base | 96% |
| **Overall application coverage** | **97%** |

**Coverage summary:**
- Total statements: 258
- Covered statements: 251
- Uncovered statements: 7
- Overall coverage: 97%

---

## 5. LangGraph Workflow Automated Testing

The latest targeted automated run exercised the LangGraph workflow and its main routing and node behaviours.

### Test scenarios

| Test | Validation | Result |
|---|---|---|
| Order tracking workflow success | Routes an order request and returns the expected workflow response | Passed |
| Authenticated customer ID | Passes the authenticated customer ID to order lookup | Passed |
| Missing order ID | Handles an order request without an extracted order ID | Passed |
| Order ID extraction edge case | Avoids treating the plain word “order” as an order ID | Passed |
| Policy RAG workflow | Executes policy retrieval and response generation path | Passed |
| No retrieved chunks | Escalates when the knowledge base returns no chunks | Passed |
| Missing policy information | Escalates when the answer indicates the requested information is unavailable | Passed |
| RAG / LLM exception | Handles an exception from the policy-query path | Passed |
| Clarification routing | Sends unclear requests to fallback without running RAG | Passed |
| Unknown intent | Routes unsupported intent to human-support fallback | Passed |
| Rule-based classification | Uses classifier rules without LLM fallback | Passed |
| Additional LangGraph edge cases | Covered by the targeted workflow test module | Passed |

### Latest targeted coverage

| LangGraph module | Statements | Missed | Coverage |
|---|---:|---:|---:|
| `app/agent/langgraph_agent/nodes.py` | 50 | 0 | 100% |
| `app/agent/langgraph_agent/state.py` | 11 | 0 | 100% |
| `app/agent/langgraph_agent/workflow.py` | 26 | 0 | 100% |
| `app/agent/langgraph_agent/__init__.py` | 0 | 0 | 100% |
| **Total** | **87** | **0** | **100%** |

**Latest targeted command:**

```powershell
pytest -v test_langgraph_workflow_automated.py --cov=app.agent.langgraph_agent --cov-report=term-missing
```

**Latest targeted result:** 13 passed in 31.93 seconds; 100% statement coverage for the LangGraph package.

This is targeted package coverage, not a refreshed overall application coverage result.

---

## 5. Database Testing

Database testing validated the following scenarios:

1. Database initialization and table creation.
2. Insertion of three sample customer orders.
3. Updating existing orders without creating duplicates.
4. Handling missing customer records.
5. Transaction rollback when a database error occurs.
6. Database session cleanup.

### Sample Order Validation

| Order ID | Product | Status | Customer ID |
|---|---|---|---:|
| ORD1001 | Laptop | Shipped | 2 |
| ORD1002 | Mobile | Processing | 2 |
| ORD1003 | Headphones | Delivered | 2 |

All three sample orders were successfully associated with the registered customer account used for testing.

---

## 7. Security Testing

Customer-level authorization was validated through automated Python tests and the live Streamlit application.

### Order Ownership Test

| Scenario | Expected behaviour | Result |
|---|---|---|
| Authenticated owner accesses ORD1001 | Return order details | Passed |
| Different customer accesses ORD1001 | Deny access | Passed |
| Non-existent order is requested | Return not-found response | Passed |
| Missing customer ID | Reject unauthenticated request | Passed |

### Live Streamlit Security Validation

A separate test account named `Security Test Customer` was registered and used to attempt access to ORD1001.

The application returned:

> I'm sorry, but I couldn't find your order with ID ORD1001. It's possible the order doesn't exist or you may not have permission to access it.

The application did not disclose the order's customer name, product, status or delivery date.

**Outcome:** The tested customer-level order authorization scenarios behaved as expected.

---

## 8. AI and RAG Validation

The RAG implementation was exercised using customer support knowledge base queries.

The following areas were checked:

- Return policy retrieval.
- Refund policy retrieval.
- Order cancellation information.
- Delivery and order tracking information.
- Retrieval behaviour for a question about warranty information not documented in the knowledge base.

The real ChromaDB retrieval check returned relevant policy content for the supported policy queries. The warranty query did not have a dedicated warranty policy in the knowledge base, so retrieval returned generic content.

The application should avoid presenting unsupported policy information as fact and should direct customers to human support when the knowledge base does not contain the answer.

---

## 9. Live Application Testing

The Streamlit application was manually tested through its user interface.

| Test scenario | Observed result |
|---|---|
| Customer login | Successful |
| New conversation creation | Successful |
| Return policy query | Correct policy response |
| Delivery information query | Correct policy response |
| Order status lookup | Correct order details |
| Unauthorized order lookup | Access denied |
| Customer-specific order information | Verified |

The application successfully retrieved the updated ORD1001 record for the authorized customer.

---

## 10. Test Execution Commands

Run the complete automated test suite using:

```powershell
pytest -v --cov=app --cov-report=term-missing --cov-report=html
```

Run the HTML coverage report:

```powershell
start htmlcov/index.html
```

The HTML report is generated in the `htmlcov` directory.

---

## 11. Known Limitations and Future Improvements

Although the previously recorded application-wide baseline achieved 97% coverage and the latest targeted LangGraph package run achieved 100% coverage, additional validation is recommended before production deployment. A fresh full-suite run is required before reporting a new combined application-wide test count or coverage percentage.

Potential improvements include:

- Re-run the complete application test suite after the LangGraph changes and publish a refreshed overall test count and coverage figure.
- Additional tests for any remaining uncovered statements in the full application.
- Automated end-to-end tests through the Streamlit interface.
- Relevance thresholds for RAG retrieval.
- Explicit validation of unsupported questions and hallucination prevention.
- Load and performance testing.
- API and application security assessment.
- Production database migration and backup strategy.
- Centralized logging and monitoring.

The current test results should not be interpreted as a complete production security or performance certification.

---

## 12. Final Quality Assessment

The Customer Support AI Agent has passed its previously recorded application-wide automated test baseline and the subsequent targeted LangGraph workflow test run.

**Verified results currently available:**

- Previous application-wide baseline: 49 tests passed, 0 failed.
- Previous application-wide coverage: 97%.
- Latest targeted LangGraph run: 13 tests passed, 0 failed.
- Latest targeted LangGraph package coverage: 100% (87 statements, 0 missed).
- Customer-level order authorization validated in the previously recorded test cycle.
- Database initialization and seeding validated in the previously recorded test cycle.
- Live Streamlit functionality manually validated.
- Order tracking, policy RAG, clarification, fallback and exception paths covered by the targeted LangGraph tests.

**Reporting note:** The 49-test application-wide baseline and the 13-test LangGraph run are separate runs. A new full-suite run is needed before claiming a combined total or refreshed overall coverage percentage.

The project demonstrates practical implementation and testing of an AI-powered customer support workflow using Python, local LLM inference, RAG, SQLite and customer-level access control.

**Project Repository:**  
https://github.com/nithinkishore/customer-support-ai-agent

**Live Application:**  
https://customer-support-ai-assistant-nithin.streamlit.app

---

*Report updated on 30 November 2026.*
