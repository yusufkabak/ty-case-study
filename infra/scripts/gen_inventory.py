import argparse, subprocess, re, pathlib, time

def run(cmd, cwd, retries=8, sleep_s=2):
    last = None
    for _ in range(retries):
        try:
            return subprocess.check_output(cmd, cwd=cwd, text=True, stderr=subprocess.STDOUT)
        except subprocess.CalledProcessError as e:
            last = e.output or ""
            # Vagrant lock/busy ise retry
            if ("MachineActionLockedError" in last) or ("another process is already executing" in last):
                time.sleep(sleep_s)
                continue
            raise
    raise SystemExit(f"Command failed after retries: {cmd}\nLast output:\n{last}")

def ssh_cfg(machine, vagrant_dir):
    p = run(["vagrant", "ssh-config", machine], cwd=vagrant_dir)
    def grab(key):
        m = re.search(rf"^\s*{key}\s+(.+)$", p, re.M)
        return m.group(1).strip() if m else None
    return {
        "host": grab("HostName"),
        "user": grab("User"),
        "port": grab("Port"),
        "key":  grab("IdentityFile"),
    }

def vm_private_ip(machine, vagrant_dir):
    # VM içine girip 172.x gibi IP'yi al
    out = run(["vagrant", "ssh", machine, "-c", "bash -lc \"hostname -I\""], cwd=vagrant_dir).strip()
    ips = [x for x in out.split() if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", x)]
    ips = [ip for ip in ips if not ip.startswith("127.") and not ip.startswith("169.254.")]
    return ips[0] if ips else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vagrant-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--internal", action="store_true", help="Controller VM içinden kullanılacak inventory")
    args = ap.parse_args()

    vdir = pathlib.Path(args.vagrant_dir).resolve()
    out  = pathlib.Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    machines = run(["vagrant", "status", "--machine-readable"], cwd=vdir)
    names = sorted({line.split(",")[1] for line in machines.splitlines() if ",state," in line})

    groups = {
        "kafka_brokers": [n for n in names if n.startswith("kafka-broker-")],
        "kafka_controller": [n for n in names if n.startswith("kafka-controller-")],
        "kafka_connects": [n for n in names if n.startswith("kafka-connect-")],
        "observabilitys": [n for n in names if n.startswith("observability-")],
    }

    lines = []
    if args.internal:
        lines += ["[all:vars]",
                  "ansible_connection=ssh",
                  "ansible_user=vagrant",
                  "ansible_ssh_private_key_file=/home/vagrant/.ssh/id_rsa",
                  "ansible_ssh_common_args='-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null'",
                  ""]
    else:
        lines += ["[all:vars]",
                  "ansible_connection=ssh",
                  "ansible_ssh_common_args='-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null'",
                  ""]

    for g, hosts in groups.items():
        if not hosts:
            continue
        lines += [f"[{g}]"]
        for h in hosts:
            if args.internal:
                ip = vm_private_ip(h, vdir)
                if not ip:
                    continue
                lines += [f"{h} ansible_host={ip}"]
            else:
                c = ssh_cfg(h, vdir)
                host = c["host"] or "127.0.0.1"
                port = c["port"] or "22"
                user = c["user"] or "vagrant"
                key  = c["key"]
                key_q = f"\"{key}\"" if key else ""
                lines += [f"{h} ansible_host={host} ansible_port={port} ansible_user={user} ansible_ssh_private_key_file={key_q}"]
        lines += [""]
    lines += [
        "[kafka_broker:children]",
        "kafka_brokers",
        ""
    ]
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote ({'INTERNAL' if args.internal else 'EXTERNAL'}): {out}")

if __name__ == "__main__":
    main()
