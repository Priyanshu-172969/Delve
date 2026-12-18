# DELVE Design Companion (`delve-design-companion`)

A local, zero-cost Antigravity workspace plugin built for **DELVE** frontend design research and UI/motion adaptation.

## What It Provides

1. **React Bits MCP Server (`rb` / `delve-design-companion_rb` in `mcp_config.json`)**
   - Uses the free, open-source `shadcn` MCP CLI (`npx -y shadcn@latest mcp` with `cwd: "${PLUGIN_ROOT}"`) paired with a minimal `components.json` pointing to the official MIT-licensed React Bits registry (`https://reactbits.dev/r/{name}.json`).
   - Allows searching and inspecting React Bits components (preferring `-JS-CSS` variants) without installing React, Next.js, Vite, or Tailwind into DELVE.

2. **Skill: `motionsites-design-research`**
   - Teaches the agent to use Antigravity's built-in web search and browser inspection tools to research **publicly accessible, free** MotionSites references (`https://motionsites.co/` / `https://motionsites.ai/`), compare candidates, extract layout/motion/typography patterns, and translate them for DELVE.
   - Does **not** configure or require the paid MotionSites MCP endpoint or any paid API key.

3. **Skill: `react-bits-adaptation`**
   - Teaches the agent to search React Bits via the `rb` (`delve-design-companion_rb`) MCP server, inspect `-JS-CSS` implementations, evaluate dependencies and accessibility, and rewrite suitable visual effects into semantic HTML/Jinja2, CSS, Bootstrap 5, and vanilla JavaScript.

4. **Always-On Compatibility Rules (`rules/AGENTS.md`)**
   - Enforces DELVE's Flask + Jinja2 + Bootstrap 5 + Vanilla JS + MySQL/SQLAlchemy architecture and forbids introducing React, JSX/TSX, Tailwind, or frontend build tooling.

## Zero-Cost Guarantee

- **MotionSites**: Public web/browser research only. No paid MCP key, subscription, or paywall bypass.
- **React Bits**: Official public MIT registry via `npx -y shadcn@latest mcp`.
