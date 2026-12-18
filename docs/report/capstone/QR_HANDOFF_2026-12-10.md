# Poster QR code: handoff (2026-12-10)

The TA's poster comments 1–5 are in `poster.tex` / `poster.pdf`, except the QR code (comment 5, second half). This note covers only that step.

## Before printing: the link must work

The QR target is `https://github.com/by2566-hash/poppy` (public). As of 2026-12-10, `origin/main` does **not** yet contain the report, poster, blog or the current `final-code/` (its README is the October phase-1 page). Before printing, the deliverables and an updated README need to be on `main`. Bo decides what is pushed and when.

## What to change in `poster.tex`

1. **QR code.** Place it in the reserved spot below the 99P logo: x 2440–2530 bp, y 155–255 bp from the top-left (about 1.3 in when printed). A comment in `poster.tex` marks the spot under the subtitle line. Keep it inside the header; the rule below it is at y 267. Use a high-contrast black-on-white code with its quiet zone.
2. **Footer.** Replace `\href{run:report.pdf}{\textbf{Report}} / \href{run:blog.html}{\textbf{Blog}}` (last `\labelat` before `}` of `\PosterPage`) with text along the lines of: `Report, blog and code: scan the QR code (top right) · Report names: ENUM, PCF-base, PCF-final`. The second part maps the poster's Baseline / Checked / Final to the report's names; keep that order.
3. Change nothing else.

## Build and check

```bash
cd /Users/yubo/Documents/Honda/poppy/docs/report/capstone && bash /private/tmp/honda-tex-build/build.sh poster
```

- Scan the code from the printed letter proof and from the screen.
- Check for no overlaps at 100% zoom, especially the header and the footer's right end (page edge at x 2592; other content ends by x 2536).
- Regenerate `poster_letter_proof.pdf`: same page placed on US Letter at 0.25 scale, offset (72, 90) — PyMuPDF `show_pdf_page(fitz.Rect(72, 90, 720, 522), poster, 0)`.

## Packaging after the QR is in (not yet done)

These still hold the **old** poster and need refreshing once, after the QR step:
- `poster_source.zip` (`main.tex` = `poster.tex`, `poster.pdf`, plus the new `figures/roadrage_baseline.png`, `figures/roadrage_final.png`)
- `share/Poppy_Team_Alignment_2026-12-07/{poster.pdf, poster_source.zip}`, `share/Poppy_final_2026-12-06/poster.pdf`
- `share/Poppy_final_2026-12-06.zip`, `share/Poppy_final_2026-12-07.zip`
