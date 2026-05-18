"""One-time setup for the DocuSign contract-send skill.

Walks the user through creating a DocuSign developer integration, generating an
RSA keypair, granting consent for JWT auth, and storing credentials.

Run once per machine:
    python setup.py

Re-run if credentials change.
"""

from __future__ import annotations

import os
import sys
import textwrap
import urllib.parse
import webbrowser
from pathlib import Path

# Make emoji-bearing prints work on Windows consoles using cp1252.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:  # noqa: BLE001
            pass

# We import lazily-required libs inside main to surface a clean message if missing.


CONFIG_DIR = Path.home() / ".docusign"
ENV_PATH = CONFIG_DIR / ".env"
KEY_PATH = CONFIG_DIR / "private.key"

DEMO_AUTH_BASE = "https://account-d.docusign.com"
PROD_AUTH_BASE = "https://account.docusign.com"
SCOPES = "signature impersonation"


def _ensure_libs() -> None:
    missing: list[str] = []
    try:
        import docusign_esign  # noqa: F401
    except ImportError:
        missing.append("docusign-esign")
    try:
        import dotenv  # noqa: F401
    except ImportError:
        missing.append("python-dotenv")
    try:
        from cryptography.hazmat.primitives.asymmetric import rsa  # noqa: F401
    except ImportError:
        missing.append("cryptography")
    if missing:
        print("Missing required Python packages. Run:")
        print(f"  python -m pip install {' '.join(missing)}")
        sys.exit(1)


def _prompt(label: str, *, default: str | None = None, secret: bool = False) -> str:
    suffix = f" [{default}]" if default else ""
    while True:
        if secret:
            import getpass
            value = getpass.getpass(f"{label}{suffix}: ").strip()
        else:
            value = input(f"{label}{suffix}: ").strip()
        if not value and default is not None:
            return default
        if value:
            return value
        print("  Required.")


def _confirm(label: str, *, default: bool = True) -> bool:
    suffix = "[Y/n]" if default else "[y/N]"
    while True:
        value = input(f"{label} {suffix}: ").strip().lower()
        if not value:
            return default
        if value in ("y", "yes"):
            return True
        if value in ("n", "no"):
            return False


def _generate_keypair() -> tuple[str, str]:
    """Returns (private_pem, public_pem) as strings."""
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private_pem = key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode("utf-8")
    public_pem = key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8")
    return private_pem, public_pem


def _write_env(values: dict[str, str]) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    lines = [f"{k}={v}" for k, v in values.items()]
    ENV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        os.chmod(ENV_PATH, 0o600)
    except OSError:
        pass  # Windows — best effort.


def _consent_url(integration_key: str, env: str) -> str:
    base = DEMO_AUTH_BASE if env == "demo" else PROD_AUTH_BASE
    redirect = "https://www.docusign.com"
    params = {
        "response_type": "code",
        "scope": SCOPES,
        "client_id": integration_key,
        "redirect_uri": redirect,
    }
    return f"{base}/oauth/auth?{urllib.parse.urlencode(params)}"


def _test_connection(env_values: dict[str, str]) -> bool:
    from docusign_esign import ApiClient

    api_client = ApiClient()
    base = DEMO_AUTH_BASE if env_values["DOCUSIGN_ENV"] == "demo" else PROD_AUTH_BASE
    api_client.set_oauth_host_name(base.replace("https://", ""))

    private_key_bytes = Path(env_values["DOCUSIGN_PRIVATE_KEY_PATH"]).read_bytes()
    try:
        token_response = api_client.request_jwt_user_token(
            client_id=env_values["DOCUSIGN_INTEGRATION_KEY"],
            user_id=env_values["DOCUSIGN_USER_ID"],
            oauth_host_name=base.replace("https://", ""),
            private_key_bytes=private_key_bytes,
            expires_in=3600,
            scopes=SCOPES.split(),
        )
    except Exception as e:  # noqa: BLE001
        print(f"\n❌ JWT auth failed: {e}")
        msg = str(e).lower()
        if "consent_required" in msg or "consent" in msg:
            print("→ Consent has not been granted yet. Open the consent URL printed above and approve, then re-run setup.")
        return False

    access_token = token_response.access_token
    print(f"✓ Got access token (expires in {token_response.expires_in}s)")

    # Query user info to validate account.
    api_client.host = (
        "https://demo.docusign.net/restapi"
        if env_values["DOCUSIGN_ENV"] == "demo"
        else "https://www.docusign.net/restapi"
    )
    api_client.set_default_header("Authorization", f"Bearer {access_token}")

    from docusign_esign import UsersApi
    users_api = UsersApi(api_client)
    user_info = users_api.get_information(
        account_id=env_values["DOCUSIGN_ACCOUNT_ID"],
        user_id=env_values["DOCUSIGN_USER_ID"],
    )
    print(f"✓ Connected as {user_info.user_name} <{user_info.email}>")
    return True


def main() -> int:
    _ensure_libs()

    print(textwrap.dedent("""
        DocuSign Setup — contract-docusign-send skill
        =============================================

        This walks you through:
          1. Creating a DocuSign developer (demo) integration.
          2. Generating an RSA keypair for JWT auth.
          3. Granting one-time consent for your app to impersonate you.
          4. Storing credentials at ~/.docusign/.env and ~/.docusign/private.key

        If you've already done this and just want to update one value,
        edit ~/.docusign/.env directly instead.
        """).strip())
    print()

    if ENV_PATH.exists():
        if not _confirm(f"\n⚠  {ENV_PATH} already exists. Overwrite?", default=False):
            print("Aborted.")
            return 0

    env_choice = _prompt("Environment (demo/production)", default="demo").lower()
    if env_choice not in ("demo", "production"):
        print(f"Invalid environment: {env_choice}")
        return 1

    print(textwrap.dedent(f"""
        Step 1 — Create the Integration Key
        -----------------------------------
        1. Sign in at https://{'developers.docusign.com' if env_choice == 'demo' else 'admin.docusign.com'}
        2. Go to Admin → Integrations → Apps and Keys.
        3. Click "Add App and Integration Key".
        4. Name it something like "Accelerate Contract Sender".
        5. Copy the Integration Key (GUID) — you'll paste it next.
        """).strip())

    integration_key = _prompt("\nIntegration Key (GUID)")

    print(textwrap.dedent("""

        Step 2 — Find your User ID and Account ID
        -----------------------------------------
        Still in Apps and Keys, on the same screen:
          • User ID = the GUID under "API Username" for your user (top of page).
          • Account ID = the GUID shown under your account name (top right) or in
            Admin → Account → Account Profile.
        """).strip())

    user_id = _prompt("User ID (API Username GUID)")
    account_id = _prompt("Account ID (GUID)")

    sender_name = _prompt("Your name (appears as envelope sender)", default="James Diekman")
    sender_email = _prompt("Your email (the user this integration impersonates)")

    # Keypair.
    if KEY_PATH.exists() and _confirm(f"\nReuse existing private key at {KEY_PATH}?", default=True):
        print(f"✓ Using existing key at {KEY_PATH}")
        # Need to derive the public key for the user to upload — read & regenerate public.
        try:
            from cryptography.hazmat.primitives import serialization
            private_pem = KEY_PATH.read_bytes()
            key = serialization.load_pem_private_key(private_pem, password=None)
            public_pem = key.public_key().public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo,
            ).decode("utf-8")
        except Exception as e:  # noqa: BLE001
            print(f"❌ Couldn't read existing key: {e}")
            return 1
    else:
        print("\nGenerating new 2048-bit RSA keypair...")
        private_pem, public_pem = _generate_keypair()
        KEY_PATH.parent.mkdir(parents=True, exist_ok=True)
        KEY_PATH.write_text(private_pem, encoding="utf-8")
        try:
            os.chmod(KEY_PATH, 0o600)
        except OSError:
            pass
        print(f"✓ Private key written to {KEY_PATH}")

    print(textwrap.dedent(f"""

        Step 3 — Upload the public key
        ------------------------------
        Back in DocuSign Apps and Keys, open your Integration Key.
        Under "Service Integration", click "Add RSA Keypair" → paste the public
        key below, then save.

        --- BEGIN PUBLIC KEY — paste this into DocuSign ---
        {public_pem.strip()}
        --- END PUBLIC KEY ---
        """).strip())

    input("\nPress Enter once you've saved the public key in DocuSign...")

    # Consent.
    url = _consent_url(integration_key, env_choice)
    print(textwrap.dedent(f"""

        Step 4 — Grant consent (one-time)
        ---------------------------------
        Open this URL in your browser and click "Accept":

            {url}

        If you see "Consent successful" or get redirected to docusign.com, you're done.
        """).strip())

    if _confirm("Open consent URL in your default browser now?", default=True):
        webbrowser.open(url)

    input("\nPress Enter once you've granted consent...")

    # Write env file.
    env_values = {
        "DOCUSIGN_INTEGRATION_KEY": integration_key,
        "DOCUSIGN_USER_ID": user_id,
        "DOCUSIGN_ACCOUNT_ID": account_id,
        "DOCUSIGN_PRIVATE_KEY_PATH": str(KEY_PATH),
        "DOCUSIGN_ENV": env_choice,
        "DOCUSIGN_SENDER_NAME": sender_name,
        "DOCUSIGN_SENDER_EMAIL": sender_email,
    }
    _write_env(env_values)
    print(f"\n✓ Wrote credentials to {ENV_PATH}")

    # Test.
    print("\nStep 5 — Testing connection...")
    if _test_connection(env_values):
        print("\n✅ Setup complete. You can now send contracts with send_envelope.py.")
        return 0
    print("\n❌ Setup wrote credentials but the connection test failed. Fix the issue above and re-run setup, or edit ~/.docusign/.env directly.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
