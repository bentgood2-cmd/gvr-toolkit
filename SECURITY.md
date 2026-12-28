# Security

Please report security problems privately, not in a public issue.

Use GitHub's private vulnerability reporting: the **Security** tab, then **Report a vulnerability**. If that button is
not shown, open an issue that asks for a private contact and contains no details of the problem.

Two boundaries matter most. `gvr-live` runs model-written fixes only in a separate, resource-limited process (no file
writes, capped CPU time, memory and open files) inside a container that runs as an unprivileged user. The `mindtwin`
launcher serves its page on 127.0.0.1 only. Reports about either are especially welcome.
