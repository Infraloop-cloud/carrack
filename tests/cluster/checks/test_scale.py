# SPDX-License-Identifier: Apache-2.0
"""The cluster, scaled out by itself"""

from conftest import CONFIG, NODES, WORKERS, condition, get, node_params

CLUSTER = CONFIG["cluster_kubeconfig"]
NAMESPACE = f"--namespace={CONFIG['cluster_namespace']}"
ADDED = [node for node in NODES if getattr(node, "scale_out", False)]


def test_workers_scaled():
    """The workers' MachineDeployment has every worker, all available"""
    deployment = get(CLUSTER, NAMESPACE, f"machinedeployment/{CONFIG['cluster_name']}-workers")
    assert deployment["spec"]["replicas"] == len(WORKERS)
    assert deployment["status"].get("availableReplicas") == len(WORKERS)
    assert condition(deployment, "Available") == "True"


@node_params(ADDED)
def test_inspected_by_cluster(node):
    """The cluster's own Ironic inspected the added host"""
    assert get(CLUSTER, NAMESPACE, f"hardwaredata/{node.name}")["spec"].get("hardware")


@node_params(ADDED)
def test_added_to_workers(node):
    """The added host's Machine belongs to the workers' MachineDeployment"""
    machines = get(CLUSTER, NAMESPACE, "machines")["items"]
    machine = next(m for m in machines if m.get("status", {}).get("nodeRef", {}).get("name") == node.name)
    assert machine["metadata"]["labels"].get("cluster.x-k8s.io/deployment-name") == f"{CONFIG['cluster_name']}-workers"
