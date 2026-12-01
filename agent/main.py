from kubernetes import client, config


def load_kube():
    """Use in-cluster credentials when running as a pod, else the local kubeconfig."""
    try:
        config.load_incluster_config()
    except config.ConfigException:
        config.load_kube_config()


if __name__ == "__main__":
    load_kube()
    v1 = client.CoreV1Api()
    for pod in v1.list_namespaced_pod("open5gs").items:
        print(pod.metadata.name, pod.status.phase)
