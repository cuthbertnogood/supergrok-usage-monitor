#!/usr/bin/env python3
"""
SuperGrok weekly usage fetcher.
Reads token from ~/.grok/auth.json and calls the CLI billing endpoint.
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any

import requests

BILLING_URL = "https://cli-chat-proxy.grok.com/v1/billing?format=credits"
HEADERS_BASE = {
    "Accept": "application/json",
    "X-XAI-Token-Auth": "xai-grok-cli",
    "User-Agent": "supergrok-usage-monitor/1.0",
}


def find_auth_file() -> Path:
    home = Path(os.environ.get("GROK_HOME", Path.home() / ".grok"))
    return home / "auth.json"


def load_token(auth_path: Optional[Path] = None) -> str:
    path = auth_path or find_auth_file()
    if not path.exists():
        raise FileNotFoundError(f"Auth file not found: {path}. Run `grok login` first.")

    data = json.loads(path.read_text(encoding="utf-8"))

    # Prefer auth.x.ai entries
    candidates = []
    for key, entry in data.items():
        if not isinstance(entry, dict):
            continue
        token = entry.get("key") or entry.get("access_token") or ""
        if not token or token.startswith(("sk-", "xai-")):
            continue
        expires = entry.get("expires_at") or ""
        candidates.append((expires, token, key))

    if not candidates:
        # Fallback: any entry with a key
        for key, entry in data.items():
            if isinstance(entry, dict) and entry.get("key"):
                candidates.append(("", entry["key"], key))

    if not candidates:
        raise ValueError("No usable token found in auth.json")

    # Prefer longest-lived / latest expiry
    candidates.sort(reverse=True)
    return candidates[0][1]


def get_supergrok_usage(token: Optional[str] = None) -> Dict[str, Any]:
    if token is None:
        token = load_token()

    headers = {**HEADERS_BASE, "Authorization": f"Bearer {token}"}

    resp = requests.get(BILLING_URL, headers=headers, timeout=15)
    resp.raise_for_status()

    payload = resp.json()
    config = payload.get("config") or payload

    percent = config.get("creditUsagePercent")
    period = config.get("currentPeriod") or {}
    period_type = period.get("type", "")
    reset_at = period.get("end")

    products = {}
    for p in config.get("productUsage") or []:
        name = p.get("product", "unknown")
        products[name] = p.get("usagePercent")

    return {
        "percent_used": percent,
        "period_type": period_type,
        "reset_at": reset_at,
        "products": products,
        "prepaid_balance": (config.get("prepaidBalance") or {}).get("val"),
        "on_demand_used": (config.get("onDemandUsed") or {}).get("val"),
        "raw": config,
    }


def format_usage(data: Dict[str, Any]) -> str:
    lines = ["**SuperGrok Weekly Usage**"]

    pct = data.get("percent_used")
    if pct is not None:
        lines.append(f"Used: **{pct:.1f}%**")
    else:
        lines.append("Used: — (not reported)")

    reset = data.get("reset_at")
    if reset:
        try:
            dt = datetime.fromisoformat(reset.replace("Z", "+00:00"))
            lines.append(f"Resets: {dt.strftime('%Y-%m-%d %H:%M %Z')}")
        except Exception:
            lines.append(f"Resets: {reset}")

    products = data.get("products") or {}
    if products:
        lines.append("\nBy product:")
        for name, p in products.items():
            if p is not None:
                lines.append(f"  • {name}: {p:.1f}%")

    prepaid = data.get("prepaid_balance")
    if prepaid:
        lines.append(f"\nPrepaid balance: ${prepaid / 100:.2f}")

    return "\n".join(lines)


if __name__ == "__main__":
    try:
        usage = get_supergrok_usage()
        print(format_usage(usage))
    except Exception as e:
        print(f"Error: {e}")
        raise
