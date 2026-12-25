# StoreKit testing

Use this for features and APIs that need a subscription.

Use one shared main app scheme for both test modes. Never add a separate StoreKit scheme.

| Test mode | Main scheme's Debug Run action |
| --- | --- |
| Local StoreKit (default) | Enable the StoreKit configuration. Match the app's product IDs, periods, and introductory offers. |
| Sandbox Apple Account | Temporarily set StoreKit Configuration to None in Run options. Restore the configuration afterward. |

## CoreUtils and BackendUtils

- In Debug, load `XCODE_STOREKIT_TESTING_SECRET` from a Git-ignored local build configuration. Use the same value as staging for `.staging(secret:)`.
- Use `.disabled` in Release or when the local secret is absent. Keep the secret out of shared schemes, build logs, Release bundles, and production.
- Explicit Staging or Production overrides and `-appBackendURL` omit the testing secret.

## Verify the flow

1. Set the backend to Automatic. Document and verify the flow with that setting.
2. Buy a subscription locally with Xcode StoreKit. Force Premium unlocks UI but cannot produce the signed transaction required by the backend.
3. Confirm a non-billable authenticated request succeeds on staging.
4. Check that Release omits the secret. Report any step you could not verify.
