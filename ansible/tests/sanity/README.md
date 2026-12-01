# Sanity test ignores

`ansible-test sanity` (the `ansible-test` job in
[`.github/workflows/lint.yaml`](../../../.github/workflows/lint.yaml)) reads
`ignore-<ansible-core version>.txt`, so a new ansible-core needs its own
copy.

- `validate-modules:missing-gplv3-license`: modules in Ansible's own
  collections are GPLv3; this collection is Apache-2.0.
