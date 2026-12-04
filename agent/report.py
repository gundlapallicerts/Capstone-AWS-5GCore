import os
from datetime import datetime, timezone

import boto3

REGION = "us-east-1"
TOPIC_ARN = os.environ.get("ALERT_TOPIC_ARN")
TABLE_NAME = os.environ.get("INCIDENT_TABLE", "Capstone-5gcore-incidents")
METRIC_NAMESPACE = "Capstone5GCore"

_sns = boto3.client("sns", region_name=REGION)
_table = boto3.resource("dynamodb", region_name=REGION).Table(TABLE_NAME)
_cw = boto3.client("cloudwatch", region_name=REGION)


def _iso(ts):
    """Unix time -> '2026-12-04T21:40:02Z'."""
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _email(subject, body):
    """Publish to the alert topic; SNS subjects must be one line, max 100 characters."""
    _sns.publish(TopicArn=TOPIC_ARN, Subject=subject.replace("\n", " ")[:100], Message=body)


def open_incident(first_fail, detected, mttd, result, evidence, rca):
    """Record a new incident and send the alert. Returns the incident id."""
    incident_id = f"pfcp-{_iso(first_fail)}"
    helm = evidence.get("helm_current") or {}

    _table.put_item(Item={
        "incident_id": incident_id,
        "check": "pfcp",
        "status": "OPEN",
        "first_failure": _iso(first_fail),
        "detected_at": _iso(detected),
        "mttd_seconds": int(mttd),
        "peer_ip": str(evidence.get("peer_ip")),
        "peer_service": str(evidence.get("peer_service")),
        "helm_revision": str(helm.get("revision")),
        "rollback_command": str(evidence.get("rollback_command")),
        "rca_summary": str(rca.get("summary")),
        "rca_root_cause": str(rca.get("root_cause")),
        "rca_action": str(rca.get("recommended_action")),
        "rca_confidence": str(rca.get("confidence")),
    })

    body = (
        f"Incident: {incident_id}\n"
        f"First failure: {_iso(first_fail)}   Detected: {_iso(detected)}   MTTD: {int(mttd)} s\n\n"
        f"Root cause ({rca.get('confidence')} confidence):\n{rca.get('root_cause')}\n\n"
        f"Recommended action:\n{rca.get('recommended_action')}\n\n"
        f"Rollback command (computed by the agent):\n{evidence.get('rollback_command')}\n\n"
        f"Evidence:\n"
        f"  PFCP peer: {evidence.get('peer_ip')} ({evidence.get('peer_service')})\n"
        f"  Expected:  {evidence.get('expected_ip')} ({evidence.get('expected_service')})\n"
        f"  Helm revision {helm.get('revision')} deployed at {helm.get('time')}\n"
        f"  Last log line: {result.get('line')}\n"
    )
    _email(f"[INCIDENT] {rca.get('summary', 'PFCP failure')}", body)
    return incident_id


def resolve_incident(incident_id, resolved, mttd, mttr):
    """Close the incident record, send the resolved email, and publish MTTD/MTTR metrics."""
    _table.update_item(
        Key={"incident_id": incident_id},
        UpdateExpression="SET #s = :s, resolved_at = :r, mttr_seconds = :m",
        ExpressionAttributeNames={"#s": "status"},   # 'status' is a DynamoDB reserved word
        ExpressionAttributeValues={":s": "RESOLVED", ":r": _iso(resolved), ":m": int(mttr)},
    )

    _email(f"[RESOLVED] {incident_id}",
           f"PFCP association restored at {_iso(resolved)}.\nMTTD: {int(mttd)} s   MTTR: {int(mttr)} s\n")

    _cw.put_metric_data(Namespace=METRIC_NAMESPACE, MetricData=[
        {"MetricName": "MTTD", "Dimensions": [{"Name": "Check", "Value": "pfcp"}],
         "Value": mttd, "Unit": "Seconds"},
        {"MetricName": "MTTR", "Dimensions": [{"Name": "Check", "Value": "pfcp"}],
         "Value": mttr, "Unit": "Seconds"},
    ])