"""Offline tests using synthetic accounts, device IDs and responses."""

from copy import deepcopy
import unittest

from custom_components.tapo_d205_cloud.cloud import (
    AuthError,
    CloudClient,
    CloudError,
    SessionExpired,
    supported_devices,
    timestamp_ms,
)
from custom_components.tapo_d205_cloud.const import BASE_URL
from custom_components.tapo_d205_cloud.events import RingBuffer

NOW = 1_798_000_000_000
D205 = {
    "deviceModel": "D205",
    "deviceHwVer": "1.0",
    "deviceId": "fixture-v1",
    "alias": "Entree",
    "fwVer": "1.2.8",
}


def message(kind, event_id, time, device="fixture-v1", **attachment):
    return {
        "msgType": kind, "msgId": event_id, "time": time,
        "attachments": {"deviceId": device, "deviceModel": "D205", "alias": "Entree"} | attachment,
    }


def reply(result=None, code=0):
    return {"error_code": code, "result": result}


class MockResponse:
    def __init__(self, value, status=200):
        self.value = value
        self.status = status

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_info):
        return False

    async def json(self, **kwargs):
        return self.value


class MockSession:
    def __init__(self, *responses):
        self.responses = iter(responses)
        self.calls = []

    def post(self, url, **kwargs):
        self.calls.append((url, deepcopy(kwargs)))
        return next(self.responses)


class TestReader(unittest.IsolatedAsyncioTestCase):
    async def test_complete_read_with_pagination(self):
        session = MockSession(
            MockResponse(reply({"token": "fixture-token"})),
            MockResponse(reply({"deviceList": [D205]})),
            MockResponse(reply({"notifications": [message("ringEvent", "1", NOW)], "hasNextPage": True, "currentIndex": 0})),
            MockResponse(reply({"notifications": [message("missRingEvent", "2", NOW - 10)], "hasNextPage": False})),
        )
        client = CloudClient(session, "example@example.test", "fixture-password", "fixture-terminal")
        await client.login()
        devices = await client.devices()
        rows = await client.notifications(NOW, NOW - 120_000)
        self.assertEqual(len(devices), 1)
        self.assertEqual(len(rows), 2)
        self.assertEqual([call[1]["json"]["method"] for call in session.calls],
                         ["login", "getDeviceList", "getAppNotificationByPage", "getAppNotificationByPage"])
        self.assertTrue(all(call[0] == BASE_URL and call[1]["allow_redirects"] is False for call in session.calls))
        self.assertEqual(session.calls[2][1]["params"], {"token": "fixture-token"})
        first, second = [call[1]["json"]["params"] for call in session.calls[2:]]
        self.assertEqual(first["msgTypes"], ["ringEvent", "missRingEvent"])
        self.assertEqual((first["index"], second["index"]), (0, 1))
        self.assertEqual(first["indexTime"], second["indexTime"])

    async def test_response_schema_checked_and_secrets_not_in_error(self):
        session = MockSession(
            MockResponse(reply({"token": "fixture-token"})),
            MockResponse(reply({"unrelated": "fixture-token"})),
        )
        client = CloudClient(session, "example@example.test", "fixture-password", "terminal")
        await client.login()
        with self.assertRaises(CloudError) as err:
            await client.notifications(NOW, NOW - 120_000)
        self.assertNotIn("fixture-token", str(err.exception))

    async def test_expired_session(self):
        session = MockSession(MockResponse(reply({"token": "fixture-token"})), MockResponse(reply(code=-20651)))
        client = CloudClient(session, "example@example.test", "fixture-password", "terminal")
        await client.login()
        with self.assertRaises(SessionExpired):
            await client.notifications(NOW, NOW)

    async def test_rejected_login(self):
        client = CloudClient(
            MockSession(MockResponse(reply(code=-1501))),
            "example@example.test", "fixture-password", "terminal",
        )
        with self.assertRaises(AuthError):
            await client.login()

    async def test_redirect_is_not_followed(self):
        session = MockSession(MockResponse({}, status=302))
        client = CloudClient(session, "example@example.test", "fixture-password", "terminal")
        with self.assertRaises(CloudError):
            await client.login()
        self.assertFalse(session.calls[0][1]["allow_redirects"])

    async def test_poll_caps_pages(self):
        page = MockResponse(reply({
            "notifications": [message("ringEvent", "1", NOW)], "hasNextPage": True,
        }))
        session = MockSession(MockResponse(reply({"token": "fixture-token"})), page, page, page)
        client = CloudClient(session, "example@example.test", "fixture-password", "terminal")
        await client.login()
        await client.notifications(NOW, NOW)
        self.assertEqual(len(session.calls), 4)


class TestEvents(unittest.TestCase):
    def setUp(self):
        self.devices = supported_devices([D205])
        self.buffer = RingBuffer(self.devices, NOW)

    def test_only_d205_v1(self):
        rows = [
            D205,
            D205 | {"deviceId": "fixture-two", "deviceHwVer": "2.0"},
            D205 | {"deviceId": "fixture-other", "deviceModel": "D235"},
            D205 | {"deviceId": "fixture-unknown", "deviceHwVer": None},
        ]
        self.assertEqual(list(supported_devices(rows)), ["fixture-v1"])

    def test_no_startup_replay_and_no_duplicate(self):
        initial = [message("ringEvent", "initial", NOW)]
        self.assertEqual(self.buffer.ingest(initial, NOW, baseline=True), [])
        new = message("ringEvent", "new", NOW + 1000)
        missed = message("missRingEvent", "missed", NOW + 60_000)
        person = message("PersonDetected", "person", NOW + 1000)
        self.assertEqual([r.message_id for r in self.buffer.ingest(initial + [new, missed, person], NOW)], ["new"])
        self.assertEqual(self.buffer.ingest([new, missed], NOW), [])

    def test_rejects_other_devices_even_with_same_alias(self):
        other = message("ringEvent", "other", NOW, "not-in-inventory")
        self.assertEqual(self.buffer.ingest([other], NOW), [])

    def test_older_unseen_entry_not_replayed(self):
        older = message("ringEvent", "old", NOW - 1)
        stale = message("ringEvent", "stale", NOW + 1)
        self.assertEqual(self.buffer.ingest([older, stale], NOW + 2), [])

    def test_two_close_presses_ordered(self):
        a = message("ringEvent", "a", NOW + 1000)
        b = message("ringEvent", "b", NOW + 1100)
        self.assertEqual([r.message_id for r in self.buffer.ingest([b, a], NOW)], ["a", "b"])

    def test_timestamp_seconds_and_milliseconds(self):
        self.assertEqual(timestamp_ms({"time": NOW // 1000}), NOW)
        self.assertEqual(timestamp_ms({"attachments": {"msgTime": NOW}}), NOW)


if __name__ == "__main__":
    unittest.main()
