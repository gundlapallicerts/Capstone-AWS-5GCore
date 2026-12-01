from kubernetes import client, config

from checks.pfcp import check_pfcp


def load_kube():
    """Use in-cluster credentials when running as a pod, else the local kubeconfig."""
    try:
        config.load_incluster_config()
    except config.ConfigException:
        config.load_kube_config()


if __name__ == "__main__":
    load_kube()
    v1 = client.CoreV1Api()

    result = check_pfcp(v1)
    print(result["status"], "-", result.get("peer"), "-", result.get("time"))
    print(result)
