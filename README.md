# Local Testing

## 1) Start a local HTTP server

From the project folder, run:

```bash
python3 -m http.server
```

Then open:

```text
http://localhost:8000/
```

This serves the project as a plain static website, which is a good way to test the `stlite` app locally before deploying it to GitHub Pages.

## 2) Expected folder structure

At minimum, keep these files in the project root:

```text
your-repo/
├─ index.html
└─ app.py
```

This matches the `stlite` pattern where `index.html` loads the app from `src="./app.py"`.

## 3) What to check locally

After opening the page locally, verify the following:

- The page loads at `http://localhost:8000/`.
- `index.html` loads `@stlite/browser` from the CDN and references `src="./app.py"`.
- File upload works via `st.file_uploader(...)`.
- The generated HTML report downloads via `st.download_button(...)`.

## Notes

- Local testing with a simple static HTTP server is closer to the final GitHub Pages setup than opening `index.html` directly from the filesystem.
- If local testing works, the same files can later be deployed to GitHub Pages as a static site.
