# Contributing to Certificate Expiry Checker

Bug reports, ideas and pull requests are welcome, including small ones like fixing a typo.

## Ways to help

- **Report a problem.** [Open an issue](https://github.com/odeyshus/cert-expiry-checker/issues/new) with the command you ran, what you expected and the output you got. Remove any site names you want to keep private.
- **Try it on another system.** It has only been tested on Windows 11. Results from Linux or macOS would help.
- **Suggest an idea.** Sending an alert when a site needs attention is the biggest thing missing.

## Making a change

1. Fork the repository and create a branch, for example `fix-timeout`.
2. Make your change in `check_certs.py` and add a test for it in `test_check_certs.py`.
3. Run the tests. They need no internet.

   ```powershell
   python test_check_certs.py -v
   ```

4. Open a pull request that says what you changed and why.

## Rules for changes

- Certificate checking always stays on.
- Use only Python's standard library.
- One bad site must never stop the others from being checked.

Please be patient and respectful. I'm still learning too.
