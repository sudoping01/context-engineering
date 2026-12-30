FROM debian:bookworm
RUN apt-get update && apt-get install -y --no-install-recommends systemd systemd-sysv dbus curl ca-certificates sudo iproute2 iptables procps gnupg \
 && apt-get clean && rm -f /etc/machine-id /var/lib/dbus/machine-id && touch /etc/machine-id \
 && systemctl mask getty.target console-getty.service systemd-udevd.service systemd-logind.service systemd-modules-load.service sys-kernel-debug.mount sys-kernel-tracing.mount systemd-sysctl.service
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
