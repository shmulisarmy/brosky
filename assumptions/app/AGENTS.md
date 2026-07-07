# Purpose

- Render every indexed assumption as an interactive layered dependency graph.

# Ownership

- `index.html` owns application structure and controls.
- `styles.css` owns layout and visual language.
- `app.js` loads Markdown assumptions, computes graph depth, renders connections, and manages interaction.

# Local Contracts

- Load assumption data from `../index.md` and the linked Markdown files; do not maintain a duplicate assumption dataset.
- Graph depth is derived from `Depends on` edges: core assumptions appear first and dependent assumptions appear farther away.
- Show title and assumption text directly on nodes; show complete metadata and relationships in the detail panel.
- Preserve cross-links and multiple-parent relationships rather than forcing a strict tree.
- The app must remain usable without external libraries or network access.

# Work Guidance

- Keep graph rendering deterministic so the same assumption graph has a stable visual arrangement.
- Make dense graphs navigable through zoom, pan, search, category filtering, focus mode, and click-through details.
- Degrade gracefully when one Markdown file fails to load and report the missing node visibly.

# Verification

- Serve the repository root with `python3 -m http.server 4173`.
- Open `http://127.0.0.1:4173/assumptions/app/`.
- Confirm the displayed node count matches the assumption index.
- Confirm search, category filters, node selection, relationship links, zoom, pan, fit, and focus mode work.

# Child DOX Index

- No child DOX files.
