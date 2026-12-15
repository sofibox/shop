# PR6 staging validation

Source integrated by fast-forward from frappe/shop PR #6 at d7a5eac7fa4a7c58e1d2beaa3efcc5a642f8d498. Dedicated branch: lozira/pr6-staging-20261215. Default develop was not advanced. This does not represent an upstream merge or production approval.

## Deployment

Frontend frozen-lockfile build passed. Exact artifact was migrated first on a private database clone, then installed in staging with a fresh verified database/files/config backup. Existing native inventory and order records were preserved. The primary-contact migration updated an existing Customer. Generated Builder pages changed; custom components and scripts were preserved. Production was not changed.

## Results

- Full app test discovery blocked by optional `flow.tool` import on the installed Framework version.
- Remaining 29 modules executed individually on the staging clone: 14 passed completely, 15 returned failures/errors. Logs reported 354 tests, 13 assertion failures and 63 errors, including fixture/setup problems. These are not a clean pass-rate denominator.
- A separate clean installation hit `Stock Settings.default_warehouse` missing during demo/onboarding setup, blocking all 29 modules before normal execution.
- Passed modules: address_lookup, cart, coupons, customer_access, fulfillment, permissions, personas, reviews, seo, setup_store, shipping, stock_alerts, theme_generators, trade.
- Failing/errored modules: admin, b2b, catalog, checkout, checkout_totals, demo, locations, payments, pricing, returns, routes, shipping_restrictions, shipping_surcharges, themes, variants.
- Storefront Playwright: 5 passed, 1 failed. Original purchase test omitted country and checkout rejected the address. Separate browser retest with a complete address reached COD order confirmation on an isolated clone.
- Actual staging merchant dashboard and guest catalog rendered. Mobile smoke checks at 390x844 found no horizontal overflow or pageerror on catalog, product and checkout pages. Not an exhaustive device test.

## Unresolved issues

1. Clean onboarding assumes a Stock Settings field absent from the installed ERPNext version.
2. Local disabled-by-default Item customization affects new products, charge items and variant test fixtures.
3. Payment fixture fails mandatory gateway validation; live gateway/courier settlement was not tested.
4. Theme-switch tests report component/generated-theme mismatch.
5. Local tax, currency, payment and collection fixtures differ from upstream assumptions. Not every failure has been resolved.
6. Shop and Webshop both override Payment Request; simultaneous active checkout compatibility is unverified.
7. Optional assistant requires compatible Flow integration.

## Maintenance

Keep source pinned. Rehearse future migrations on a clone with outbound email muted, scheduler paused and private networking. Never run the upstream suite directly against business staging/production: it resets demo/cart data. Retain matching database, files, config and image for rollback; image-only rollback is insufficient after schema migration. Revalidate affected workflows and obtain explicit production approval before promotion.
