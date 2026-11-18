from datetime import date, datetime, timezone

from app.database import Repository
from app.models import CostRecord, Finding, ResourceRecord


def resource(resource_id: str) -> ResourceRecord:
    return ResourceRecord(
        resource_id=resource_id,
        name=resource_id,
        resource_type="EC2 instance",
        service="Amazon EC2",
        region="ca-central-1",
        state="running",
        monthly_cost=50,
        collected_at=datetime.now(timezone.utc),
    )


def finding(finding_id: str, resource_id: str) -> Finding:
    return Finding(
        id=finding_id,
        severity="high",
        finding_type="idle_compute",
        title=f"Idle compute instance: {resource_id}",
        resource_id=resource_id,
        service="Amazon EC2",
        region="ca-central-1",
        detected_at=datetime.now(timezone.utc),
        monthly_impact=50,
        evidence="Average CPU remained below the threshold.",
        recommendation="Confirm ownership before stopping the instance.",
    )


def test_replace_snapshot_removes_stale_rows(tmp_path):
    repository = Repository(str(tmp_path / "snapshot.db"))
    stale_cost = CostRecord(date=date(2026, 8, 1), service="Amazon S3", amount=5)
    current_cost = CostRecord(date=date(2026, 11, 17), service="Amazon EC2", amount=10)

    repository.replace_snapshot(
        [stale_cost, current_cost],
        [resource("i-stale"), resource("i-current")],
        [finding("fin-stale", "i-stale"), finding("fin-current", "i-current")],
    )
    repository.replace_snapshot(
        [current_cost.model_copy(update={"amount": 12})],
        [resource("i-current")],
        [finding("fin-current", "i-current")],
    )

    assert [(cost.service, cost.amount) for cost in repository.list_costs()] == [("Amazon EC2", 12)]
    assert [item.resource_id for item in repository.list_resources()] == ["i-current"]
    assert [item.id for item in repository.list_findings()] == ["fin-current"]
