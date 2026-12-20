# Car Loan Compass

Plain-English car loan guides for New Jersey drivers, published on GitHub Pages.

- Posts: `content/posts/<slug>.md` (front matter: title, short, desc, lede, date, cat, optional photo and photo_alt).
- Planned posts and dates: `content/calendar.csv`.
- Build: `python3 src/build.py` writes the site into the repository root. Only posts dated today or earlier (New York time) are built.
- A daily GitHub Actions job (`.github/workflows/publish.yml`) rebuilds and publishes posts when their date arrives.

Markdown extras: `:::tldr`, `:::tip`, `:::warn` blocks; `[text](post:slug)` links to other posts (plain text until that post is live); `::dealer Heading` adds the publisher's box.
