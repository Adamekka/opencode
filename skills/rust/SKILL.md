---
name: rust
description: When Rust.
---

# Rust preferences

- In binary Rust projects, prefer `pub` over `pub(crate)` when both accomplish the same thing; use `pub(crate)` only when the narrower visibility meaningfully helps.
