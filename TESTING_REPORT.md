# Customer Support AI Agent — Software Testing & Quality Report

**Project:** Customer Support AI Agent  
**Testing Date:** 29 November 2026  
**Testing Status:** Passed  
**Automated Tests:** 49 Passed  
**Code Coverage:** 97%

---

## 1. Executive Summary

The Customer Support AI Agent underwent automated testing, database validation, security testing and live Streamlit application testing.

The testing process verified the main application components, including authentication, intent classification, AI tool execution, database operations, Retrieval-Augmented Generation (RAG), conversation management and customer-level order authorization.

### Overall Test Results

| Metric | Result |
|---|---:|
| Total automated tests | 49 |
| Tests passed | 49 |
| Tests failed | 0 |
| Overall code coverage | 97% |
| Total statements measured | 258 |
| Uncovered statements | 7 |
| Test execution time | 193.97 seconds |

**Overall outcome:** All 49 automated tests passed successfully.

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

## 6. Security Testing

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

## 7. AI and RAG Validation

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

## 8. Live Application Testing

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

## 9. Test Execution Commands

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

## 10. Known Limitations and Future Improvements

Although the automated test suite achieved 97% coverage, additional validation is recommended before production deployment.

Potential improvements include:

- Additional tests for the remaining uncovered statements.
- Automated end-to-end tests through the Streamlit interface.
- Relevance thresholds for RAG retrieval.
- Explicit validation of unsupported questions and hallucination prevention.
- Load and performance testing.
- API and application security assessment.
- Production database migration and backup strategy.
- Centralized logging and monitoring.

The current test results should not be interpreted as a complete production security or performance certification.

---

## 11. Final Quality Assessment

The Customer Support AI Agent has successfully completed the current automated testing cycle.

**Final results:**

- 49 automated tests passed.
- 0 automated test failures.
- 97% overall code coverage.
- Customer-level order authorization validated.
- Database initialization and seeding validated.
- Live Streamlit functionality manually validated.

The project demonstrates practical implementation and testing of an AI-powered customer support workflow using Python, local LLM inference, RAG, SQLite and customer-level access control.

**Project Repository:**  
https://github.com/nithinkishore/customer-support-ai-agent

**Live Application:**  
https://customer-support-ai-assistant-nithin.streamlit.app

---

*Report prepared on 29 November 2026.*