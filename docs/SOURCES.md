# Source materials and verification

**[Reproduce the offline kit from scratch](REPRODUCE.md)** — build environment, exact commands, inputs and validation.

The [kit](../source/kit/) contains the installer template, builder, package lock and test harness for this release. See the [packaging decisions](ARCHITECTURE.md), [input hashes](../source/build/INPUT-SHA256SUMS), [license](../source/LICENSE.wazuh) and [third-party notices](../THIRD-PARTY-NOTICES.md).

hybrid.3 distributes the expanded installer and checksums. The bundle, individual packages and source archive parts are available in hybrid.2.

## Rebuild the two-file kit

Download the eight distinct package files linked in the [platform table](../README.md). Keep their original filenames in one directory. With Python 3.9+ in a checkout of this release, use the builder and check both output digests.

```bash
python3 source/kit/build.py /path/to/packages
cd source/kit/dist
awk '$2=="install.sh" || $2=="agents.bin"' ../../../SHA256SUMS | sha256sum -c -
```

This assembles the kit from pinned packages. Rebuilding the original upstream binaries from source is a separate task.

## Retrieve the source collection

The [release](https://github.com/vitalitical/wazuh-offline-agent/releases/tag/v4.14.11-hybrid.2) includes the existing hybrid.1 source collection for the same package inputs, split into **19 parts** for transfer. The new installer and test code are separately included in this Git tag. GitHub's automatic source ZIP covers the Git tree only. Some legacy source material in the collection falls outside this kit's platform list.

Download every `sources.tar.gz.part-*` asset and `SHA256SUMS` into a fresh directory. On Linux, check every part, then verify the reconstructed archive before extraction.

```bash
(
  set -eu
  awk '$2 ~ /^sources[.]tar[.]gz[.]part-/ {print}' SHA256SUMS | sha256sum -c -
  cat sources.tar.gz.part-* > sources.tar.gz
  echo 'fc749f1e3e9c8c8c1289a807d862f352e4ec95b5b7d1ffa81d410e92bb6c7010  sources.tar.gz' | sha256sum -c -
  tar -tzf sources.tar.gz
)
```

## Lab tests

Use only a disposable Docker lab. The connected test changes test groups and agent records on the manager. It expects a local single-node Wazuh manager container, local amd64 images, access to manager alerts and interactive API credentials. Review the scripts first. Use [matrix.py](../source/kit/matrix.py) to run the checks. The offline mode needs no manager. The synthetic self-tests do not replace container results.
