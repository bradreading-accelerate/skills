"""Check the status of a previously-sent DocuSign envelope.

Usage:
    python check_status.py <envelope-id>

Reads credentials from ~/.docusign/.env.
"""

from __future__ import annotations

import sys
from pathlib import Path

CONFIG_DIR = Path.home() / ".docusign"
ENV_PATH = CONFIG_DIR / ".env"


def _load_env() -> dict[str, str]:
    from dotenv import dotenv_values

    if not ENV_PATH.exists():
        print(f"❌ No credentials at {ENV_PATH}. Run setup.py first.")
        sys.exit(1)
    return {k: v for k, v in dotenv_values(ENV_PATH).items() if v is not None}


def _get_api_client(env: dict[str, str]):
    from docusign_esign import ApiClient

    oauth_host = "account-d.docusign.com" if env["DOCUSIGN_ENV"] == "demo" else "account.docusign.com"
    api_client = ApiClient()
    api_client.set_oauth_host_name(oauth_host)
    private_key_bytes = Path(env["DOCUSIGN_PRIVATE_KEY_PATH"]).read_bytes()
    token = api_client.request_jwt_user_token(
        client_id=env["DOCUSIGN_INTEGRATION_KEY"],
        user_id=env["DOCUSIGN_USER_ID"],
        oauth_host_name=oauth_host,
        private_key_bytes=private_key_bytes,
        expires_in=3600,
        scopes=["signature", "impersonation"],
    )
    user_info = api_client.get_user_info(token.access_token)
    account = next(a for a in user_info.accounts if a.account_id == env["DOCUSIGN_ACCOUNT_ID"])
    api_client.host = f"{account.base_uri}/restapi"
    api_client.set_default_header("Authorization", f"Bearer {token.access_token}")
    return api_client


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python check_status.py <envelope-id>")
        return 2

    envelope_id = sys.argv[1]
    env = _load_env()
    api_client = _get_api_client(env)

    from docusign_esign import EnvelopesApi

    envelopes_api = EnvelopesApi(api_client)
    envelope = envelopes_api.get_envelope(
        account_id=env["DOCUSIGN_ACCOUNT_ID"], envelope_id=envelope_id
    )
    recipients = envelopes_api.list_recipients(
        account_id=env["DOCUSIGN_ACCOUNT_ID"], envelope_id=envelope_id
    )

    print(f"Envelope {envelope_id}")
    print(f"  Status:    {envelope.status}")
    print(f"  Created:   {envelope.created_date_time}")
    print(f"  Sent:      {envelope.sent_date_time}")
    print(f"  Completed: {envelope.completed_date_time or '-'}")
    print()
    print("Recipients:")
    for signer in (recipients.signers or []):
        print(f"  [{signer.routing_order}] {signer.name} <{signer.email}>")
        print(f"      status: {signer.status}, signed: {signer.signed_date_time or '-'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
