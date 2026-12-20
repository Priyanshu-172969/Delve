import pathlib
import sys

p = pathlib.Path(r"c:\Users\Priyanshu\OneDrive\Desktop\DELVE\app\static\css\style.css")
t = p.read_text(encoding="utf-8")

edits = [
    (
        "/* ==========================================================================\n   9. LANDING PAGE (main/home.html) — Antigravity-Inspired Cursor Mesh\n   Fast, confident entrance timeline (fully settled in ~1.0s)\n   ========================================================================== */",
        "/* ==========================================================================\n   9. LANDING PAGE (main/home.html) — Antigravity-Inspired Cursor Mesh\n   Refined, premium entrance timeline (fully settled in ~1.3s)\n   ========================================================================== */",
    ),
    (
        "    margin: 0 0 1.25rem;\n    font-family: var(--dlv-font-display);\n    font-size: clamp(1.65rem, 4vw, 2.55rem);\n    line-height: 1.2;\n    color: var(--dlv-text);",
        "    margin: 0 0 1.6rem;\n    font-family: var(--dlv-font-display);\n    font-size: clamp(1.8rem, 4.4vw, 2.9rem);\n    line-height: 1.22;\n    color: var(--dlv-text);\n    text-wrap: balance;",
    ),
    (
        "    animation: dlv-blur-in 0.6s var(--dlv-ease) both;\n    animation-delay: calc(0.32s + var(--i, 0) * 0.06s);\n}\n\n.dlv-word--accent {\n    font-style: italic;\n    color: var(--dlv-accent);\n}\n\n.dlv-hero-desc {\n    max-width: 46ch;\n    margin: 0 0 2.25rem;\n    color: var(--dlv-muted);\n    font-size: clamp(1rem, 1.6vw, 1.12rem);\n    line-height: 1.65;\n    text-wrap: balance;\n    animation: dlv-blur-in 0.65s var(--dlv-ease) 0.52s both;\n}\n\n.dlv-hero-cta {\n    animation: dlv-cta-in 0.6s var(--dlv-ease) 0.68s both;\n}",
        "    animation: dlv-blur-in 0.7s var(--dlv-ease) both;\n    animation-delay: calc(0.52s + var(--i, 0) * 0.08s);\n}\n\n.dlv-word--accent {\n    font-style: italic;\n    color: var(--dlv-accent);\n}\n\n.dlv-hero-desc {\n    max-width: 46ch;\n    margin: 0 0 2.25rem;\n    color: var(--dlv-muted);\n    font-size: clamp(1rem, 1.6vw, 1.12rem);\n    line-height: 1.65;\n    text-wrap: balance;\n    animation: dlv-blur-in 0.7s var(--dlv-ease) 0.82s both;\n}\n\n.dlv-hero-cta {\n    animation: dlv-cta-in 0.7s var(--dlv-ease) 1.04s both;\n}\n\n/* Premium hero eyebrow label above the tagline */\n.dlv-hero-eyebrow {\n    margin: 0 0 0.85rem;\n}\n\n.dlv-hero-eyebrow .dlv-eyebrow {\n    margin: 0;\n    padding: 0.42rem 1rem;\n    font-size: 0.66rem;\n    letter-spacing: 0.2em;\n    background: rgba(255, 201, 60, 0.055);\n    border: 1px solid var(--dlv-line);\n    border-radius: 999px;\n    backdrop-filter: blur(8px);\n    -webkit-backdrop-filter: blur(8px);\n}",
    ),
]

for old, new in edits:
    if old not in t:
        print("MISSING:", old[:120].replace("\n", "\\n"))
        sys.exit(1)
    t = t.replace(old, new, 1)

p.write_text(t, encoding="utf-8")
print("CSS updated OK")
