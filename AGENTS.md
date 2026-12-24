# Repository Guidelines

## Project Structure & Module Organization

This is a small Node.js/Express point-of-sale application. `server.js` wires up the app and routes. HTTP handlers live in `routes/`; business logic is in `lib/` (pricing, GST, coupons, inventory, orders, khata, reports, invoices, dates, and JSON storage). The browser interface is under `public/` (`index.html`, `js/`, and `css/`). `config.js` contains shop and business settings, and `data/db.json` is the local application data store. Architecture documentation is in `docs/`. There is currently no test directory.

## Build, Test, and Development Commands

- `npm start` — runs `node server.js` and serves the app on port 3000, or the port specified by `PORT`.
- `npm test` — currently exits with “Error: no test specified”; no test suite is configured.

Dependencies are declared in `package.json`. No build or lint scripts are defined. Do not treat a successful server start as validation of billing or GST behavior.

## Coding Style & Naming Conventions

Match the existing CommonJS JavaScript style: two-space indentation, single-quoted strings, semicolons, and `var` declarations. Use descriptive camelCase names for functions and variables; keep route files named for their resource (for example, `routes/orders.js`). Keep HTTP handling in `routes/` and reusable business rules in `lib/`. Preserve the existing JSON shape when changing persisted records.

## Testing Guidelines

No testing framework, test files, or coverage requirements are present. For changes, add focused tests if introducing a test framework, and cover checkout totals, HSN GST slabs, coupon limits, inventory changes, and khata balance updates. Until then, describe any manual verification clearly; do not claim `npm test` validates behavior.

## Commits and Pull Requests

Git history was unavailable in this checkout, so no repository commit convention could be confirmed. Use a short imperative commit subject, such as `Fix HSN invoice tax calculation`. Pull requests should explain the user-visible change, list verification performed, and include screenshots for browser UI changes. Call out any changes to `data/db.json` or persisted record formats.

## Security & Configuration

Do not add credentials or real customer data to source control. `config.js` currently includes an admin key and shop details; move secrets to environment configuration before deploying beyond a trusted local setup. Treat `data/db.json` as live mutable data and avoid casual edits.
