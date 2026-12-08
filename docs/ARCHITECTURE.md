# Architecture

This repository uses the GitHub-centric architecture described in [ARCHITECTURE-GITHUB.md](ARCHITECTURE-GITHUB.md).

Browser -> GitHub Pages static React dashboard -> published JSON snapshot.

A lightweight LAN agent polls private infrastructure every 60 seconds and submits snapshots through GitHub repository_dispatch. GitHub Actions deploys the new static snapshot. No Docker, application backend, database, or dedicated application server is part of this design.

See [AGENT-SETUP.md](AGENT-SETUP.md) for deployment and security requirements.
