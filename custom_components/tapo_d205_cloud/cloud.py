"""Read-only client for the tested EU Tapo cloud account interface."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any

from aiohttp import ClientError, ClientSession, ClientTimeout

from .const import APP_TYPE, BASE_URL, MAX_PAGES, PAGE_SIZE


class CloudError(Exception):
    """Sanitized failure, without credentials, request URL or response."""

    def __init__(self, step: str, kind: str, status: int | None = None) -> None:
        self.step = step
        self.kind = kind
        self.status = status
        super().__init__(f"{step}: {kind}" + ("" if status is None else f" ({status})"))


class AuthError(CloudError):
    """Authentication was explicitly refused."""


class SessionExpired(AuthError):
    """The service explicitly rejected the current session token."""


@dataclass(frozen=True)
class Doorbell:
    """Inventory entry for an eligible D205 V1."""

    device_id: str
    alias: str
    hw_version: str
    fw_version: str


def supported_devices(rows: list[Any]) -> dict[str, Doorbell]:
    """Only enable devices explicitly reported as D205 hardware V1."""
    result = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        model = str(row.get("deviceModel") or "").strip().upper()
        hw = str(row.get("deviceHwVer") or "").strip()
        device_id = str(row.get("deviceId") or "").strip()
        if model != "D205" or not re.fullmatch(r"[vV]?1(?:\.\d+)*", hw) or not device_id:
            continue
        result[device_id.casefold()] = Doorbell(
            device_id, str(row.get("alias") or "Tapo D205"), hw, str(row.get("fwVer") or "")
        )
    return result


class CloudClient:
    """Reuse an authenticated session for a single Home Assistant entry."""

    def __init__(self, session: ClientSession, email: str, password: str, terminal: str) -> None:
        self._session = session
        self._email = email
        self._password = password
        self._terminal = terminal
        self._token: str | None = None

    async def _request(
        self, method: str, params: dict[str, Any] | None = None, *, authenticated: bool = True
    ) -> dict[str, Any]:
        if authenticated and not self._token:
            raise SessionExpired(method, "no_session")
        body = {"method": method}
        if params is not None:
            body["params"] = params
        try:
            async with self._session.post(
                BASE_URL,
                params={"token": self._token} if authenticated else None,
                json=body,
                allow_redirects=False,
                timeout=ClientTimeout(total=12),
            ) as response:
                if response.status == 401:
                    error_cls = SessionExpired if authenticated else AuthError
                    raise error_cls(method, "http", response.status)
                if response.status == 403 and not authenticated:
                    raise AuthError(method, "http", 403)
                if response.status != 200:
                    raise CloudError(method, "http", response.status)
                data = await response.json(content_type=None)
        except (ClientError, TimeoutError, ValueError, UnicodeError):
            raise CloudError(method, "network_or_invalid_json") from None
        if not isinstance(data, dict):
            raise CloudError(method, "unexpected_response")
        code = data.get("error_code")
        if code not in (0, "0"):
            try:
                code_num = int(code)
            except (TypeError, ValueError):
                code_num = None
            if authenticated and code_num == -20651:
                raise SessionExpired(method, "tapo", code_num)
            if not authenticated and code_num in {-1501, -20677}:
                raise AuthError(method, "tapo", code_num)
            raise CloudError(method, "tapo", code_num)
        result = data.get("result")
        if not isinstance(result, dict):
            raise CloudError(method, "unexpected_result")
        return result

    async def login(self) -> None:
        """Authenticate through the standard tested account login."""
        result = await self._request(
            "login",
            {
                "appType": APP_TYPE,
                "terminalUUID": self._terminal,
                "cloudUserName": self._email,
                "cloudPassword": self._password,
            },
            authenticated=False,
        )
        token = result.get("token")
        if not isinstance(token, str) or not token:
            raise CloudError("login", "missing_session")
        self._token = token

    async def devices(self) -> dict[str, Doorbell]:
        result = await self._request("getDeviceList")
        rows = result.get("deviceList")
        if not isinstance(rows, list):
            raise CloudError("getDeviceList", "missing_device_list")
        return supported_devices(rows)

    async def notifications(self, until_ms: int, since_ms: int) -> list[dict[str, Any]]:
        """Read a bounded number of pages, with one unchanged time cursor."""
        offset = 0
        messages: list[dict[str, Any]] = []
        for _ in range(MAX_PAGES):
            result = await self._request(
                "getAppNotificationByPage",
                {
                    "appType": APP_TYPE,
                    "terminalUUID": self._terminal,
                    "locale": "fr_FR",
                    "direction": "desc",
                    "index": offset,
                    "indexTime": until_ms,
                    "limit": PAGE_SIZE,
                    "contentVersion": 3,
                    "mobileType": "IOS",
                    "deviceToken": "",
                    "msgTypes": ["ringEvent", "missRingEvent"],
                },
            )
            rows = result.get("notifications")
            if not isinstance(rows, list):
                raise CloudError("getAppNotificationByPage", "missing_notifications")
            batch = [row for row in rows if isinstance(row, dict)]
            messages.extend(batch)
            if not result.get("hasNextPage") or not rows:
                break
            if any(0 < timestamp_ms(row) < since_ms for row in batch):
                break
            offset += len(rows)
        return messages


def timestamp_ms(row: dict[str, Any]) -> int:
    """Get the event time, accepting Unix seconds or milliseconds."""
    attachment = row.get("attachments")
    attachment = attachment if isinstance(attachment, dict) else {}
    for candidate in (row.get("time"), attachment.get("msgTime"), attachment.get("time")):
        try:
            value = int(candidate)
        except (TypeError, ValueError, OverflowError):
            continue
        if value > 0:
            return value * 1000 if value < 100_000_000_000 else value
    return 0
