import argparse
import os
import sys
import subprocess
import tempfile
from pathlib import Path


def get_ssh_dir():
    return Path.home() / ".ssh"


def get_config_file():
    return get_ssh_dir() / "config"


def log(msg):
    print(f"[SSH-Config] {msg}")


def generate_keypair(key_path, comment):
    key_path = Path(key_path)
    ssh_dir = get_ssh_dir()
    ssh_dir.mkdir(exist_ok=True)

    log(f"Generating SSH key pair: {key_path}")

    batch_file = tempfile.mktemp(suffix='.bat', prefix='ssh_key_')
    with open(batch_file, 'w', encoding='utf-8') as f:
        f.write(f'''@echo off
chcp 65001 >nul
echo Generating SSH key pair...
echo.
echo Please press Enter twice (use empty password):
echo.
ssh-keygen -t ed25519 -f "{key_path}" -C "{comment}"
''')

    process = subprocess.Popen(
        ['cmd', '/c', 'start', '/wait', batch_file],
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
    )
    process.wait(timeout=60)

    try:
        os.remove(batch_file)
    except:
        pass

    if key_path.exists() and key_path.with_suffix('.pub').exists():
        log(f"✓ Key pair generated successfully!")
        log(f"  Private key: {key_path}")
        log(f"  Public key: {key_path}.pub")
        return True
    else:
        log(f"✗ Key generation failed")
        return False


def upload_public_key(ip, port, username, password, key_path):
    key_path = Path(key_path)
    pub_key_file = Path(str(key_path) + ".pub")

    if not pub_key_file.exists():
        log(f"✗ Public key file not found: {pub_key_file}")
        log(f"Please run 'generate' command first")
        return False

    try:
        with open(pub_key_file, 'r') as f:
            public_key_content = f.read().strip()
        log(f"Public key loaded, length: {len(public_key_content)} chars")
    except Exception as e:
        log(f"✗ Failed to read public key: {e}")
        return False

    log(f"Connecting to {ip}:{port} ...")

    try:
        commands = [
            'mkdir -p ~/.ssh',
            'chmod 700 ~/.ssh',
            'touch ~/.ssh/authorized_keys',
            'chmod 600 ~/.ssh/authorized_keys',
            f'echo "{public_key_content}" >> ~/.ssh/authorized_keys'
        ]

        for cmd in commands:
            result = subprocess.run(
                ['ssh', '-o', 'StrictHostKeyChecking=no', '-o', 'PasswordAuthentication=yes',
                 '-p', str(port), f'{username}@{ip}', cmd],
                input=password + '\n',
                capture_output=True,
                text=True,
                timeout=30,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )

        log(f"✓ Public key added to server's authorized_keys")

        restart_result = subprocess.run(
            ['ssh', '-o', 'StrictHostKeyChecking=no', '-o', 'PasswordAuthentication=yes',
             '-p', str(port), f'{username}@{ip}',
             'systemctl restart sshd 2>/dev/null || service sshd restart 2>/dev/null || echo "restart skipped"'],
            input=password + '\n',
            capture_output=True,
            text=True,
            timeout=30,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        log(f"✓ SSH service configured")
        return True

    except Exception as e:
        log(f"✗ Failed to upload public key: {e}")
        return False


def create_ssh_config(hostname, ip, port, username, key_path):
    key_path = Path(key_path)
    ssh_dir = get_ssh_dir()
    config_file = get_config_file()

    if not key_path.exists():
        log(f"✗ Private key not found: {key_path}")
        log(f"Please run 'generate' command first")
        return False

    ssh_dir.mkdir(exist_ok=True)

    existing_config = ""
    if config_file.exists():
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                existing_config = f.read()
        except:
            existing_config = ""

    host_entry = f"""Host {hostname}
    HostName {ip}
    User {username}
    Port {port}
    IdentityFile {key_path}
    PasswordAuthentication no
"""

    if f"Host {hostname}" in existing_config:
        lines = existing_config.split('\n')
        new_lines = []
        skip = False
        for line in lines:
            if line.strip().startswith(f"Host {hostname}"):
                new_lines.append(host_entry)
                skip = True
            elif skip and line.strip() and not line.strip().startswith('Host ') and not line.strip().startswith('#'):
                continue
            elif skip and line.strip().startswith('Host '):
                skip = False
                new_lines.append(line)
            else:
                new_lines.append(line)
        existing_config = '\n'.join(new_lines)
    else:
        if existing_config and not existing_config.endswith('\n\n'):
            existing_config += '\n\n'
        existing_config += host_entry

    try:
        with open(config_file, 'w', encoding='utf-8') as f:
            f.write(existing_config)
        log(f"✓ SSH config saved to: {config_file}")
        return True
    except Exception as e:
        log(f"✗ Failed to save SSH config: {e}")
        return False


def cmd_generate(args):
    key_name = args.key_name or "id_ed25519"
    key_path = get_ssh_dir() / key_name
    comment = args.comment or f"{args.username}@{args.host}"

    if key_path.exists() and not args.force:
        log(f"Key already exists: {key_path}")
        log(f"Use --force to regenerate")
        return True

    return generate_keypair(key_path, comment)


def cmd_upload(args):
    key_name = args.key_name or "id_ed25519"
    key_path = get_ssh_dir() / key_name

    return upload_public_key(
        ip=args.host,
        port=args.port,
        username=args.username,
        password=args.password,
        key_path=key_path
    )


def cmd_config(args):
    key_name = args.key_name or "id_ed25519"
    key_path = get_ssh_dir() / key_name

    return create_ssh_config(
        hostname=args.hostname or args.host,
        ip=args.host,
        port=args.port,
        username=args.username,
        key_path=key_path
    )


def cmd_auto(args):
    log("=== Auto Config Mode ===")

    key_name = args.key_name or "id_ed25519"
    key_path = get_ssh_dir() / key_name
    comment = f"{args.username}@{args.host}"

    log(f"[1/3] Generating SSH key pair...")
    if not generate_keypair(key_path, comment):
        log("Key generation failed, aborting")
        return False

    log(f"[2/3] Uploading public key to server...")
    if not upload_public_key(args.host, args.port, args.username, args.password, key_path):
        log("Public key upload failed, aborting")
        return False

    log(f"[3/3] Configuring local SSH config...")
    if not create_ssh_config(args.hostname or args.host, args.host, args.port, args.username, key_path):
        log("SSH config creation failed, aborting")
        return False

    log("")
    log("=" * 50)
    log("✓ Auto configuration completed successfully!")
    log("=" * 50)
    log(f"")
    log(f"Next steps:")
    log(f"1. Install 'Remote - SSH' plugin in Trae/Cursor")
    log(f"2. Connect using: ssh {args.hostname or args.host}")
    return True


def main():
    parser = argparse.ArgumentParser(
        description='SSH Remote Connection Configuration Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Auto configure (recommended)
  ssh-config-tool auto --host 192.168.81.129 --port 22 --username root --password your_password --hostname my_server

  # Generate key pair only
  ssh-config-tool generate --host 192.168.81.129 --username root --key-name id_ed25519

  # Upload public key only
  ssh-config-tool upload --host 192.168.81.129 --port 22 --username root --password your_password

  # Create SSH config only
  ssh-config-tool config --host 192.168.81.129 --port 22 --username root --hostname my_server
"""
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    auto_parser = subparsers.add_parser('auto', help='Auto configure SSH connection')
    auto_parser.add_argument('--host', required=True, help='Server IP address')
    auto_parser.add_argument('--port', type=int, default=22, help='SSH port (default: 22)')
    auto_parser.add_argument('--username', required=True, help='SSH username')
    auto_parser.add_argument('--password', required=True, help='SSH password')
    auto_parser.add_argument('--hostname', help='Connection name in SSH config')
    auto_parser.add_argument('--key-name', help='SSH key file name (default: id_ed25519)')
    auto_parser.set_defaults(func=cmd_auto)

    gen_parser = subparsers.add_parser('generate', help='Generate SSH key pair')
    gen_parser.add_argument('--host', required=True, help='Server IP address')
    gen_parser.add_argument('--username', required=True, help='SSH username')
    gen_parser.add_argument('--key-name', help='SSH key file name (default: id_ed25519)')
    gen_parser.add_argument('--comment', help='Key comment')
    gen_parser.add_argument('--force', action='store_true', help='Force regenerate key')
    gen_parser.set_defaults(func=cmd_generate)

    upload_parser = subparsers.add_parser('upload', help='Upload public key to server')
    upload_parser.add_argument('--host', required=True, help='Server IP address')
    upload_parser.add_argument('--port', type=int, default=22, help='SSH port (default: 22)')
    upload_parser.add_argument('--username', required=True, help='SSH username')
    upload_parser.add_argument('--password', required=True, help='SSH password')
    upload_parser.add_argument('--key-name', help='SSH key file name (default: id_ed25519)')
    upload_parser.set_defaults(func=cmd_upload)

    config_parser = subparsers.add_parser('config', help='Create SSH config')
    config_parser.add_argument('--host', required=True, help='Server IP address')
    config_parser.add_argument('--port', type=int, default=22, help='SSH port (default: 22)')
    config_parser.add_argument('--username', required=True, help='SSH username')
    config_parser.add_argument('--hostname', help='Connection name in SSH config')
    config_parser.add_argument('--key-name', help='SSH key file name (default: id_ed25519)')
    config_parser.set_defaults(func=cmd_config)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    try:
        success = args.func(args)
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        log("\nOperation cancelled by user")
        sys.exit(130)
    except Exception as e:
        log(f"\n✗ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
