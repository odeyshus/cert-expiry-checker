# Certificate Expiry Checker

> Know which website certificates are about to expire, before your visitors see a warning page.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Tested_on-Windows_11-0078D4)
![Dependencies](https://img.shields.io/badge/Dependencies-none-2ea44f)
![Tests](https://img.shields.io/badge/Tests-10_offline-2ea44f)
![License](https://img.shields.io/badge/License-MIT-green)

A small Python tool that connects to each website on your list, checks its security certificate and tells you how many days are left. Run it by hand, or let Windows run it every morning.

```text
OK      github.com: 37 days left
OK      python.org: 54 days left
FAILED  expired.badssl.com: bad certificate: certificate has expired
FAILED  wrong.host.badssl.com: bad certificate: Hostname mismatch, certificate is not valid for 'wrong.host.badssl.com'.
FAILED  no-such-site.invalid: could not connect: site name not found
3 of 5 sites need attention
```

*A real run from 21 December 2026. The last three sites are broken on purpose. `badssl.com` is a public site for testing bad certificates.*

---

## The problem

Every HTTPS website has a certificate with an expiry date. If nobody renews it in time, visitors get a full-page security warning.

Let's Encrypt used to email site owners before that happened. It stopped on 4 June 2025, so anyone who relied on those emails needs another reminder. This tool is one.

---

## Quick start

You need [Python 3.12](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads). There is nothing else to install.

**1. Download it**

```powershell
git clone https://github.com/odeyshus/cert-expiry-checker.git
cd cert-expiry-checker
```

**2. List your sites** in `sites.txt`, one name per line, without `https://`:

```text
github.com
python.org
```

**3. Run it**

```powershell
python check_certs.py
```

You should see one line per site, then a count of how many need attention. For an earlier warning, for example at 40 days:

```powershell
python check_certs.py --days 40
```

---

## What the results mean

| Result | Meaning | What to do |
|---|---|---|
| `OK` | More than 21 days left | Nothing |
| `SOON` | 21 days or fewer left | Renew the certificate |
| `FAILED` `bad certificate` | Expired, wrong name or not trusted | Replace or correct the certificate |
| `FAILED` `could not connect` | The site could not be reached | Check the name, the server and the network |

The exit code is `0` when every site is `OK`, and `1` when a site needs attention or the check could not run.

---

## How it works

```text
sites.txt
    │
    ▼
Connect on port 443 ───── no answer ──► FAILED  could not connect
    │
    ▼
Certificate valid? ────── no ─────────► FAILED  bad certificate
    │ yes
    ▼
More than 21 days left? ─ no ─────────► SOON
    │ yes
    ▼
    OK
```

### Key decisions

- **Certificate checking is never switched off.** A bad certificate is reported as a failure, not ignored. A test guards this.
- **"Bad certificate" and "could not connect" are separate.** They have different causes and different fixes.
- **One bad site does not stop the rest.** Each error becomes a one-line reason and the next site is checked.
- **No extra packages.** It uses only Python's standard library, so there is nothing to install or keep updated.

---

## Run it every day with Windows Task Scheduler

1. Open PowerShell in this folder and create the task. It runs at 9:00 every morning:

   ```powershell
   $action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c python check_certs.py > last_result.txt 2>&1" -WorkingDirectory (Get-Location).Path
   $trigger = New-ScheduledTaskTrigger -Daily -At "09:00"
   $settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
   Register-ScheduledTask -TaskName "Certificate expiry check" -Action $action -Trigger $trigger -Settings $settings
   ```

2. Run it once now to test it:

   ```powershell
   Start-ScheduledTask -TaskName "Certificate expiry check"
   ```

3. Wait about 30 seconds, then read the report and the exit code:

   ```powershell
   Get-Content last_result.txt
   (Get-ScheduledTaskInfo -TaskName "Certificate expiry check").LastTaskResult
   ```

To remove the task:

```powershell
Unregister-ScheduledTask -TaskName "Certificate expiry check"
```

---

## Testing

```powershell
python test_check_certs.py -v
```

The 10 tests fake the network, so they need no internet and finish in under a second. They cover healthy, expiring, expired, wrong-name, unknown and slow sites, the exact 21-day limit, and the exit codes.

To check the tests themselves, I planted three bugs in copies of the code: warning a day late, switching certificate checking off, and always reporting success. The tests caught all three.

---

## What broke and how I fixed it

- **Bad sites crashed the tool.** The first version stopped with a long Python error on an expired certificate, a wrong name or an unknown site. Now each error is caught, printed as a one-line reason, and the next site is checked.
- **The test sites sometimes timed out.** On some runs `badssl.com` was too slow to answer, so its certificate could not be checked. I could not fix someone else's server, so the tool reports `could not connect` separately from `bad certificate`.
- **The daily check would always have reported a problem.** The three broken test sites were still in `sites.txt`. I removed them, and the scheduled run then finished with exit code `0`.

---

## Status

Finished. Version 1.0.0 is released, and the daily check first ran by itself on 22 December 2026.

---

## Known limitations

- It does not send an email or show a pop-up. You read `last_result.txt`.
- A slow site can show as `FAILED`. Run the check again before acting on it.
- The daily task runs only while you are signed in. If the computer was off at 9:00, it runs soon after you are back.
- If you move this folder, remove the daily task and create it again.

---

## Project files

| File | Purpose |
|---|---|
| `check_certs.py` | The tool |
| `sites.txt` | The websites to check |
| `test_check_certs.py` | The tests |
| `CONTRIBUTING.md` | How to help |
| `LICENSE` | The MIT licence |

---

## Contributing

Contributions are welcome, from bug reports to pull requests. See [CONTRIBUTING.md](CONTRIBUTING.md) for how to help.

[Report a problem or suggest an idea](https://github.com/odeyshus/cert-expiry-checker/issues/new)

---

## License

MIT. You may use, change and share this code. See [LICENSE](LICENSE).
