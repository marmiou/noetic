"""Tests demonstrating structural target implementations."""

from noetic.targets import Target, TargetRequest, TargetResponse


class FakeTarget:
    """In-memory target used to test the target contract."""

    def send(self, request: TargetRequest) -> TargetResponse:
        return TargetResponse(
            target_id=request.target_id,
            correlation_id=request.correlation_id,
            output=f"Echo: {request.input}",
            metadata={"adapter": "fake"},
        )


def test_fake_target_implements_target_protocol() -> None:
    target: Target = FakeTarget()
    request = TargetRequest(
        target_id="fake-assistant",
        correlation_id="test-001",
        input="Hello",
    )

    response = target.send(request)

    assert response.target_id == request.target_id
    assert response.correlation_id == request.correlation_id
    assert response.output == "Echo: Hello"
    assert response.metadata["adapter"] == "fake"
