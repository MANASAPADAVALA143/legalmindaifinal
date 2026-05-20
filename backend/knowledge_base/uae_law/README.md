# UAE legal knowledge base (PDFs)

Place downloaded PDFs in this folder, then run:

```bash
cd backend
python scripts/ingest_legal_kb.py --mode uae
```

Expected filenames (see `UAE_LAW_SOURCES` in `scripts/ingest_legal_kb.py`):

- `DIFC_Contract_Law.pdf`
- `DIFC_Employment_Law.pdf`
- `DIFC_Court_Rules.pdf`
- `ADGM_Commercial_Licensing.pdf`
- `ADGM_Arbitration_Rules.pdf`
- `UAE_Commercial_Companies_Law.pdf`
- `UAE_Labour_Law.pdf`

Other PDFs are ingested with default metadata.
