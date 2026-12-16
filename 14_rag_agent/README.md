# Repository RAG agent

This agent retrieves relevant passages from the repository's Python learning
examples using BM25 lexical search, then asks the configured ADK model to answer
with those passages as context. Indexed paths are included in search results so
the agent can cite its sources. The index is built in memory at startup; it does
not include Python files inside `14_rag_agent` or hidden/tooling directories.

Run an interactive console session:

```bash
python -m 14_rag_agent.deployment
```

Run the ADK web UI and chat API on localhost:

```bash
python -m 14_rag_agent.deployment --server
```

The chat endpoint is `POST /api/chat`; a health check is available at
`GET /api/health`. Configure `ADK_MODEL` and Google credentials using the same
environment setup as the other ADK examples.
