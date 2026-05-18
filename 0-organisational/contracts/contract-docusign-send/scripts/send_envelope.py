"""Send a contractor agreement PDF to DocuSign for signature.

Usage:
    python send_envelope.py --pdf <path> --contractor-name <name> --contractor-email <email>
    python send_envelope.py --check-anchors <path>   # validate tokens without sending

Reads credentials from ~/.docusign/.env (run setup.py first).
"""

from __future__ import annotations

import argparse
import base64
import os
import re
import sys
from pathlib import Path

# Make emoji-bearing prints work on Windows consoles using cp1252.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:  # noqa: BLE001
            pass

CONFIG_DIR = Path.home() / ".docusign"
ENV_PATH = CONFIG_DIR / ".env"

REQUIRED_ANCHORS = [r"\sd_sig\\", r"\sd_date\\", r"\cv_sig\\", r"\cv_date\\"]
# The anchor strings as DocuSign sees them (no Python escaping):
ANCHORS = {
    "sd_sig": r"\sd_sig\\",
    "sd_date": r"\sd_date\\",
    "cv_sig": r"\cv_sig\\",
    "cv_date": r"\cv_date\\",
}
# What we actually search for in the PDF (raw text):
ANCHOR_LITERALS = {
    "sd_sig": "\\sd_sig\\",
    "sd_date": "\\sd_date\\",
    "cv_sig": "\\cv_sig\\",
    "cv_date": "\\cv_date\\",
}


def _load_env() -> dict[str, str]:
    if not ENV_PATH.exists():
        print(f"❌ No credentials at {ENV_PATH}. Run setup.py first.")
        sys.exit(1)
    from dotenv import dotenv_values

    values = {k: v for k, v in dotenv_values(ENV_PATH).items() if v is not None}
    required = [
        "DOCUSIGN_INTEGRATION_KEY",
        "DOCUSIGN_USER_ID",
        "DOCUSIGN_ACCOUNT_ID",
        "DOCUSIGN_PRIVATE_KEY_PATH",
        "DOCUSIGN_ENV",
        "DOCUSIGN_SENDER_NAME",
        "DOCUSIGN_SENDER_EMAIL",
    ]
    missing = [k for k in required if not values.get(k)]
    if missing:
        print(f"❌ ~/.docusign/.env is missing: {', '.join(missing)}. Re-run setup.py.")
        sys.exit(1)
    return values


def _check_anchors(pdf_path: Path) -> tuple[bool, list[str]]:
    """Returns (all_present, missing_list)."""
    from pypdf import PdfReader

    reader = PdfReader(str(pdf_path))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)

    missing = [name for name, token in ANCHOR_LITERALS.items() if token not in text]
    return (len(missing) == 0, missing)


def _extract_contractor_entity(pdf_path: Path) -> str | None:
    """Best-effort: pulls the Contractor entity name from the parties block.

    Looks for the line after 'Contactor' or 'Contractor' that contains 'Pty Ltd' or 'ABN'.
    Returns None if we can't be confident — caller should fall back to a default.
    """
    from pypdf import PdfReader

    reader = PdfReader(str(pdf_path))
    if not reader.pages:
        return None
    text = reader.pages[1].extract_text() if len(reader.pages) > 1 else reader.pages[0].extract_text()
    if not text:
        return None

    # Find "Contractor" or "Contactor" label; next line typically has "<Name> Pty Ltd ABN ..."
    pattern = re.compile(r"Contac?tor\s*[\r\n]+\s*([A-Z][A-Za-z0-9 &().,\-]+?)\s+ABN", re.MULTILINE)
    m = pattern.search(text)
    if m:
        return m.group(1).strip()
    return None


def _build_envelope(args, env: dict[str, str], pdf_bytes: bytes, contractor_entity: str | None):
    from docusign_esign import (
        Document,
        EnvelopeDefinition,
        Recipients,
        SignHere,
        DateSigned,
        Signer,
        Tabs,
    )

    document = Document(
        document_base64=base64.b64encode(pdf_bytes).decode("ascii"),
        name="Contractor Agreement",
        file_extension="pdf",
        document_id="1",
    )

    sender_routing = str(args.principal_routing)
    contractor_routing = str(args.contractor_routing)

    # Signer 1: James (Sentient Dynamics director).
    james_tabs = Tabs(
        sign_here_tabs=[
            SignHere(
                anchor_string=ANCHOR_LITERALS["sd_sig"],
                anchor_units="pixels",
                anchor_y_offset="-4",
                anchor_x_offset="0",
            )
        ],
        date_signed_tabs=[
            DateSigned(
                anchor_string=ANCHOR_LITERALS["sd_date"],
                anchor_units="pixels",
                anchor_y_offset="-4",
                anchor_x_offset="0",
            )
        ],
    )
    james_signer = Signer(
        email=env["DOCUSIGN_SENDER_EMAIL"],
        name=env["DOCUSIGN_SENDER_NAME"],
        recipient_id="1",
        routing_order=sender_routing,
        tabs=james_tabs,
    )

    # Signer 2: contractor director.
    contractor_tabs = Tabs(
        sign_here_tabs=[
            SignHere(
                anchor_string=ANCHOR_LITERALS["cv_sig"],
                anchor_units="pixels",
                anchor_y_offset="-4",
                anchor_x_offset="0",
            )
        ],
        date_signed_tabs=[
            DateSigned(
                anchor_string=ANCHOR_LITERALS["cv_date"],
                anchor_units="pixels",
                anchor_y_offset="-4",
                anchor_x_offset="0",
            )
        ],
    )
    contractor_signer = Signer(
        email=args.contractor_email,
        name=args.contractor_name,
        recipient_id="2",
        routing_order=contractor_routing,
        tabs=contractor_tabs,
    )

    subject = args.subject
    if not subject:
        suffix = f" — {contractor_entity}" if contractor_entity else ""
        subject = f"Contractor Agreement for signature{suffix}"

    envelope_definition = EnvelopeDefinition(
        email_subject=subject,
        documents=[document],
        recipients=Recipients(signers=[james_signer, contractor_signer]),
        status="sent",
    )
    return envelope_definition


def _get_api_client(env: dict[str, str]):
    from docusign_esign import ApiClient

    oauth_host = "account-d.docusign.com" if env["DOCUSIGN_ENV"] == "demo" else "account.docusign.com"

    api_client = ApiClient()
    api_client.set_oauth_host_name(oauth_host)

    private_key_bytes = Path(env["DOCUSIGN_PRIVATE_KEY_PATH"]).read_bytes()
    token_response = api_client.request_jwt_user_token(
        client_id=env["DOCUSIGN_INTEGRATION_KEY"],
        user_id=env["DOCUSIGN_USER_ID"],
        oauth_host_name=oauth_host,
        private_key_bytes=private_key_bytes,
        expires_in=3600,
        scopes=["signature", "impersonation"],
    )
    access_token = token_response.access_token

    # Resolve base URI for the user/account.
    user_info = api_client.get_user_info(access_token)
    account = next(
        (a for a in user_info.accounts if a.account_id == env["DOCUSIGN_ACCOUNT_ID"]),
        None,
    )
    if account is None:
        raise RuntimeError(
            f"Account {env['DOCUSIGN_ACCOUNT_ID']} not found among user's accounts. "
            f"Available: {[a.account_id for a in user_info.accounts]}"
        )
    api_client.host = f"{account.base_uri}/restapi"
    api_client.set_default_header("Authorization", f"Bearer {access_token}")
    return api_client


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", help="Path to the contract PDF")
    parser.add_argument("--contractor-name", help="Signer 2 full name")
    parser.add_argument("--contractor-email", help="Signer 2 email address")
    parser.add_argument("--subject", default=None, help="Custom email subject")
    parser.add_argument(
        "--principal-routing", type=int, default=1, help="Routing order for James (default 1)"
    )
    parser.add_argument(
        "--contractor-routing", type=int, default=2, help="Routing order for contractor (default 2)"
    )
    parser.add_argument(
        "--check-anchors", help="Just verify anchor tokens in this PDF and exit"
    )
    args = parser.parse_args()

    # Anchor-check-only mode.
    if args.check_anchors:
        ok, missing = _check_anchors(Path(args.check_anchors))
        if ok:
            print("✓ All four anchor tokens present.")
            return 0
        print(f"❌ Missing anchor tokens: {', '.join(missing)}")
        print("Add 1pt white-text tokens for each missing item in the template, regenerate, and retry.")
        return 1

    # Send mode — require pdf + signer.
    for required, label in [
        (args.pdf, "--pdf"),
        (args.contractor_name, "--contractor-name"),
        (args.contractor_email, "--contractor-email"),
    ]:
        if not required:
            print(f"❌ {label} is required when sending.")
            return 2

    pdf_path = Path(args.pdf)
    if not pdf_path.exists():
        print(f"❌ PDF not found: {pdf_path}")
        return 2

    # Anchor check before any API call.
    ok, missing = _check_anchors(pdf_path)
    if not ok:
        print(f"❌ Missing anchor tokens in PDF: {', '.join(missing)}")
        print("Add the missing tokens to the template, regenerate the PDF, and retry.")
        return 3

    env = _load_env()
    contractor_entity = _extract_contractor_entity(pdf_path)
    pdf_bytes = pdf_path.read_bytes()

    envelope_definition = _build_envelope(args, env, pdf_bytes, contractor_entity)
    api_client = _get_api_client(env)

    from docusign_esign import EnvelopesApi

    envelopes_api = EnvelopesApi(api_client)
    result = envelopes_api.create_envelope(
        account_id=env["DOCUSIGN_ACCOUNT_ID"],
        envelope_definition=envelope_definition,
    )

    env_id = result.envelope_id
    status = result.status

    ui_base = (
        "https://demo.docusign.net" if env["DOCUSIGN_ENV"] == "demo" else "https://app.docusign.com"
    )
    ui_link = f"{ui_base}/documents/details/{env_id}"

    print("✅ Envelope sent")
    print(f"   ID:        {env_id}")
    print(f"   Status:    {status}")
    print(f"   Principal: {env['DOCUSIGN_SENDER_NAME']} <{env['DOCUSIGN_SENDER_EMAIL']}>")
    print(f"   Contractor: {args.contractor_name} <{args.contractor_email}>")
    print(f"   View:      {ui_link}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
