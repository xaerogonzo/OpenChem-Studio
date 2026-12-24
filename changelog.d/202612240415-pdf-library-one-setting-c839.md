### The paper library's location is one setting
- Eight tools, benchmark scripts and tests that hard-coded the maintainer's `Sci Downloads` path now read `OPENCHEM_PDF_LIBRARY` first (the old path stays the fallback), so moving the library is a one-line environment change.
- The fourteen absolute `local =` entries in `docs/sources.toml` are filenames now, as the field is documented; an absolute path made `library / local` ignore the setting.
