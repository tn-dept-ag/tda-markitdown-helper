# MarkItDown Helper Agent Notes

This repository contains a small internal tool for converting files to Markdown with MarkItDown.

## Scope

- Keep changes small and focused on the desktop app, Streamlit app, shared conversion logic, and launch scripts.
- Preserve the current two-option shape of the tool: Streamlit and desktop.
- Do not reintroduce a CLI unless the user explicitly asks for it.

## Working rules

- Prefer ASCII-only edits unless a file already uses non-ASCII text.
- Keep generated artifacts, virtual environments, caches, build outputs, and packaged binaries out of Git.
- Update `README.md` with a current `Last Updated` date when making significant changes.
- Validate Python edits with `py_compile` when possible.

## Verification

- For Python changes, run a syntax check or the narrowest practical smoke test.
- For Windows launchers, keep the commands simple and predictable for coworkers.


## Python Setup and Commands

- Python 3.11, as specified in `.devcontainer/devcontainer.json`. Package manager: pip.
- Install production dependencies with `pip install -r requirements.txt` and development dependencies (includes JupyterLab) with `pip install -r requirements-dev.txt`.
- Lint Python with `ruff check .`. Code should follow PEP 8 conventions, which ruff enforces.
- Run `pytest` only when tests exist.
- Run notebooks with `jupyter lab`.
- Test notebook and script changes before committing.

## Manual Review Checks

- Markdown: check heading levels, links, and list indentation.
- JSON, YAML, and TOML: validate syntax, indentation, and required fields.
- Python: inspect imports, naming, indentation, and side effects.

## Spatial Data Storage

- Never commit large binary spatial files (`.shp`, `.gdb`, `.tif`, `.gpkg`, and similar). `.gitignore` holds the full blocklist.
- Store raw data in `data/raw/` and processed outputs in `data/processed/`. Both folders are git-ignored; do not commit raw downloads.
- Document schema, CRS, and data transformations in notebooks or `docs/`.

## Spatial Data Practices

- State the CRS explicitly for every spatial operation. Never assume a CRS; verify it against metadata, shapefiles, or GeoJSON properties.
- Check for null geometries, self-intersections, or invalid coordinates before processing.
- For datasets over 100 MB, use `geopandas` chunking, spatial indexing, or filtering.

## Environment Variables and Secrets

- If a local `.env` file is used, keep it git-ignored. Keep ArcGIS Online credentials, API keys, portal URLs, service names, and other sensitive configuration there.
- Never commit credentials, tokens, or `.env` contents.

## ArcGIS Online and Enterprise Safety

- Before changing hosted layers, items, sharing settings, schemas, views, replicas, web maps, notebooks, or scheduled jobs, confirm the target portal URL and signed-in account, and identify item IDs and service names.
- Prefer dry-run behavior for new scripts.
- Never overwrite services or truncate data without explicit user confirmation.

## Script Networking Constraints

- **Corporate Proxy:** TDA team members operate behind a Zscaler corporate proxy.
- **External Requests:** Configure Python scripts to trust the local Zscaler certificate if needed.
- **TLS/SSL:** Do not disable certificate verification in production scripts.
