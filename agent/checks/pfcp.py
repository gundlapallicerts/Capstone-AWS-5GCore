import re

from kubernetes import client

NAMESPACE = "open5gs"
SMF_LABEL = "app.kubernetes.io/name=smf"

OK_PATTERN = "PFCP associated"
FAIL_PATTERNS = ("No Reponse", "Retry association")   # "Reponse" is Open5GS's spelling
PEER_RE = re.compile(r"\[([0-9.]+)\]:8805")
ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")   # terminal colour codes in Open5GS logs


def get_smf_pod(v1):
    """Return the running SMF pod, or None if there isn't one."""
    pods = v1.list_namespaced_pod(NAMESPACE, label_selector=SMF_LABEL).items
    running = [p for p in pods if p.status.phase == "Running"]
    return running[0] if running else None


def read_smf_logs(v1, pod, lines=200):
    """Return the last `lines` lines of the SMF's log as a list of strings."""
    text = v1.read_namespaced_pod_log(
        name=pod.metadata.name, namespace=NAMESPACE, tail_lines=lines
    )
    return [ANSI_RE.sub("", line) for line in text.splitlines()]


def check_pfcp(v1):
    """Decide PFCP health from the SMF's most recent association event."""
    pod = get_smf_pod(v1)
    if pod is None:
        return {"check": "pfcp", "status": "UNKNOWN", "reason": "no running SMF pod"}

    last = None
    for line in read_smf_logs(v1, pod):
        if OK_PATTERN in line:
            last = ("OK", line)
        elif any(p in line for p in FAIL_PATTERNS):
            last = ("FAILING", line)

    if last is None:
        return {"check": "pfcp", "status": "UNKNOWN", "pod": pod.metadata.name,
                "reason": "no PFCP association lines in recent logs"}

    status, line = last
    peer = PEER_RE.search(line)
    return {
        "check": "pfcp",
        "status": status,
        "pod": pod.metadata.name,
        "peer": peer.group(1) if peer else None,
        "time": line[:18],
        "line": line,
    }
