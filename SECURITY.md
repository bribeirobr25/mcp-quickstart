# Security and privacy

This repository contains an educational local-only example. It is not a hardened deployment. The server accepts no user arguments and returns synthetic data; it listens on loopback without authentication. Do not expose it directly to the internet.

Before publishing, scan all candidate files, filenames, staged changes, generated artifacts and commit metadata. Keep secrets outside Git. Use a GitHub privacy-preserving noreply identity and a public-safe author name. Review existing repository history separately. Never publish raw terminal logs or screenshots containing personal details.

The provided scanner detects selected common patterns and refuses binary/unreadable staged files. It cannot identify arbitrary personal names or private project names, and passing is not a guarantee of safety. Manual review remains mandatory. Use GitHub private vulnerability reporting if enabled; otherwise arrange a private reporting channel before sharing exploit details. Do not post secrets in public issues.
