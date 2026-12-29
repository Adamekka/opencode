---
name: rivia-paywall
description: Build, debug or review Rivia trial pages and paywalls.
---

# Rivia paywalls

The customer should be able to tell what Premium unlocks, whether they pay now, and exactly how much will be billed and how often. Check the **offer on each card** separately from the **action for the selected plan**.

## Establish the offer

Read the app's approved brief, Premium docs and configured products. Check the CoreUtils revision in `Package.resolved`, including its `docs/onboarding.md`, `docs/subscriptions.md` and actual offer API. Use the resolved checkout or fetch that revision. A sibling checkout may be ahead.

- Standard new Rivia apps offer the same Premium access in one subscription group at the same level. Annual comes first, is preselected and offers the best value. It bills once a year after a three-day free trial for eligible customers. Weekly comes second and has no trial. Check all available storefronts.
- Preserve approved exceptions, including monthly plans on Mac, other defaults, lifetime purchases or consumables. Adapt the checks to the actual offers. Confirm material conflicts before changing the product model. Never infer trial terms from a product ID or copy another app's prices.
- Compare the actual product IDs, order and default across entry points, the scheme's active StoreKit configuration if any, and App Store Connect. For the standard pair use the [catalog check](#check-the-catalog). Treat placeholder IDs and missing products as unresolved.

## Check all four states

For the standard pair, Weekly always shows its full weekly charge. Annual's trial label follows that offer's availability even when Weekly is selected.

| Annual trial available to this account | Selected | Annual card | Purchase area |
| --- | --- | --- | --- |
| Yes | Annual | 3-day free trial, then full annual price and period | Start Free Trial, or Continue with No payment now |
| Yes | Weekly | Same trial and annual terms | Continue at the weekly price |
| No | Annual | Annual price and period | Continue at the annual price |
| No | Weekly | Annual price and period | Continue at the weekly price |

Switch Annual → Weekly → Annual in both eligibility states. Switching cannot grant or consume a trial. Keep all trial promises out of the selected-plan summary, button and accessibility labels when the selected offer has no trial. “No payment now” alone never explains the trial length.

## Build the page

- Use the app's approved artwork, a short headline about a concrete outcome and typically three to five distinct Premium benefits with recognizable icons. Match onboarding's visual language. Only show substantiated user counts. A headline may reflect the entry point, but switching plans buys the same benefits.
- Keep the plans close to the purchase action. Make the whole card tappable and communicate selection visually and to VoiceOver. Make the full localized billed amount the most prominent price. Keep the amount and currency together. Use CoreUtils' computed Best Value, savings and comparison price only when supplied, with comparisons secondary. Never substitute a weekly equivalent for the annual charge.
- For shared `TrialPage`, supply content through `TrialPageConfig`. Keep its adaptive single-screen layout and visible Continue. For app-designed `Paywall`, keep the approved design and use `PaywallContext`. Prefer `offer.title` (includes eligible trial duration) and `offer.billingDescription` (includes the billing terms). A custom title like “Yearly” needs an explicit localized duration from that offer's `.available(period)`. Avoid repeating the billed amount.
- A page keeps its name for good. Raise its revision with every change of its content or plans. Otherwise a test counts two different pages as one.
- Use `context.selectedOfferHasFreeTrial` for purchase messaging. CoreUtils owns loading, selection, purchase, restoration and verification. Render loading, a localized failure with retry, and ready offers. Only allow purchase when ready. Disable selection and purchase while buying. Keep Close usable throughout and Restore visible. Never hide their toolbar. Present full screen on iOS and in a sheet on macOS, respecting the host window's close control.
- Premium users skip the onboarding purchase step and trial toggle. An onboarding animation cannot start a trial or grant Premium. On Close preserve the user's work. After a verified purchase resume the requested action once. Restore reports its own result and leaves the paywall open.

## Check the catalog

Run the [read-only checker](scripts/check_catalog.py) from this skill's directory with Python 3 and an authenticated `asc`. Take the bundle ID from the app target and both product IDs from its production configuration. Use the date being investigated.

```sh
python3 scripts/check_catalog.py --bundle-id "$BUNDLE_ID" --annual "$ANNUAL_ID" --weekly "$WEEKLY_ID" --date YYYY-MM-DD
```

The check compares the standard pair with the current ASC territory list. It reports the offer schedule for the given date and current subscription availability separately. Exit 0 means the inspected configuration matches, 1 means a mismatch, and 2 means incomplete evidence or invalid input. Report any mismatches even if other checks were unavailable. Separately check app distribution, prices, product review states and any approved exceptions. Never change ASC as part of diagnosis.

For a missing trial, identify the build, selected product, storefront and whether it uses Xcode's local catalog or the sandbox/TestFlight catalog. Check the active introductory offer, then that account's StoreKit eligibility for the subscription group, then what the view rendered. CoreUtils can expose both a missing offer and an ineligible account as `.unavailable`. A screenshot, language, reinstall, Force Free or ASC configuration alone cannot distinguish them. If eligibility is unknown, say so and reproduce with a known eligible sandbox account before diagnosing a UI defect.

## Verify the result

- Use explicit debug `.previewPurchases` fixtures on a directly constructed paywall to exercise the matrix, loading and failure. Inspect actual rendered terms, including the unselected card. For custom designs add coverage for the rendered duration so a future title change cannot lose it. Keep fixtures out of production.
- Render the smallest and largest supported iPhone and iPad screens, applicable iPad orientations, the narrowest iPad window, and the minimum and a large Mac window. Add a size on each side of any point where the layout changes. At each size check default content, then the hardest combination: largest supported text, longest translation and the full trial terms.
- Check light/dark appearance and localized prices, including Czech currency spacing and a supported RTL language where applicable. Look for clipped terms, split amounts and obscured controls. List the sizes checked and any skipped in the report.
- Exercise applicable entry points including onboarding, startup, Settings, Premium features and free limits. Check retry, cancellation, pending and failed purchases, verified success, and Restore with and without access. Static previews cannot verify transactions. Use StoreKit testing and verify the actual storefront with sandbox or TestFlight for release.
- In implementation and review reports distinguish observed results, catalog readback, preview coverage and untested behavior. Give the relevant build, environment and evidence. Keep review-only work read-only and within its requested scope.

See Rivia's [product](https://github.com/RiviaCorp/RIVIA_APP_LAB_V2/blob/main/standards/PRODUCT.md), [design](https://github.com/RiviaCorp/RIVIA_APP_LAB_V2/blob/main/standards/DESIGN.md) and [catalog](https://github.com/RiviaCorp/RIVIA_APP_LAB_V2/blob/main/standards/ASC.md) standards, [CoreUtils' example](https://github.com/RiviaCorp/CoreUtils/blob/main/Sources/TrialPage/Examples/PaywallPreviewDesign.swift) and Apple's [subscription guidance](https://developer.apple.com/app-store/subscriptions/) and [introductory offer rules](https://developer.apple.com/help/app-store-connect/manage-subscriptions/set-up-introductory-offers-for-auto-renewable-subscriptions/).
