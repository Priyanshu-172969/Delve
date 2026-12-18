---
name: react-bits-adaptation
description: >-
  Search and inspect free open-source React Bits components via the
  rb (delve-design-companion_rb) shadcn MCP server (preferring -JS-CSS variants), analyze
  dependencies and accessibility, and adapt suitable animation or visual effects
  into DELVE's HTML, Jinja2, CSS, Bootstrap 5, and vanilla JavaScript stack.
---

# React Bits Visual Effect Adaptation

Use this skill when discovering, inspecting, and translating animated text, backgrounds, cards, or micro-interactions from React Bits (`https://reactbits.dev/`, `https://github.com/DavidHDev/react-bits`) into DELVE's existing frontend stack.

> **Reference-Only Rule:** React Bits is used strictly as a free, MIT-licensed design and motion reference. **Never** run `npx shadcn add` into DELVE, **never** install React/Tailwind/npm frontend build tools, and **never** paste JSX, TSX, React hooks, or Tailwind utility classes into DELVE files.

## Workflow

### 1. Search the React Bits Registry
Use the `rb` (`delve-design-companion_rb`) MCP tools configured by this plugin:
1. Call `get_project_registries` (or `list_items_in_registries` / `search_items_in_registries` with `registries: ["@react-bits"]`) to discover relevant components across categories (text animations, backgrounds, scroll/reveal wrappers, interactive cards, cursors, UI controls).
2. If the MCP server is unavailable, fall back to reading the public registry JSON directly (`https://reactbits.dev/r/registry.json` and `https://reactbits.dev/r/<Component>-JS-CSS.json`) or checking `https://reactbits.dev/` / `https://github.com/DavidHDev/react-bits`.

### 2. Inspect `-JS-CSS` Variants First
When calling `view_items_in_registries` (or `get_item_examples_from_registries`), **always select the `-JS-CSS` variant first** (for example, `@react-bits/SplitText-JS-CSS` or `@react-bits/FadeContent-JS-CSS`) rather than `-TS-TW` or `-JS-TW`. Plain JavaScript + CSS variants expose exact keyframes, CSS variables, DOM structure, and animation math without TypeScript or Tailwind noise.

### 3. Evaluate Educational SaaS Suitability
Assess each candidate for DELVE (an AI-assisted study and quiz platform):
- **High fit:** Subtle hero headline entrances, scroll-triggered section reveals, clean card spotlight/hover depth, calm atmospheric backgrounds, gentle progress/score feedback.
- **Low fit:** Heavy full-screen WebGL shaders on text-dense quiz/review pages, aggressive cursor hijacking, or unreadable kinetic typography.

### 4. Audit Dependencies & Browser Compatibility
Before adapting an effect, document:
- **Source dependencies** reported by the registry (e.g., `gsap`, `ogl`, `three`, `framer-motion`).
- **Zero-dependency translation feasibility:** Prefer rewriting simple entrance, fade, blur, magnetic, or CSS-gradient effects using native CSS (`@keyframes`, `transition`, CSS custom properties) + vanilla JS (`IntersectionObserver`, `Element.animate()`, `requestAnimationFrame`, pointer coordinates). Note browser support (e.g., Safari/Chromium/Firefox) and GPU/battery impact.

### 5. Translate to HTML, Jinja2, CSS, Bootstrap 5, and Vanilla JS
Provide a clean, DELVE-ready implementation plan or snippet:
- **Markup:** Semantic HTML/Jinja2 compatible with `base.html` and Bootstrap 5 layout containers; use `data-*` attributes for progressive enhancement hooks.
- **Styling:** Scoped CSS classes (e.g., `dlv-*`) placed in `app/static/css/` without colliding with Bootstrap 5 utility or component classes.
- **Behavior:** Vanilla JS in `app/static/js/` initialized on `DOMContentLoaded`, cleaning up listeners cleanly and gracefully degrading if JS fails or is slow.

### 6. Accessibility, Responsiveness & Contract Safety
Verify every adapted effect meets these checks:
- Wrap non-essential motion in `@media (prefers-reduced-motion: no-preference)` or provide a `@media (prefers-reduced-motion: reduce)` fallback that leaves content immediately visible and usable.
- Preserve keyboard focus rings, tab order, semantic `<button>`/`<a>` elements, `aria-*` attributes, and WCAG contrast over animated backgrounds.
- Test responsive behavior across mobile and desktop Bootstrap breakpoints without horizontal overflow.
- Never alter Flask form `method`/`action`, WTForms field `name`s, CSRF tokens, or Jinja template expressions.
