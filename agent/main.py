import time
from datetime import datetime, timezone

from kubernetes import client, config

from checks.pfcp import check_pfcp
from state import IncidentTracker
from correlate import correlate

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


def main():
    load_kube()
    v1 = client.CoreV1Api()
    tracker = IncidentTracker()
    print(f"{stamp()} agent started, checking PFCP every {INTERVAL_SECONDS}s")

    while True:
        result = run_check(v1)
        event = tracker.update(result["status"], time.time())
        print(f"{stamp()} {result['status']:<8} peer={result.get('peer')} state={tracker.state}")
        if event:
            print(f"{stamp()} >>> {event['event'].upper()} {event}")
            if event["event"] == "incident":
                try:
                    evidence = correlate(v1, result)
                except Exception as err:
                    evidence = {"error": str(err)[:100]}
                print(f"{stamp()} >>> EVIDENCE {evidence}")
        time.sleep(INTERVAL_SECONDS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("agent stopped")