#!/usr/bin/env bash
# A bare demo machine, so that filming never touches your own installation.
# --privileged is only needed when the product itself runs Docker or system services. Remove it if you can.
set -e
cd "$(dirname "$0")"
NAME=tutorial-box
docker build -q -t "$NAME" . >/dev/null
docker rm -f "$NAME" >/dev/null 2>&1 || true
docker run -d --name "$NAME" --hostname demo-machine --memory 4g --cpus 4 --privileged --cgroupns=private \
  --tmpfs /run --tmpfs /tmp -v /var/lib/docker -v /var/lib/containerd -p 127.0.0.1:18080:8080 "$NAME" >/dev/null
