"""Tests for check_certs.py. The network is faked, so no internet is needed."""

import contextlib
import io
import socket
import ssl
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import check_certs


def certificate_with(days):
    """Return a pretend certificate that expires in this many days (plus an hour)."""
    expires = time.gmtime(time.time() + days * 86400 + 3600)
    return {"notAfter": time.strftime("%b %d %H:%M:%S %Y GMT", expires)}


def certificate_error(reason):
    error = ssl.SSLCertVerificationError(1, "certificate verify failed")
    error.verify_message = reason
    return error


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.connect = self.fake("socket.create_connection")
        self.wrap = self.fake("ssl.SSLContext.wrap_socket", autospec=True)

    def fake(self, name, **options):
        patcher = mock.patch(name, **options)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def site_has_days_left(self, days):
        secure = self.wrap.return_value.__enter__.return_value
        secure.getpeercert.return_value = certificate_with(days)

    def test_healthy_site_is_ok(self):
        self.site_has_days_left(60)
        self.assertEqual(check_certs.check("example.com", 21), ("OK", "60 days left"))

    def test_21_days_is_soon_but_22_is_ok(self):
        self.site_has_days_left(21)
        self.assertEqual(check_certs.check("example.com", 21), ("SOON", "21 days left"))
        self.site_has_days_left(22)
        self.assertEqual(check_certs.check("example.com", 21), ("OK", "22 days left"))

    def test_expired_certificate_is_failed(self):
        self.wrap.side_effect = certificate_error("certificate has expired")
        self.assertEqual(check_certs.check("example.com", 21),
                         ("FAILED", "bad certificate: certificate has expired"))

    def test_wrong_name_is_failed(self):
        self.wrap.side_effect = certificate_error("Hostname mismatch")
        self.assertEqual(check_certs.check("example.com", 21),
                         ("FAILED", "bad certificate: Hostname mismatch"))

    def test_unknown_site_is_failed(self):
        self.connect.side_effect = socket.gaierror(11001, "getaddrinfo failed")
        self.assertEqual(check_certs.check("example.com", 21),
                         ("FAILED", "could not connect: site name not found"))

    def test_timeout_is_failed(self):
        self.connect.side_effect = TimeoutError("timed out")
        self.assertEqual(check_certs.check("example.com", 21),
                         ("FAILED", "could not connect: timed out"))

    def test_certificate_checking_is_switched_on(self):
        self.site_has_days_left(60)
        check_certs.check("example.com", 21)
        context = self.wrap.call_args.args[0]
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(context.check_hostname)
        self.assertEqual(self.wrap.call_args.kwargs["server_hostname"], "example.com")


class ExitCodeTests(unittest.TestCase):
    def exit_code_for(self, *statuses):
        """Run the whole program with one pretend site per status."""
        with tempfile.TemporaryDirectory() as folder:
            sites = Path(folder) / "sites.txt"
            sites.write_text("example.com\n" * len(statuses), encoding="utf-8")
            with (mock.patch("check_certs.SITES_FILE", sites),
                  mock.patch("check_certs.check", side_effect=[(s, "") for s in statuses]),
                  mock.patch("sys.argv", ["check_certs.py"]),
                  contextlib.redirect_stdout(io.StringIO())):
                return check_certs.main()

    def test_all_ok_gives_0(self):
        self.assertEqual(self.exit_code_for("OK", "OK"), 0)

    def test_soon_or_failed_gives_1(self):
        self.assertEqual(self.exit_code_for("OK", "SOON"), 1)
        self.assertEqual(self.exit_code_for("FAILED", "OK"), 1)

    def test_empty_list_is_an_error(self):
        with self.assertRaises(SystemExit) as stopped:
            self.exit_code_for()
        self.assertIn("nothing was checked", stopped.exception.code)


if __name__ == "__main__":
    unittest.main()
