Feature: UI native PGTK glyph/face/font/ligature/image/fringe & childframe renderer

@bad @P0
Scenario: Bad path 1 — Corrupt image data or missing font family degrades cleanly during Cairo/Pango redraw
  Given a live PGTK GUI frame in ./artifacts/tools/bloodmacs
  When corrupt image bytes or an unavailable font family are rendered
  Then Bloodmacs falls back cleanly without crashing the GTK3 draw loop or leaking Cairo/Pixbuf handles
  And invariant: every temporary drawing surface is freed at frame redraw completion

@happy @P0
Scenario: Happy path 1 — Faces, fonts, ligatures, fringes, inline images, and childframes render on live PGTK surface
  Given a live PGTK GUI frame in ./artifacts/tools/bloodmacs
  When a buffer with colored faces, Unicode/ligatures, fringe bitmaps, PNG/SVG image, and parent-frame childframe is displayed
  Then PangoCairo/HarfBuzz renders the frame cleanly and pixel metrics match live geometry
