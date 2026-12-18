---
name: motionsites-design-research
description: >-
  Research publicly accessible MotionSites design references and free templates
  using web search and browser inspection, compare candidates, and translate
  layout, typography, color, and motion patterns into DELVE's Flask, Jinja2,
  Bootstrap 5, and vanilla JavaScript stack without paid subscriptions or API keys.
---

# MotionSites Design Research (Zero-Cost Public Workflow)

Use this skill when researching landing pages, dashboards, auth/quiz forms, or UI sections from MotionSites (`https://motionsites.co/` / `https://motionsites.ai/`) to inform DELVE frontend design decisions.

> **Zero-Cost & Honesty Policy:** This plugin intentionally does **not** configure the paid MotionSites MCP server or require a `MOTIONSITES_MCP_KEY`. Do not claim an authenticated MotionSites MCP connection is active, do not request paid keys/subscriptions, and do not attempt to bypass paywalls or login gates. Use only publicly accessible pages, previews, free templates, and open design documentation.

## Workflow

### 1. Search Publicly Accessible References
Query `https://motionsites.co/` and `https://motionsites.ai/` using Antigravity's `search_web` tool and/or the `browser` subagent to locate public showcases and free templates matching the target need:
- **Industry / Domain:** EdTech, AI learning tools, SaaS, research/knowledge platforms.
- **Page / Section Type:** Landing hero, feature bento/grid, study dashboard, quiz/document upload form, auth views, navigation, or footer.
- **Visual Style:** High-contrast dark or clean editorial light, glassmorphism, subtle ambient motion, structured typography.

### 2. Compare Multiple Candidates (Do Not Pick the First Match)
Collect **at least 3 distinct references** before recommending a direction. Compare them in a concise table covering:
- Visual hierarchy and layout grid
- Typography scale and contrast
- Color palette and surface treatment
- Motion/interaction style and cognitive load
- Suitability for DELVE's educational quiz/study workflow

### 3. Extract Publicly Visible Design Details
From free template pages and live public previews (using `browser` inspection when visual verification of spacing, motion, or layout is needed), extract:
- **Typography:** Font weights, display-to-body ratio, tracking, line height.
- **Spacing & Layout:** Container widths, section rhythm, card padding, grid breakpoints.
- **Color & Surfaces:** Background depth, border hairlines, glass/surface opacity, accent restraint.
- **Motion & Interaction:** Entrance timing, easing curves, hover/focus feedback, scroll choreography.
- **Available Prompt/Source:** Include free public prompt/structure details when openly published. If a specific template's prompt or source is behind a paid tier, state clearly that it is gated and base your analysis strictly on the public preview.

### 4. Evaluate Fit for DELVE
Filter extracted ideas against DELVE's product needs:
- Keep patterns that improve clarity, hierarchy, scannability, and calm focus during studying and quiz review.
- Reject heavy 3D/WebGL clutter, distracting continuous motion near reading/quiz text, or low-contrast decorative text.

### 5. Adapt to DELVE's Stack
Translate approved patterns into concrete implementation guidance for DELVE:
- **Templates:** Semantic HTML inside Jinja2 (`app/templates/`), extending `base.html` or preserving existing blocks, `url_for(...)` routes, CSRF/WTForms fields, and flashed message regions.
- **Layout & Components:** Bootstrap 5 grid, utilities, modals, alerts, and collapse/dropdown primitives enhanced with scoped custom CSS (`dlv-*` or page-scoped classes in `app/static/css/`).
- **Motion:** Pure CSS transitions/keyframes plus small, progressive-enhancement vanilla JS (`IntersectionObserver`, CSS class toggles) in `app/static/js/`, respecting `@media (prefers-reduced-motion: reduce)`.
- **Forbidden:** Never propose React, Next.js, Vite, Tailwind CSS, or JSX/TSX code for DELVE.
