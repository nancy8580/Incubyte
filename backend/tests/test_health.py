def test_health_endpoint_reports_ok(client) -> None:
    """The application exposes a lightweight process health check."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
