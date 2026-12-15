# PR6 compatibility fixes

This change is based on the pinned PR6 staging branch, not on an upstream release.

## Application behavior

- Onboarding checks ERPNext metadata before reading an optional default warehouse field and falls back to an enabled company warehouse.
- Shop-created products and charge items explicitly create enabled ERPNext Items. Newly generated variants inherit the template's disabled state. Existing Items and site-wide defaults are not enabled automatically.
- Demo attribute setup compares values and abbreviations case-insensitively, matching ERPNext validation.
- When upgraded template block IDs conflict with installed components, Shop creates content-versioned components and points only the shipped templates to them. Existing live components and customized pages are retained. Repeating sync does not accumulate copies of the same version.
- Converting a simple Item that already has stock/sales history into a variant is rejected before creating a template or modifying attributes. ERPNext prohibits this operation; create a new product with options instead. The merchant UI explains this limit. No core validation is bypassed.
- Webshop Shopping Cart payment callbacks are delegated to its controller when Webshop is installed; Shop-owned orders retain Shop's behavior. Gateway selection remains ERPNext's module-level implementation; compatibility of live checkout/gateway combinations still requires sandbox acceptance.

## Test isolation

Tests specify payment settings and restore them, create active test Items/bank accounts, provision their tax account, scope demo assertions to demo records, and format dates/currency using the site's conventions. Gateway teardown restores the exact prior child rows. Optional Flow tests skip before importing the unavailable app; readiness without Flow is independently tested. A real gateway remains an explicit integration prerequisite.

Do not run this suite on a business database. Demo setup and individual test classes reset carts and create ledger transactions. Use a private restored clone with outbound email muted and scheduler paused.

## Validation

Detailed final results are recorded in the pull request. Frontend build, lint and integration results must be read separately from real gateway/courier acceptance. No production deployment is included.
