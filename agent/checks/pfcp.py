from kubernetes import client

NAMESPACE = "open5gs"
SMF_LABEL = "app.kubernetes.io/name=smf"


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
    return text.splitlines()
