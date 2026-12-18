# speey-solana-auth-siws

**Sign-In with Solana** backend for **Speey Technology**: verify Phantom / wallet-adapter `signMessage` payloads and issue short-lived session tokens.

Frontend flow: [phantom/sign-in-with-solana](https://github.com/phantom/sign-in-with-solana) → POST signed message to this API.

## Run

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8080
```

Open `http://127.0.0.1:8080/docs` for OpenAPI.

## API

### `POST /v1/auth/verify`

```json
{
  "public_key": "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuoyosia",
  "message": "Sign in to Speey at 2026-01-01T00:00:00Z",
  "signature": "<base58>"
}
```

Response: `session_token`, `expires_at`, `public_key`.

### `GET /v1/auth/me`

Header: `Authorization: Bearer <session_token>`

## Environment

| Variable | Default |
|----------|---------|
| `SESSION_TTL_SEC` | `86400` |

Production: replace in-memory sessions with Redis/DB and rotate secrets.

## License

MIT © Speey Technology