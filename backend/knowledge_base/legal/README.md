# Legal Knowledge Base

This directory contains legal documents that will be indexed into the RAG system.

## Directory Structure

```
legal/
├── statutes/          # Legal statutes and codes
├── case_law/          # Court cases and judgments
├── firm_docs/         # Firm-specific documents (templates, guides)
├── practice_areas/    # Documents organized by practice area
│   ├── criminal/
│   ├── family/
│   ├── corporate/
│   └── civil/
└── templates/         # Legal document templates
```

## Document Types Supported

- **PDF** (.pdf) - Court judgments, statutes, legal briefs
- **DOCX** (.docx) - Legal documents, templates
- **TXT** (.txt) - Plain text legal documents
- **MD** (.markdown) - Markdown formatted legal content

## Adding Documents

1. Place documents in appropriate subdirectories
2. Use descriptive filenames (e.g., `Section_498A_IPC_2023.pdf`)
3. Run ingestion script:
   ```bash
   python backend/scripts/ingest_documents.py
   ```

## Best Practices

- **Metadata**: Include practice area tags in filenames
- **Organization**: Group related documents by topic
- **Naming**: Use clear, descriptive names with dates
- **Versioning**: Keep track of document versions

## Example Documents to Add

### Statutes
- Indian Penal Code (IPC) sections
- Code of Criminal Procedure (CrPC)
- Code of Civil Procedure (CPC)
- Constitution of India articles

### Case Law
- Supreme Court judgments
- High Court decisions
- Landmark cases by practice area

### Firm Documents
- Client intake forms
- Legal research guides
- Practice area summaries
- FAQ documents
