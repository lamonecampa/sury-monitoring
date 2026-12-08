# LAN agent setup (60-second polling)

## Where to run it

Run the agent on an always-on Linux host or Windows workstation/server that can reach the management IPs of Proxmox and MikroTik. Do not expose Proxmox or RouterOS management ports to the internet. The agent is not packaged in Docker.

## Requirements

- Python 3.10+
- Outbound HTTPS access to api.github.com
- LAN access to the configured Proxmox and MikroTik management endpoints

## Configure

1. Copy `agent/.env.example` to a private `.env` file on the agent machine.
2. Set `GITHUB_REPOSITORY=lamonecampa/sury-monitoring`.
3. Create a fine-grained GitHub token limited to this repository, with Contents read/write permission. Put it in `GITHUB_TOKEN`. The token is used to send repository_dispatch events; protect it like a password.
4. Create a dedicated Proxmox API token with read-only permissions for the required node status endpoints.
5. Create a dedicated MikroTik user with read-only access. Enable REST over HTTPS (www-ssl), restrict it to the agent's source IP, and use a trusted certificate where possible.
6. Configure website URLs and TCP targets.

## Run

Linux/macOS:
```bash
set -a
. ./.env
set +a
python3 agent.py
```

Windows PowerShell:
```powershell
Get-Content .env | Where-Object { $_ -match '^[^#].*=' } | ForEach-Object {
  $name, $value = $_ -split '=', 2
  [Environment]::SetEnvironmentVariable($name, $value)
}
py agent.py
```

Keep the process running with the operating system's service manager or scheduled startup. Do not paste real secrets into GitHub files or issues.

## Verify

- Check the agent console for a successful snapshot.
- Open the repository Actions tab and verify the **Deploy Sury Monitoring** workflow completes.
- Open the GitHub Pages URL and confirm the timestamp changes.

## Security note

The GitHub token is a significant trust boundary: anyone who obtains it may write repository contents within its granted scope. Use a dedicated fine-grained token, rotate it if exposed, and never place it in the browser frontend.
