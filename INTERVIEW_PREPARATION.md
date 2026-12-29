# DocuMind — Interview Guide

## 1. Probable interview questions

### Project overview

1. What problem does DocuMind solve, and who are the intended users?
2. Explain the complete document-chat flow from upload to rendered citation.
3. What are the main services and responsibilities in the repository?
4. Why did you choose FastAPI instead of Flask or Django?
5. How does Uvicorn differ from a WSGI server?
6. What trade-offs did you make by using an async framework with CPU-bound parsing and model calls?
7. What would you change first to scale this application beyond a single instance?
8. Which features are production-ready, and which are still pending or planned?
9. How did you design the system so the UI, API, and AI logic remain separated?
10. Explain the role of `PortalService` in the application.

### FastAPI and Python

11. How do dependency injection and `Depends` help in this codebase?
12. How do Pydantic models validate API and model-generated JSON?
13. What is the difference between `Sync` route functions and `async` route functions here?
14. Why does the application use `run_in_threadpool` or a thread pool for blocking work?
15. How are HTTP errors, validation errors, and unexpected exceptions handled?
16. Why does the project disable the default Swagger UI on `/docs` and provide a separate `/api-reference` route?
17. How does CORS differ from authentication and authorization?
18. How does this application prevent leaking exception details to API clients?
19. What protections are used around upload filenames and paths?
20. How would you implement pagination and filtering for reports safely?

### Authentication and authorization

21. Explain the three supported authentication modes: `local`, `sqlite`, and `jwt`.
22. Why should production require JWT authentication in this repository?
23. How are passwords hashed and verified?
24. What is the purpose of using a salt and `secrets.compare_digest`?
25. Why are login-session tokens hashed before being stored in SQLite?
26. Why is the browser login cookie HTTP-only and SameSite Strict?
27. How does password change revoke other active browser sessions?
28. How does the application enforce knowledge-base ownership?
29. What prevents one user from reading or deleting another user's knowledge base or reports?
30. How should JWT issuer, audience, subject, and expiration claims be validated?
31. How are cross-origin mutations blocked?
32. What additional authentication controls would you add for a real production deployment?

### RAG and retrieval

33. Explain Agentic RAG and how this project implements it.
34. What is the difference between dense retrieval and lexical retrieval?
35. Why does the system maintain both Chroma and SQLite FTS5 indexes?
36. How does Reciprocal Rank Fusion combine two rankings?
37. What happens if the rewritten follow-up query retrieves no matches?
38. How is conversational history used to rewrite a query?
39. Why are extracted document passages sent separately from system instructions?
40. How does reranking differ from retrieval?
41. How does the local cross-encoder reranker normalize its scores?
42. What happens if the configured Cohere reranker returns an invalid result shape?
43. Why should the application use the embedding profile stored in the index?
44. How does the system handle changing the embedding provider or model?
45. How are chunk size and overlap selected, and how do they affect retrieval quality?
46. How does page-aware chunking support source citations and source preview?
47. Why does the system deduplicate documents using SHA-256?
48. How is retrieval scoped to the selected knowledge base and authenticated owner?
49. What is an embedding-cache or search-cache use case in this repository?
50. How would you evaluate the retrieval quality of this RAG system?

### Prompting and guardrails

51. How does the application classify general chat versus document chat?
52. What happens if the intent router returns invalid structured JSON?
53. Why does the system retry invalid routing once?
54. How are greetings and small talk handled without retrieval?
55. How does the system prevent explicit citation requests from becoming general chat?
56. How are citations validated against the source chunks used in the current request?
57. Why does DocuMind return a no-evidence response when evidence is missing?
58. How would you reduce hallucinations in the answer-generation prompt?
59. What is the purpose of Pydantic strict mode and `Literal` fields in AI routes?
60. How can prompts be versioned and tested over time?

### Document ingestion

61. How are PDF, DOCX, and TXT documents parsed?
62. Which limits are enforced for uploaded documents?
63. How does the code detect and reject password-protected PDFs?
64. What is the repository's fallback behavior for image-only or scanned PDFs?
65. How are unsafe filenames and Windows path separators rejected?
66. Why is file-size validation performed against bytes rather than only `Content-Length`?
67. How does the system store chunk metadata, source pages, and document hashes?
68. How is an existing dataset index reused by an account?
69. How does the dataset fingerprint prevent stale reuse?
70. What would happen if a concurrent upload changed the dataset while indexing?

### LangGraph and workflow design

71. Explain the nodes and edges in the document-chat LangGraph.
72. How does typed `ChatState` help the workflow?
73. How would you add a fallback node or human approval node?
74. Why is the graph compiler useful instead of calling functions directly?
75. How does document analysis handle short versus long documents?
76. How are comparison differences for PDFs detected and merged?
77. Why are unchanged PDF pages skipped from model calls?
78. What custom instructions are supported by analysis and comparison?
79. How does human-in-the-loop feedback trigger a revised report?
80. What is the difference between a first-time result and a revision?

### Caching and performance

81. What fields are included in the document result cache key?
82. Why can analysis and comparison cache hits still receive a new review ID?
83. How does the application prevent duplicate concurrent generation for the same cache key?
84. What are the trade-offs of a process-memory cache?
85. Why would the cache need to move to Redis or another distributed store?
86. How does the search cache improve repeated queries?
87. How would you scale an embedding call for a batch of documents?
88. How would you improve latency for the first chat response?
89. How would you measure retrieval and generation latency separately?
90. What is the risk of setting model temperature to zero?

### Storage and data modeling

91. Why does the project use SQLite in addition to Chroma?
92. What is stored in each knowledge-base manifest?
93. How are conversations isolated by user and knowledge base?
94. How are general-chat and document-chat histories distinguished?
95. How is chat history restored after a browser refresh?
96. What local artifacts are stored under `sessions/`, `chroma/`, and `result_reviews/`?
97. What durability risks exist for a container with local filesystem state?
98. How would you migrate accounts, sessions, and Chroma to managed services?
99. What database migrations or schema-version strategy would you introduce?
100. How would you back up the application data safely?

### Security

101. How does the app validate PDF and DOCX uploads beyond checking filename extensions?
102. How are prompt injection attempts from document text handled?
103. Why is model-produced HTML or Markdown sanitized before rendering?
104. How are secrets loaded and kept out of source code?
105. What is the risk of storing local SQLite files on a container volume?
106. Why are request limits also stored in SQLite instead of only handled in memory?
107. How would you protect the API from abuse or distributed denial of service?
108. What security checks run in GitHub Actions?
109. Why might pip-audit exceptions for Chroma advisories be acceptable or unacceptable?
110. What additional network policies would you configure in AWS ECS?

### Observability and operations

111. What information is included in structured logs?
112. Why is a request ID useful across API calls and model workflows?
113. How does LangSmith tracing assist debugging?
114. Why should prompts and model outputs be masked or restricted in traces?
115. What should the `/api/health` endpoint include?
116. How are slow operations and provider failures logged?
117. What metrics should be added to a production dashboard?
118. How would you alert on provider errors, retrieval failures, or ECS task restarts?
119. How would you trace a request that fails between FastAPI and LangGraph?
120. How would you perform canary or blue-green deployment for this service?

### AWS and CI/CD

121. Explain the CI/CD pipeline from pull request to ECS deployment.
122. Why does deployment use GitHub Actions OIDC instead of long-lived AWS keys?
123. What permissions are required for ECR, ECS, and CloudWatch access?
124. How does the workflow create the ECS task definition and deploy it?
125. What happens if the ECS service is missing?
126. How does fail-fast monitoring detect a bad deployment?
127. Why is container state stored in a mounted volume if ECS tasks are ephemeral?
128. What is the purpose of AWS Secrets Manager in the task definition?
129. How would you configure HTTPS, a load balancer, DNS, and TLS certificates?
130. How would you implement persistent storage for Chroma and SQLite in ECS?

### Testing

131. How does the repository test chat routing and retrieval retries?
132. What mocks are used to test model calls without real API keys?
133. How do tests verify cross-user session isolation?
134. Why are password, login-session, and password-change tests important?
135. How are SSE streaming deltas tested?
136. What test cases would you add for malformed model JSON?
137. How would you test a PDF that exceeds page or character limits?
138. How would you test an embedding-provider outage?
139. How would you test cache concurrency and stale cache entries?
140. What is missing from the current test strategy for an interviewer to call this production-grade?

### Advanced and system-design questions

141. How would you move from local SQLite and JSON storage to PostgreSQL?
142. How would you replace Chroma's embedded persistent client with a managed vector database?
143. How would you support multiple concurrent ECS tasks with shared knowledge bases?
144. How would you implement distributed rate limiting and distributed caching?
145. How would you support document deletion and vector removal in an eventual-consistency system?
146. How would you version prompts, chunking settings, and embedding profiles?
147. How would you handle a 10,000-page document corpus?
148. How would you implement document-level access control rather than only user-level isolation?
149. How would you add OCR for scanned documents?
150. How would you add a model gateway, cost controls, and provider fallback?
151. How would you detect model drift and retrieval regression?
152. How would you build an offline evaluation dataset for citations and factual accuracy?
153. How would you monitor hallucination rate in production?
154. How would you implement feedback loops for the human-review workflow?
155. If asked to redesign DocuMind for 100,000 users, what would change and in what order?

## 2. Strong points to explain

These are the implementation choices that are especially useful to discuss in an interview:

- Hybrid retrieval with dense vector search and SQLite BM25, merged with RRF
- Cross-encoder reranking with local or Cohere implementations
- Session-scoped Chroma collections and owner-scoped knowledge bases
- Strict Pydantic AI routing and grounded-answer schemas
- Citation validation so only source IDs supplied by retrieved context are accepted
- SSE streaming for general and document chat
- Follow-up query rewriting and an original-query retry
- SHA-256 document deduplication and cache/result keys
- Separate hosted/local embedding profiles
- Human review and report revision support
- Structured logs, request IDs, LangSmith tracing, and offline evaluation
- GitHub Actions OIDC deployment to AWS ECS Fargate
- Bandit, pip-audit, Flake8, pytest, and Docker builds in CI

## 3. Weak points or areas to be transparent about

An interviewer may ask about limitations. It is better to state these directly than to oversell the project:

- Chroma and SQLite are local/embedded stores; they are not automatically shared across ECS tasks.
- Containers should not treat local `/app/output` state as durable without external storage.
- The task definition currently has `APP_ENV=development` and `AUTH_MODE=sqlite`; JWT and production hardening would need to be completed.
- The AWS ECS workflow deploys to a service if it exists, but creates no VPC, load balancer, DNS, or TLS configuration.
- AWS infrastructure monitoring and a distributed cache are not fully implemented.
- The in-memory result cache is process-local and disappears on restart.
- MCP integration, an LLM gateway, and distributed tracing dashboards are listed as pending.
- Prompt and retrieval evaluation is useful but not a substitute for larger real-world datasets.
- Image-only PDFs require OCR before text ingestion.
