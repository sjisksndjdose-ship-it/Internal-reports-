import asyncio
import os
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError
from telethon.tl.functions.account import ReportPeerRequest
from telethon.tl.types import (
    InputReportReasonSpam,
    InputReportReasonViolence,
    InputReportReasonPornography,
    InputReportReasonChildAbuse,
    InputReportReasonOther,
    InputReportReasonIllegalDrugs,
    InputReportReasonPersonalDetails,
    InputReportReasonCopyright,
    InputReportReasonFake,
)

REASON_MAP = {
    "spam": InputReportReasonSpam,
    "violence": InputReportReasonViolence,
    "pornography": InputReportReasonPornography,
    "childabuse": InputReportReasonChildAbuse,
    "other": InputReportReasonOther,
    "illegaldrugs": InputReportReasonIllegalDrugs,
    "personaldetails": InputReportReasonPersonalDetails,
    "copyright": InputReportReasonCopyright,
    "fake": InputReportReasonFake,
}


def _ensure_parent(path):
    parent = os.path.dirname(path)
    if parent and not os.path.exists(parent):
        os.makedirs(parent, exist_ok=True)


async def _send_code(phone, session_path, api_id, api_hash):
    _ensure_parent(session_path)
    client = TelegramClient(session_path, api_id, api_hash)
    await client.connect()
    try:
        sent = await client.send_code_request(phone)
        return {"status": "ok", "phone_code_hash": sent.phone_code_hash}
    except Exception as e:
        return {"status": "error", "error": str(e)}
    finally:
        try:
            await client.disconnect()
        except Exception:
            pass


async def _verify_code(phone, code, phone_code_hash, session_path, api_id, api_hash):
    _ensure_parent(session_path)
    client = TelegramClient(session_path, api_id, api_hash)
    await client.connect()
    try:
        await client.sign_in(phone, code, phone_code_hash=phone_code_hash)
        return {"status": "ok"}
    except SessionPasswordNeededError:
        return {"status": "need_2fa"}
    except Exception as e:
        return {"status": "error", "error": str(e)}
    finally:
        try:
            await client.disconnect()
        except Exception:
            pass


async def _verify_2fa(password, session_path, api_id, api_hash):
    _ensure_parent(session_path)
    client = TelegramClient(session_path, api_id, api_hash)
    await client.connect()
    try:
        await client.sign_in(password=password)
        return {"status": "ok"}
    except Exception as e:
        return {"status": "error", "error": str(e)}
    finally:
        try:
            await client.disconnect()
        except Exception:
            pass


async def _report(link, reason, message, session_path, api_id, api_hash):
    _ensure_parent(session_path)
    client = TelegramClient(session_path, api_id, api_hash)
    await client.connect()
    try:
        if not await client.is_user_authorized():
            return {"status": "error", "error": "not authorized"}
        reason_cls = REASON_MAP.get(reason, InputReportReasonOther)
        peer = await client.get_input_entity(link)
        await client(ReportPeerRequest(
            peer=peer,
            reason=reason_cls(),
            message=message or "",
        ))
        return {"status": "ok"}
    except Exception as e:
        return {"status": "error", "error": str(e)}
    finally:
        try:
            await client.disconnect()
        except Exception:
            pass


def send_code(phone, session_path, api_id, api_hash):
    return asyncio.run(_send_code(phone, session_path, api_id, api_hash))


def verify_code(phone, code, phone_code_hash, session_path, api_id, api_hash):
    return asyncio.run(_verify_code(phone, code, phone_code_hash, session_path, api_id, api_hash))


def verify_2fa(password, session_path, api_id, api_hash):
    return asyncio.run(_verify_2fa(password, session_path, api_id, api_hash))


def report(link, reason, message, session_path, api_id, api_hash):
    return asyncio.run(_report(link, reason, message, session_path, api_id, api_hash))
