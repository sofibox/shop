# Dependency audit and correction — 15 December 2026

## Installed environment

Read-only inspection: staging and production run Frappe 16.65.0, ERPNext 16.63.0 and Builder 1.40.1. Upstream PR6 says it was tested on v16, without an exact patch number. Matching major versions is not full compatibility certification. No ERPNext upgrade or downgrade is proposed.

Staging Item.variant_of still has set_only_once=1; Item has no validate_variant_of_change method. ERPNext dependency branch `MatthewReed303/erpnext:pr/stocked-item-variants`, inspected at `6d3435881fad35139fb8b8838a83cc3a8fae8603`, changes Item schema and validations. It permits first conversion and adding attributes while preserving restrictions on reparenting, changed values and incompatible stock settings. It is not a Shop setting or an installed dependency here.

The project's no-core-edit policy means this dependency was inspected, not installed or bypassed. Its supported success path remains unverified in this environment.

## Correction to this PR

The previous correction permanently blocked historical Items and replaced the success test with a refusal test. That was a regression relative to upstream's dependency contract.

Restore the upstream conversion path and enabled editor. Add a savepoint around the action, rolling back partial changes on exceptions. Translate both CannotChangeConstantError and StockExistsForTemplate into the upstream missing-support explanation. Never suppress errors or bypass ERPNext validation.

Retain original successful-conversion assertions. Only the known missing-support failure produces a clearly labeled skip after checking Item, stock and template count integrity. Other exceptions still fail. Add an independent rejected-conversion rollback regression test. A skip is not proof of supported conversion.

## Optional dependencies

GitHub API status at audit time:

- frappe/erpnext-shipping#119: closed, not merged; head 6fd94ef842b4cd7eb74fe30caebe617c3ffde52b.
- frappe/erpnext-shipping#120: closed, not merged; head 2e203c10b048d14aa6ffa153855b0f5753fcc9cc.
- frappe/payments#297: open, not merged; head ded7ff97e9133fc27bc16e2822a03f44ac1d128e.

Staging does not install erpnext_shipping; shop_shipping_rate_providers and shop_address_lookup hooks are empty. These optional capabilities are not certified or automatically installed. Payments being installed does not prove that its separate PR is included.

## Review and deployment

Keep this PR Draft until dependency-supported conversion is verified or the restricted acceptance scope is explicitly reviewed. Earlier complete-suite results belong to the previous revision; corrected revision uses targeted regression evidence recorded in the PR. No actual staging or production deployment is included.
