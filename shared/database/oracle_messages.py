from __future__ import annotations

import re

from shared.database.oracle_connection import sanitize_error_message

_ORA_CODE = re.compile(r"ORA-(\d+)")


def friendly_oracle_message(raw_message: str) -> str:
    """Map Oracle error text to operator-friendly messages (no passwords)."""
    message = sanitize_error_message(raw_message)
    code_match = _ORA_CODE.search(message)

    if "ORA-20020" in message or "Duplicate pending" in message:
        return (
            "A pending command of this type already exists for that terminal. "
            "Wait for it to complete before sending another."
        )
    if "ORA-20014" in message:
        return "This command does not belong to the current terminal session."
    if "ORA-20015" in message or "ORA-20018" in message:
        return "This command was already claimed or is no longer pending."
    if "ORA-20016" in message or "ORA-20017" in message:
        return "This command has already been processed and cannot run again."
    if "ORA-20019" in message:
        return "Unable to finalize command state. It may have been processed already."
    if "ORA-01017" in message:
        return "Invalid Oracle username or password."
    if "ORA-12170" in message or "ORA-12541" in message or "ORA-12543" in message:
        return "Cannot reach the Oracle database server. Check network and .env settings."
    if "ORA-03113" in message or "ORA-03114" in message or "ORA-00028" in message:
        return "Oracle connection was lost. Reconnecting…"
    if code_match and code_match.group(1).startswith("200"):
        return message.split("\n")[0][:300]

    first_line = message.split("\n")[0].strip()
    if len(first_line) > 220:
        return first_line[:220] + "…"
    return first_line or "An unexpected database error occurred."
