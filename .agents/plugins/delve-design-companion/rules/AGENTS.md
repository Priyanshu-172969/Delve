# DELVE Design Companion Rules

These rules are active whenever the `delve-design-companion` plugin is enabled.

## DELVE Technology Stack (Non-Negotiable)

- **Backend:** Python Flask, Flask-Login, Flask-WTF / WTForms, Flask-SQLAlchemy, Flask-Migrate, MySQL (`PyMySQL`).
- **Frontend:** Server-rendered HTML via Jinja2 templates (`app/templates/`), Bootstrap 5, custom CSS (`app/static/css/`), and vanilla JavaScript (`app/static/js/`).

## Strict Compatibility Constraints

1. **No Framework Migration:** Never introduce React, Next.js, Vite, Tailwind CSS, TypeScript, JSX, TSX, React hooks (`useState`, `useEffect`, `useRef`), or a Node-based frontend bundler into DELVE.
2. **Reference-Only Usage:** Treat MotionSites and React Bits strictly as visual, structural, and motion references. Never run `npx shadcn add` to write React/Tailwind files into DELVE's `app/` directory.
3. **Prefer `-JS-CSS` Variants:** When inspecting React Bits components, inspect `-JS-CSS` registry items first and translate effects into semantic HTML/Jinja2, scoped custom CSS (`dlv-*` or page-scoped selectors), Bootstrap 5 utilities, and vanilla JavaScript.
4. **Preserve Backend Contracts:** Never break or alter Flask endpoint names (`url_for(...)`), form `action`/`method` attributes, WTForms/input `name` attributes, CSRF handling, flashed message blocks, or Jinja2 template data contracts.
5. **Accessibility & Performance:** Every adapted animation or background must respect `@media (prefers-reduced-motion: reduce)`, preserve keyboard navigation and contrast, and avoid blocking quiz/study interactions.
6. **Zero-Cost Public Research Only:** For MotionSites, rely solely on publicly accessible showcases, previews, and free documentation. Never request paid MotionSites API keys, purchase subscriptions, or attempt to bypass paywalls.
