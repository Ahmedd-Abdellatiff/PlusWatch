from types import SimpleNamespace

import app.monitor as monitor


class FakeQuery:
    def __init__(self, websites):
        self.websites = websites

    def filter(self, condition):
        return self

    def all(self):
        return self.websites


class FakeDB:
    def __init__(self, websites):
        self.websites = websites
        self.added_checks = []
        self.committed = False
        self.rolled_back = False
        self.closed = False

    def query(self, model):
        return FakeQuery(self.websites)

    def add(self, check):
        self.added_checks.append(check)

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True

    def close(self):
        self.closed = True


class FakeWebsiteCheck:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)


def test_monitor_websites_saves_successful_check(monkeypatch):
    website = SimpleNamespace(
        id=1,
        url="https://example.com",
        is_active=True,
    )

    db = FakeDB([website])

    monkeypatch.setattr(monitor, "SessionLocal", lambda: db)
    monkeypatch.setattr(
        monitor,
        "check_website",
        lambda url: {
            "status": "up",
            "status_code": 200,
            "response_time": 0.25,
        },
    )
    monkeypatch.setattr(
        monitor.models,
        "WebsiteCheck",
        FakeWebsiteCheck,
    )

    monitor.monitor_websites()

    assert len(db.added_checks) == 1

    check = db.added_checks[0]

    assert check.website_id == 1
    assert check.status_code == 200
    assert check.response_time == 250
    assert check.is_up is True

    assert db.committed is True
    assert db.closed is True


def test_monitor_websites_saves_down_status(monkeypatch):
    website = SimpleNamespace(
        id=2,
        url="https://unavailable.example",
        is_active=True,
    )

    db = FakeDB([website])

    monkeypatch.setattr(monitor, "SessionLocal", lambda: db)
    monkeypatch.setattr(
        monitor,
        "check_website",
        lambda url: {
            "status": "down",
            "status_code": None,
            "response_time": None,
        },
    )
    monkeypatch.setattr(
        monitor.models,
        "WebsiteCheck",
        FakeWebsiteCheck,
    )

    monitor.monitor_websites()

    check = db.added_checks[0]

    assert check.website_id == 2
    assert check.status_code is None
    assert check.response_time is None
    assert check.is_up is False

    assert db.committed is True
    assert db.closed is True


def test_monitor_websites_rolls_back_on_error(monkeypatch):
    website = SimpleNamespace(
        id=3,
        url="https://example.com",
        is_active=True,
    )

    db = FakeDB([website])

    monkeypatch.setattr(monitor, "SessionLocal", lambda: db)

    def raise_error(url):
        raise RuntimeError("Website check failed")

    monkeypatch.setattr(monitor, "check_website", raise_error)

    try:
        monitor.monitor_websites()
    except RuntimeError:
        pass
    else:
        raise AssertionError("Expected RuntimeError")

    assert db.rolled_back is True
    assert db.committed is False
    assert db.closed is True