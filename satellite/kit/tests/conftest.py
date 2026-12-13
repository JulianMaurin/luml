from collections.abc import Iterator

import pytest
from httpx2_respx import MockResponse, MockRouter

from luml_satellite.monitoring.ingest.testing import FakeTelemetry


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Give every test without a respx marker a router that fails on a route it never calls.

    The respx_mock fixture builds a fresh router, with assert_all_called=True, only for a
    test that carries the marker. Any other test gets the global router, which skips that
    check, so a test could pass with a route it never calls. A test that sets the marker
    itself keeps its own settings.
    """
    for item in items:
        if item.get_closest_marker("respx") is None:
            item.add_marker(pytest.mark.respx(assert_all_called=True))


@pytest.fixture()
def fake_telemetry() -> Iterator[FakeTelemetry]:
    telemetry = FakeTelemetry()
    yield telemetry
    telemetry.shutdown()


@pytest.fixture()
def mock_model_server(respx_mock: MockRouter) -> Iterator[MockRouter]:
    respx_mock.get(url__regex=r"http://sat-[^/]+:\d+/healthz").mock(
        return_value=MockResponse(200, json={"status": "healthy"})
    )
    respx_mock.get(url__regex=r"http://sat-[^/]+:\d+/manifest").mock(
        return_value=MockResponse(200, json={"name": "test-model", "version": "1.0"})
    )
    respx_mock.get(url__regex=r"http://sat-[^/]+:\d+/openapi\.json").mock(
        return_value=MockResponse(200, json={"openapi": "3.0.0", "paths": {}})
    )
    respx_mock.post(url__regex=r"http://sat-[^/]+:\d+/compute").mock(
        return_value=MockResponse(200, json={"prediction": 42})
    )
    yield respx_mock
