import sys

from kubernetes import client, config
from kubernetes.client.rest import ApiException

NAMESPACE = "open5gs"
RELEASE = "open5gs"
EXPECTED_SERVICE = "open5gs-upf-pfcp"   # the SMF's PFCP peer should be the UPF


def service_for_ip(v1, ip):
    """Return the name of the Service whose ClusterIP is `ip`, or None."""
    for svc in v1.list_namespaced_service(NAMESPACE).items:
        if svc.spec.cluster_ip == ip:
            return svc.metadata.name
    return None


def service_ip(v1, name):
    """Return the ClusterIP of Service `name`, or None if it doesn't exist."""
    try:
        return v1.read_namespaced_service(name, NAMESPACE).spec.cluster_ip
    except ApiException:
        return None


def helm_revisions(v1):
    """Helm stores each release revision as a labelled Secret; read just the labels."""
    secrets = v1.list_namespaced_secret(
        NAMESPACE, label_selector=f"owner=helm,name={RELEASE}"
    ).items
    revs = [
        {
            "revision": int(s.metadata.labels["version"]),
            "status": s.metadata.labels.get("status"),
            "time": s.metadata.creation_timestamp.strftime("%Y-%m-%d %H:%M:%S UTC"),
        }
        for s in secrets
    ]
    return sorted(revs, key=lambda r: r["revision"], reverse=True)


def correlate(v1, result):
    """Gather the evidence an RCA needs for a PFCP failure."""
    peer = result.get("peer")
    revs = helm_revisions(v1)
    current = next((r for r in revs if r["status"] == "deployed"), None)
    previous = next((r for r in revs if current and r["revision"] < current["revision"]), None)

    expected_ip = service_ip(v1, EXPECTED_SERVICE)
    return {
        "peer_ip": peer,
        "peer_service": service_for_ip(v1, peer) if peer else None,
        "expected_service": EXPECTED_SERVICE,
        "expected_ip": expected_ip,
        "peer_is_expected": peer == expected_ip,
        "helm_current": current,
        "helm_previous": previous,
        "rollback_command": f"helm rollback {RELEASE} {previous['revision']} -n {NAMESPACE}" if previous else None,
    }


if __name__ == "__main__":
    # Manual test: python3 agent/correlate.py <peer-ip>
    config.load_kube_config()
    print(correlate(client.CoreV1Api(), {"peer": sys.argv[1]}))