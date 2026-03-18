Copy the unit files into the user systemd directory:

  mkdir -p ~/.config/systemd/user
  cp /home/will/mcp_server/systemd/daily-digest.service ~/.config/systemd/user/
  cp /home/will/mcp_server/systemd/daily-digest.timer ~/.config/systemd/user/
  cp /home/will/mcp_server/systemd/death-digest.service ~/.config/systemd/user/
  cp /home/will/mcp_server/systemd/death-digest.timer ~/.config/systemd/user/

Reload and enable:

  systemctl --user daemon-reload
  systemctl --user enable --now daily-digest.timer
  systemctl --user enable --now death-digest.timer

Check status:

  systemctl --user list-timers --all | grep daily-digest
  systemctl --user list-timers --all | grep death-digest
  systemctl --user status daily-digest.service
  systemctl --user status death-digest.service

Run immediately:

  systemctl --user start daily-digest.service
  systemctl --user start death-digest.service

Logs:

  ls -lt /home/will/data/digest_logs
