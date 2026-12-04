import time
from datetime import datetime, timezone

from kubernetes import client, config

from checks.pfcp import check_pfcp
from correlate import correlate
from rca import explain
from report import open_incident, resolve_incident
from state import IncidentTracker

INTERVAL_SECONDS = 10


def load_kube():
    """Use in-cluster credentials when running as a pod, else the local kubeconfig."""
    try:
        config.load_incluster_config()
    except config.ConfigException:
        config.load_kube_config()


def stamp():
    """Current UTC time, for log lines."""
    return datetime.now(timezone.utc).strftime("%H:%M:%S")


def run_check(v1):
    """Run the PFCP check; treat API errors (e.g. SMF pod restarting) as UNKNOWN."""
    try:
        return check_pfcp(v1)
    except Exception as err:
        return {"check": "pfcp", "status": "UNKNOWN", "reason": str(err)[:100]}


def handle_incident(v1, tracker, event, result):
    """Gather evidence, ask Bedrock for the RCA, then alert and record. Returns the incident id."""
    try:
        evidence = correlate(v1, result)
    except Exception as err:
        evidence = {"error": str(err)[:100]}
    print(f"{stamp()} >>> EVIDENCE {evidence}")

    rca = explain(result, evidence)
    print(f"{stamp()} >>> RCA {rca}")

    try:
        incident_id = open_incident(tracker.first_fail, tracker.detected, event["mttd"],
                                    result, evidence, rca)
        print(f"{stamp()} >>> REPORTED {incident_id} (email sent, record written)")
        return incident_id
    except Exception as err:
        print(f"{stamp()} >>> REPORT FAILED {str(err)[:150]}")
        return None


def handle_resolved(incident_id, mttd, event):
    """Close the incident record, send the resolved email and publish metrics."""
    try:
        resolve_incident(incident_id, time.time(), mttd, event["mttr"])
        print(f"{stamp()} >>> CLOSED {incident_id} (email sent, metrics published)")
    except Exception as err:
        print(f"{stamp()} >>> CLOSE FAILED {str(err)[:150]}")


def main():
    load_kube()
    v1 = client.CoreV1Api()
    tracker = IncidentTracker()
    incident_id, mttd = None, None
    print(f"{stamp()} agent started, checking PFCP every {INTERVAL_SECONDS}s")

    while True:
        result = run_check(v1)
        event = tracker.update(result["status"], time.time())
        print(f"{stamp()} {result['status']:<8} peer={result.get('peer')} state={tracker.state}")

        if event:
            print(f"{stamp()} >>> {event['event'].upper()} {event}")
            if event["event"] == "incident":
                mttd = event["mttd"]
                incident_id = handle_incident(v1, tracker, event, result)
            elif event["event"] == "resolved" and incident_id:
                handle_resolved(incident_id, mttd, event)
                incident_id, mttd = None, None

        time.sleep(INTERVAL_SECONDS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("agent stopped")