# Backends

Each backend's `AGENTS.md` names its client app and wire contract, and holds its exceptions.

## Shared code and packages

- Shared backend code lives in `../BackendUtils`. Put code another Rivia backend could reuse there instead of in one backend.
- Get Vapor, Fluent, SQLKit, NIO, Crypto, JWTKit and the App Store Server Library through `../BackendUtils` products; don't add them to `Package.swift`. If a module you import isn't reachable, add it to a BackendUtils product.
- Use Apple's official App Store Server Library for signed transaction verification rather than implementing certificate and signature verification locally.

## Production safety

- Treat every backend and its apps as production systems, including before final App Store approval. Preserve user data and compatibility when changing APIs or persistence models unless a task explicitly approves a breaking migration.
- Give every new migration an explicit `name` and never change it, because Fluent runs a renamed migration again. Add it to the pinned list in the migration test where the backend has one.
- Follow the constraints in the backend's `docs/deployment.md` when changing replica counts or request admission.
- When you set up a backend, add the Railway notifications described in `../BackendUtils/docs/railway-notifications.md`.

## Configuration

- Keep environment variable setup details in `.env.example`. Other documents point to it instead of repeating variables.
- AppPlatform serves every app. In the backends that serve one app:
  - Keep stable, non-sensitive app metadata in code. Reserve environment variables for secrets and values that vary by deployment.
  - Keep hand-tunable production policy in `AppConfig`, including model selections, pricing, allowances, request and concurrency limits, timeouts, rate limits, retention, polling and retry policy. Keep secrets, fixed app identity, contract and wire-format requirements, privacy invariants, cryptographic sizes and parser constants in their owning types.

## Checks

- The versioned Lefthook checks are the correctness gate for every change.
- `swift test` runs a disposable PostgreSQL container through Docker. Every backend starts it with BackendUtils' `BackendTestSupport`, which keeps its data in memory, never on disk. Requiring Docker and downloading the test image are accepted. Never put this coverage behind an opt-in flag, require an external database URL or skip it silently.
