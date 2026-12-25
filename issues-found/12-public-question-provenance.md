# Administrative labels in inherited question provenance

**What:** The inherited question JSON includes administrative labels in its provenance field. The follow-up initially copied that metadata unchanged.

**Impact:** Those labels are unsuitable for public artifacts. They do not appear in model prompts and have no effect on responses or scoring.

**Fix/status:** Preserve immutable research inputs and their recorded hashes. `selective-abstention/public_questions.json` replaces only the synthetic provenance field. The validator checks that all other fields are identical. `export_public.py` creates a separate publication copy with descriptive question metadata and export-specific file hashes. Compute-record hashes still refer to the original inference inputs, as disclosed in the export note. Use that copy for publication; do not publish the preserved research question metadata verbatim.
