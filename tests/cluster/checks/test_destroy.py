# SPDX-License-Identifier: Apache-2.0
"""The bootstrap cluster, deleted after the pivot"""

from pathlib import Path

from conftest import CONFIG, condition, get

CLUSTER = CONFIG["cluster_kubeconfig"]
NAMESPACE = f"--namespace={CONFIG['cluster_namespace']}"


def test_bootstrap_node_gone(local):
    """The bootstrap cluster's node container is gone"""
    names = local.check_output("docker ps --all --format '{{.Names}}'").split()
    assert CONFIG["bootstrap_node"] not in names


def test_bootstrap_kubeconfig_removed():
    """The bootstrap cluster's kubeconfig is removed"""
    assert not Path(CONFIG["bootstrap_kubeconfig"]).exists()


def test_cluster_still_available():
    """Cluster API, in the cluster, still reports it available"""
    cluster = get(CLUSTER, NAMESPACE, f"cluster/{CONFIG['cluster_name']}")
    assert condition(cluster, "Available") == "True"
