# PR6 compatibility fixes

This change is based on the pinned PR6 staging branch, not on an upstream release.

## Application behavior

- Onboarding checks ERPNext metadata before reading an optional default warehouse field and falls back to an enabled company warehouse.
- Shop-created products and charge items explicitly create enabled ERPNext Items. Newly generated variants inherit the template's disabled state. Existing Items and site-wide defaults are not enabled automatically.
- Demo attribute setup compares values and abbreviations case-insensitively, matching ERPNext validation.
- When upgraded template block IDs conflict with installed components, Shop creates content-versioned components and points only the shipped templates to them. Existing live components and customized pages are retained. Repeating sync does not accumulate copies of the same version.
- Preserve upstream conversion of an existing stocked Item into a variant when ERPNext supports it. Unsupported ERPNext keeps its validation and the upstream explanatory message. A savepoint rolls back partial templates/attributes when the action fails. The UI permits the upstream action; no permanent history-based disable or core bypass is added. The stocked-item success test remains intact and reports a dependency skip on unsupported ERPNext, after asserting rollback integrity.
- Webshop Shopping Cart payment callbacks are delegated to its controller when Webshop is installed; Shop-owned orders retain Shop's behavior. Gateway selection remains ERPNext's module-level implementation; compatibility of live checkout/gateway combinations still requires sandbox acceptance.

## Test isolation

Tests specify payment settings and restore them, create active test Items/bank accounts, provision their tax account, scope demo assertions to demo records, and format dates/currency using the site's conventions. Gateway teardown restores the exact prior child rows. Optional Flow tests skip before importing the unavailable app; readiness without Flow is independently tested. A real gateway remains an explicit integration prerequisite.

Do not run this suite on a business database. Demo setup and individual test classes reset carts and create ledger transactions. Use a private restored clone with outbound email muted and scheduler paused.

## Validation

Detailed final results are recorded in the pull request. Frontend build, lint and integration results must be read separately from real gateway/courier acceptance. No production deployment is included.
