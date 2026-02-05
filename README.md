# Obsidian Publish (Selective)

This repo publishes only Obsidian notes tagged `#publish` to **Netlify** (or compatible host) using MkDocs.

## How it works
1. Put notes under `vault/` in this repo (or use the sync script).
2. Add `#publish` (inline) or `tags: [publish]` in YAML frontmatter.
3. Push to `main`.
4. **Netlify** detects the push, runs the publish script, builds the site, and deploys it.

## Important privacy note
Private notes must **never** be committed to this repo. The script only controls what gets **published**, not what gets **uploaded to GitHub**. Keep private notes outside the repo.

## Structure
- `vault/` — your Obsidian notes you intend to publish selectively.
- `scripts/publish_notes.py` — copies only `#publish` notes into `docs/`.
- `mkdocs.yml` — MkDocs config.
- `netlify.toml` — Netlify build configuration.

## Wikilinks
`[[Note]]` and `[[Note|Label]]` are rewritten to markdown links if the target note is published. Links to non-published notes are replaced with plain text to avoid broken links.

## Optional configuration
Set `VAULT_DIR` and `DOCS_DIR` env vars if you want custom paths:

```bash
VAULT_DIR=your-vault DOCS_DIR=docs python scripts/publish_notes.py
```

## First-time setup (Netlify)
1. Log in to [Netlify](https://www.netlify.com/).
2. Click **"Add new site"** -> **"Import from specific repository"**.
3. Choose **GitHub** and select this repository.
4. Netlify will detect `netlify.toml` and automatically configure the build settings.
5. Click **"Deploy"**.

That’s it — publishing is fully automated on every push to `main`.

## Automatic Sync & Publish
To automatically clone your local vault, publish, and push changes:
```bash
./scripts/sync_vault.sh /path/to/your/local/obsidian/vault
```
This will:
1. **Selectively Sync**: Scans your local vault and copies **only** files with `#publish` tag (inline or frontmatter) to `vault/`. Private notes are ignored.
2. Run the publisher script to build the site.
3. Commit and push changes to the repository.
