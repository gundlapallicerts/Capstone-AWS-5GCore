from kubernetes import client, config

from checks.pfcp import get_smf_pod, read_smf_logs


def load_kube():
    """Use in-cluster credentials when running as a pod, else the local kubeconfig."""
    try:
        config.load_incluster_config()
    except config.ConfigException:
        config.load_kube_config()


if __name__ == "__main__":
    load_kube()
    v1 = client.CoreV1Api()

    smf = get_smf_pod(v1)
    if smf is None:
        print("No running SMF pod found")
    else:
        print("SMF pod:", smf.metadata.name)
        for line in read_smf_logs(v1, smf):
            if "pfcp" in line.lower():
                print(line)
