# notebook-renderer

React renderer for executed Jupyter notebooks (`.ipynb`), with a Python companion library (**nbview**) for structured rich outputs.

The renderer reads standard nbformat JSON and renders markdown, code, images, math, and custom **nbview** directives. Legacy stdout marker blocks (an older extension format) are still supported for backward compatibility.

---

## Table of contents

- [How other renderers do this](#how-other-renderers-do-this)
- [Architecture](#architecture)
- [Installation](#installation)
- [Distribution](#distribution)
- [Quick start (demo)](#quick-start-demo)
- [Using in a React app](#using-in-a-react-app)
- [Authoring notebooks (nbview)](#authoring-notebooks-nbview)
- [MIME directive schema](#mime-directive-schema)
- [Collapsed cells](#collapsed-cells)
- [Migrating from stdout markers](#migrating-from-stdout-markers)
- [Legacy stdout marker reference](#legacy-stdout-marker-reference)
- [Development](#development)
- [Roadmap](#roadmap)

---

## How other renderers do this

Most serious notebook rendering stacks **do not** use stdout magic strings or IPython cell magics as their primary extension mechanism. They use **library code in notebook cells** that writes **structured data into `output.data`** (MIME bundles) or **cell/notebook metadata**.

| Project | How authors opt in | What the renderer reads |
|---------|-------------------|-------------------------|
| **Plotly / Bokeh / Altair / IPyWidgets** | `import` library, call `show()` / `display()` | Vendor MIME types (`application/vnd.plotly.v1+json`, widget MIME, etc.) |
| **nbconvert / Jupyter Book / Quarto** | Standard notebook outputs + optional preprocessors | Standard + custom MIME; HTML via templates |
| **nteract transforms / jupyter-react** | Same as above — MIME → React component map | `output.data[mimeType]` |
| **Voila / Thebe** | Re-execute notebook; kernel uses normal `display()` | Live or saved MIME bundles |
| **This project (nbview)** | `from nbview import Slider` | `application/vnd.nbview.v1+json` |
| **Legacy stdout markers** | `print("…:start#slider")` etc. | Fragile stdout string parsing |

**Library code in cells** is the norm because:

1. The contract lives in **saved notebook JSON**, not in ephemeral runtime behavior.
2. Outputs validate at authoring time and render the same in JupyterLab, nbconvert, and a custom React site.
3. Any renderer can support a new MIME type without re-implementing IPython magics.

**IPython magics** (`%%foo`) are idiomatic for **cell execution** (“run this cell differently”), not for **rich output artifacts** (sliders, collapsible blocks, frame sequences). A magic would still need to emit MIME JSON underneath; nbview skips the indirection and calls `IPython.display.display()` directly.

**Cell tags** (`nbview-collapsed`) *are* idiomatic — Jupyter metadata is the standard way to mark cell-level UI hints.

---

## Architecture

```
┌─────────────────────┐     Run + Save      ┌──────────────────────────────┐
│  Jupyter notebook   │ ──────────────────► │  .ipynb (nbformat JSON)      │
│  import nbview      │                     │  cells + outputs + metadata  │
└─────────────────────┘                     └──────────────┬───────────────┘
                                                           │
                                                           │ fetch / import
                                                           ▼
                                              ┌──────────────────────────────┐
                                              │  NotebookViewer (React)      │
                                              │  • markdown / code / images  │
                                              │  • nbview MIME directives    │
                                              │  • legacy stdout fallback    │
                                              └──────────────────────────────┘
```

**Repo layout**

```
notebook-renderer/
├── src/                      # React library + demo app entry
│   ├── NotebookViewer.jsx    # Main component
│   ├── directives/           # MIME + legacy parsers
│   └── components/           # Slider, CodeCell, CollapsibleOutput
├── nbview/                   # Python package (pip install)
│   └── nbview/               # Slider, schema, display helpers
├── public/notebooks/         # Demo .ipynb files
└── scripts/                  # Demo generation, retrofit, smoke tests
```

---

## Installation

This repo contains **two installable pieces**. Most projects need both: `nbview` for authoring, `NotebookViewer` for the site.

### Python (notebook authors)

```bash
# From a local clone (development)
pip install -e "./nbview[dev]"

# From Git (no PyPI publish yet)
pip install "git+https://github.com/YOUR_USER/notebook-renderer.git#subdirectory=nbview"
```

Requires **IPython** at runtime in the notebook (`pip install ipython` or use Jupyter). Optional: `matplotlib` for `Slider().figure()`.

### JavaScript (React sites)

```bash
# Demo / development — clone and install
git clone https://github.com/YOUR_USER/notebook-renderer.git
cd notebook-renderer
npm install
```

**Peer dependencies** (install in your app if importing the component): `react`, `react-dom`, `@mui/material`, `@emotion/react`, `@emotion/styled`, `react-markdown`, `remark-gfm`, `remark-math`, `rehype-katex`, `katex`, `react-syntax-highlighter`.

---

## Distribution

### Recommended model: two packages, one repo

| Package | Registry | Audience | Status |
|---------|----------|----------|--------|
| **nbview** | PyPI | Notebook authors | Ready to publish (`nbview/pyproject.toml`) |
| **notebook-renderer** | npm | React / static sites | Works via Git path; npm publish needs a build step (see below) |

Keep them in one monorepo so the MIME schema (`application/vnd.nbview.v1+json`) stays in sync.

### Option A — Git monorepo (works today)

Link the renderer from another local project before publishing to npm:

```bash
# In your site's package.json
"notebook-renderer": "file:../notebook-renderer"

# Python
pip install -e ../notebook-renderer/nbview
```

```jsx
import { NotebookViewer } from 'notebook-renderer/src/library';
import 'notebook-renderer/src/NotebookViewer.css';
```

### Option B — PyPI + npm (best for wider use)

1. **Publish `nbview` to PyPI** — already setuptools-ready; add GitHub Actions `twine upload`.
2. **Publish `@scope/notebook-renderer` to npm** — requires:
   - Remove `"private": true` from `package.json`
   - Add a library build (e.g. `tsup` / Rollup) emitting `dist/` + TypeScript types
   - Declare `peerDependencies` for React/MUI/markdown stack
   - Export `NotebookViewer`, directive parsers, and CSS

### Option C — Copy vendored (simplest, least maintainable)

Copy `src/` into your app. Only worth it for a single frozen site; prefer A or B.

### Serving notebooks

Place executed `.ipynb` files where your static host can serve them (e.g. `public/notebooks/`). The viewer fetches JSON via `notebookPath`. No server-side execution required for readers.

---

## Quick start (demo)

```bash
cd notebook-renderer
npm install
pip install -e "./nbview[dev]"
npm test
npm start          # http://localhost:3000
```

Demo notebooks in `public/notebooks/`:

| File | Purpose |
|------|---------|
| `nbview-demo.ipynb` | Minimal nbview MIME examples |
| `*-nbview.ipynb` | Long-form notebook retrofitted to nbview |
| `*-sample.ipynb` | Short excerpt using legacy stdout markers |

Regenerate demo files:

```bash
npm run generate:demo-notebook
```

---

## Using in a React app

```jsx
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { NotebookViewer } from 'notebook-renderer/src/library';
import 'notebook-renderer/src/NotebookViewer.css';

function NotebookPage() {
  return (
    <NotebookViewer
      notebookPath="/notebooks/my-post.ipynb"
      title="My Post Title"
      backLink="/blog"
    />
  );
}
```

### `NotebookViewer` props

| Prop | Type | Description |
|------|------|-------------|
| `notebookPath` | `string` | URL to fetch `.ipynb` JSON (required unless `notebookData` set) |
| `notebookData` | `object` | Pre-loaded nbformat object (skips fetch) |
| `title` | `string` | Override title (else `metadata.title` or `"Notebook"`) |
| `backLink` | `string \| ReactNode` | Back navigation (string `href` or custom element) |
| `maxWidth` | MUI container size | Default `"md"` |
| `fontFamily` | `string` | CSS font stack for prose |

### Programmatic access

```js
import {
  parseNbviewDirective,
  parseLegacySliders,
  NBVIEW_MIME,
  NBVIEW_COLLAPSED_TAG,
} from 'notebook-renderer/src/directives';
```

---

## Authoring notebooks (nbview)

Install nbview in the kernel you use to run the notebook, then import in a cell:

```python
from nbview import Slider
```

### Text slider

```python
with Slider() as slider:
    slider.text("Frame 1: board state")
    slider.text("Frame 2: after move")
```

### Capture stdout as a frame

Useful when refactoring print-based visualization:

```python
with Slider() as slider:
    slider.capture(game.pretty_print_grid)
```

Or pass a slider through your own API:

```python
def predict(self, output_grid=False, slider=None):
    if output_grid:
        self.game.pretty_print_grid(slider=slider)

with Slider() as slider:
    agent.predict(output_grid=True, slider=slider)
```

### Matplotlib frames

```python
with Slider() as slider:
    for i in range(5):
        plt.plot(...)
        slider.figure()
```

### Collapsed slider output

```python
Slider().text("...").show(collapsed=True)
```

Each `show()` publishes one `display_data` output. Re-run the cell and save the notebook before publishing to the web.

---

## MIME directive schema

**MIME type:** `application/vnd.nbview.v1+json`

### Slider

```json
{
  "version": 1,
  "kind": "slider",
  "collapsed": false,
  "frames": [
    { "type": "text", "value": "frame content" },
    { "type": "image/png", "value": "<base64>" }
  ]
}
```

Frame types: `text`, `image/png`, `image/jpeg`.

### Collapsed wrapper

```json
{
  "version": 1,
  "kind": "collapsed",
  "directive": { "version": 1, "kind": "slider", "frames": [...] }
}
```

Validation runs in Python via `nbview.schema.validate_directive()` before display.

---

## Collapsed cells

Tag a code cell in Jupyter (**View → Cell Toolbar → Tags**):

```
nbview-collapsed
```

Or in JSON: `"metadata": { "tags": ["nbview-collapsed"] }`.

The code cell renders collapsed by default; outputs stay independently collapsible.

---

## Migrating from stdout markers

If you have notebooks that use stdout marker blocks for sliders or collapsed output, migrate to nbview:

1. `pip install nbview` (or editable install from this repo).
2. Replace slider print blocks with `Slider()` (see [Authoring](#authoring-notebooks-nbview)).
3. Refactor frame prints to `slider.text(...)` or `slider.capture(fn)`.
4. Tag long setup cells with `nbview-collapsed`.
5. Re-run affected cells and save the notebook.

**Batch retrofit** (transform source + existing outputs without re-executing) is available via scripts in `scripts/`. Legacy outputs continue to render until you migrate.

---

## Legacy stdout marker reference

Supported for backward compatibility only. Marker strings are defined in `src/directives/constants.js` (`LEGACY`).

| Marker pattern | Purpose |
|----------------|---------|
| `{prefix}:start#slider` | Start slider block |
| `{prefix}:end#slider` | End slider block |
| `{prefix}:frame#start` | Start one text frame |
| `{prefix}:frame#end` | End one text frame |
| `{prefix}:minimized` | Collapsed code/output (prefer `nbview-collapsed` tag) |

New notebooks should use nbview MIME directives instead.

---

## Development

```bash
npm test                    # pytest + JS directive smoke tests
npm run test:python         # nbview unit tests only
npm run test:directives     # parse demo notebooks without a browser
npm run build               # production static build
```

### Adding a MIME directive kind

1. Extend `nbview/nbview/schema.py` and `display.py`.
2. Add parser branch in `src/directives/mime.js`.
3. Add React UI in `src/components/`.
4. Add tests in `nbview/tests/` and a demo notebook cell.

---

## Roadmap

- [ ] npm package with bundled `dist/` and TypeScript types
- [ ] PyPI publish for `nbview`
- [ ] Optional `%%nbview_collapsed` cell magic (sugar over cell tags)

---

## License

Add a license before public distribution (MIT recommended for dual Python/JS repos).
