# Adapter boundaries (design only)

Canonical writes must go through Ledger.put/ingest or a future equivalent transactional interface. Derived indexes are rebuildable.

- Graphiti: project explicitly reviewed temporal facts and their source IDs into a retrieval index. Treat returned facts as candidates, not canonical truth.
- Basic Memory: export reviewed records and syllabus entries as Markdown; re-import edited notes as new proposals with provenance.
- Cognee: extract candidate entities and relationships from approved source documents. Retain original source anchors and submit candidates for review.

Before implementation: pin versions, inspect licenses and security, define data handling and credential boundaries, and test against a synthetic fixture. No adapter calls, secrets, or external uploads are implemented in Build 001.
