# Office Vault

A selective Obsidian vault publisher built with [Quartz v4](https://quartz.jzhao.xyz/). Only notes tagged with `#publish` are published to the web.

## How it works
1. Notes from your local Obsidian vault are selectively synced to `content/`.
2. Only notes with `#publish` tag (inline or in frontmatter) are copied.
3. Quartz builds a beautiful static site from these notes.
4. The site automatically deploys to Netlify on every push.

## Important privacy note
Private notes must **never** be committed to this repo. The sync script filters by the `#publish` tag before copying files, ensuring only intended content reaches the repository.

## Structure
- `content/` — Published Obsidian notes (filtered by #publish tag).
- `scripts/sync_vault.sh` — Syncs notes from your local vault.
- `scripts/sync_selective.py` — Filters notes by the #publish tag.
- `quartz.config.ts` — Quartz configuration.
- `netlify.toml` — Netlify build configuration.

## Automatic Sync & Publish
To sync your local vault, publish, and push changes:
```bash
./scripts/sync_vault.sh /path/to/your/local/obsidian/vault
```
This will:
1. **Selectively Sync**: Scans your local vault and copies **only** files with `#publish` tag to `content/`. Private notes are ignored.
2. Commit and push changes to the repository.
3. Netlify automatically builds and deploys the site.

## First-time setup (Netlify)
1. Log in to [Netlify](https://www.netlify.com/).
2. Click **"Add new site"** -> **"Import from Git"**.
3. Choose **GitHub** and select this repository.
4. Netlify will detect `netlify.toml` and automatically configure the build settings.
5. Click **"Deploy"**.

## Local Development
To preview the site locally:
```bash
npx quartz build --serve
```
Then open http://localhost:8080

## Why Quartz?
- ✅ **Native Obsidian Support**: Handles wikilinks, callouts, LaTeX, and more.
- ✅ **No Manual Indexes**: Auto-generates file listings and navigation.
- ✅ **Beautiful Design**: Clean, modern digital garden aesthetic.
- ✅ **Fast Search**: Full-text search built-in.
