# Data foundation v0.1

The initial importer accepts local JSON arrays or dictionaries of records. It stores original record content, source identifiers, SHA-256 hashes and explicit patch labels. No live provider adapter is implemented yet: actual export schemas, download endpoints, licensing and coverage must be verified before adding one.

## Usage (Python 3.10+)

    python theorycraft.py import --patch PATCH --category skills --source SOURCE_URL --file skills.json
    python theorycraft.py search --patch PATCH Impale
    python -m unittest discover -s tests

Search is literal, case-insensitive for ASCII, and scans JSON payloads; it does not establish mechanical compatibility. Importing the same patch/category/source replaces its previous records. Do not use identical source labels for different datasets. Patch labels are supplied by the caller and not automatically verified.

## Acceptance criteria for real data

- Inspect provider schema and identify record boundaries.
- Verify actual patch and source provenance.
- Count skills, supports, ascendancies and uniques.
- Compare sample modifier wording with PoE2DB.
- Run Impale search and manually classify matches.

Synthetic fixtures are not game data. No gameplay conclusions are validated by these tests.
