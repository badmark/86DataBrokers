# DataBreachShield

Self-hosted, open-source data broker opt-out manager. Remove your personal
information from hundreds of data broker databases and people-search sites.

## What it does

DataBreachShield lets you:

1. **Create encrypted PII profiles** — store your name, email, addresses,
   phone numbers, and date of birth, encrypted at rest with Fernet/AES.
2. **Browse a catalog of 150+ data brokers** — people-search sites, ad-tech
   companies, credit bureaus, public records aggregators, telecom, retail,
   and more.
3. **Generate removal requests** — the system queues opt-out jobs that are
   executed by a background worker. Adapters either automate the request or
   provide direct links to the broker's opt-out page.
4. **Track job status** — see which removals completed, failed, or need
   manual follow-up.

## Quick start

```bash
# Clone and configure
git clone <repo-url> && cd databreachshield
cp .env.example .env
# Edit .env — set DQB_SECRET_KEY (openssl rand -hex 32)

# Start everything with Docker Compose
docker compose up -d

# Open http://localhost:3000
```

## Architecture

```
┌───────────────┐       ┌───────────────┐       ┌───────────────────┐
│   React UI    │──────▶│  FastAPI API  │──────▶│   SQLite / PG     │
│ (Nginx: 3000) │       │   (: 8000)    │       │   + enc key       │
└───────────────┘       └───────────────┘       └─────────┬─────────┘
                                                          │
                                                  ┌───────▼────────┐
                                                  │  Worker Loop   │
                                                  │  (poll & exec) │
                                                  └───────┬────────┘
                                                          │
                                                  ┌───────▼────────┐
                                                  │  Adapter YAML  │
                                                  │    Catalog     │
                                                  └────────────────┘
```

The API and the Worker are independent processes that both read/write the
same database. The Worker polls for pending removal jobs, loads the
corresponding adapter YAML, and executes the opt-out (or marks it
`needs_manual` with a direct link for the user).

- **Backend**: Python 3.12, FastAPI, SQLAlchemy, Fernet encryption
- **Frontend**: React 18, Vite, served via Nginx
- **Worker**: polls for pending jobs, loads adapter configs, executes removals
- **Database**: SQLite (default), swap to PostgreSQL via `DQB_DATABASE_URL`
- **Storage**: encryption key auto-generated to `data/.enc_key` (mount a volume)

## Adapter system

Each data broker is described by a YAML file in `adapters/`. Adapter types:

| Type | Description |
|------|-------------|
| `manual` | No automation; user visits the opt-out URL |
| `url_form` | Automated POST/GET with mapped PII fields |
| `email` | Sends a removal request email |

To add a new broker, create a YAML file:

```yaml
slug: my-broker
name: My Broker
category: people-search
website: https://example.com
opt_out_url: https://example.com/opt-out
adapter_type: manual
notes: Submit removal request via their website.
```

## Security

- PII is encrypted at rest using Fernet (AES-128-CBC + HMAC-SHA256)
- The encryption key is stored in `data/.enc_key` (0600 permissions)
- JWT-based authentication for the API
- Passwords hashed with Argon2 (fallback: bcrypt)

## Environment variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DQB_SECRET_KEY` | JWT signing key | `change-me-in-production` |
| `DQB_ENCRYPTION_KEY` | Fernet key (blank = auto-generate) | — |
| `DQB_DATABASE_URL` | SQLAlchemy database URL | SQLite |
| `DQB_ADAPTER_CATALOG_DIR` | Path to adapter YAML files | `/adapters` |
| `DQB_ALLOWED_ORIGINS` | CORS origins (comma-separated) | `http://localhost:3000` |

## License

MIT — see [LICENSE](LICENSE).

## Disclaimer

This tool helps you request removal from data brokers. It does not guarantee
removal — many brokers have their own processes, verification requirements,
and processing times. Some removals require manual follow-up. Always verify
that your information has been removed after the process completes.