# Cluster test

Deploys a cluster from a carrack node image onto emulated bare-metal hosts
with the [`carrack.capm3`](../../ansible/) collection, the way a user would,
and checks the result with [testinfra](https://testinfra.readthedocs.io/).
CI runs it in [`.github/workflows/cluster-test.yaml`](../../.github/workflows/cluster-test.yaml).

```bash
tests/cluster/run.sh images/output/ubuntu-24.04-nvidia-1-36.qcow2
```

`run.sh`:

1. Sets up a Python environment from [`requirements.txt`](requirements.txt)
   (pinned by hash) and installs the collections in
   [`requirements.yml`](requirements.yml): `carrack.capm3` from this repository
   and `kubernetes.core`.
2. **Emulated datacenter** ([`datacenter.yml`](datacenter.yml)): a libvirt
   provisioning network, a UEFI VM for each host in [`vars.yml`](vars.yml) (a
   control-plane node and two workers, one of them kept for step 10),
   sushy-tools as their Redfish BMCs, an HTTP server for the image and an SSH
   key for the checks.
3. **Checks** of the datacenter, before Metal3 takes over the VMs.
4. **`carrack.capm3.deploy`**, with [`vars.yml`](vars.yml): kind, Metal3, the
   hosts enrolled and inspected, the cluster provisioned onto them, Kube-OVN.
   [`files/host-failed.sh`](files/host-failed.sh) stops the waits as soon as a
   VM's Ironic agent reports a failure, the VM is paused or the runner ran out
   of memory, which the BareMetalHosts don't always show.
5. **Checks** of the bootstrap cluster, Metal3, the cluster and, over SSH, the
   nodes themselves.
6. **`carrack.capm3.pivot`**: moves Cluster API and Metal3 into the cluster,
   with Ironic on the worker.
7. **Checks** that the cluster manages itself: its providers, Ironic and BMO,
   the hosts adopted by its Ironic, and nothing left in the bootstrap
   cluster.
8. **`carrack.capm3.destroy`** deletes the bootstrap cluster, and **checks**
   that it is gone while the cluster stays available.
9. Shrinks the VMs through their memory balloons to what each guest uses,
   plus headroom (`shrink.txt` in the logs): a host only needs its full 6 GiB
   while the Ironic agent holds the image in RAM.
10. **`carrack.capm3.scale`**, with the third VM added to the hosts: the
    cluster enrolls it, and its own Ironic inspects and provisions it as a
    second worker. Then shrinks the new worker too.
11. **Checks** of the cluster again, with all three nodes, and of the scaled
    workers.
12. Collects logs into `tests/cluster/logs/` ([`logs.yml`](logs.yml)) and tears
    everything down ([`teardown.yml`](teardown.yml)), whatever the outcome.
    `memory.txt` samples the runner's available memory and each VM's, as
    three 6 GiB VMs only fit the 16 GB runner because the VMs don't use all
    of theirs, are shrunk once provisioned, and kind is gone before the
    third one starts.

Each check's docstring is its line in the results table, which also goes to
the GitHub job summary; the JUnit reports are in the logs.

## Requirements

x86_64 Linux with KVM, libvirt (`qemu:///system`), virt-install, OVMF,
python3-libvirt, python3-venv, docker usable without sudo, systemd and
passwordless sudo. The workflow installs the packages on GitHub's
ubuntu-24.04 runner.

`KEEP=1` leaves everything running after the test; `run.sh --cleanup` removes
it. `KUBERNETES_VERSION` (default: `images/kubernetes-version`) and
`DIB_UBUNTU_NVIDIA_KERNEL` (default: the `ubuntu-nvidia-kernel` element's) are
what the checks expect on the nodes.
