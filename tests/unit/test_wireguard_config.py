"""Test that WireGuard configuration doesn't log the private key."""

import argparse
import logging
import pathlib
import subprocess
from unittest.mock import patch

import pytest

from nilrt_snac._configs import _wireguard_config

GENERATED_KEY = "R2VuZXJhdGVkUHJpdmF0ZUtleUZvclVuaXRUZXN0cyE="
INLINE_KEY = "SW5saW5lUHJpdmF0ZUtleUZvclVuaXRUZXN0c0FiYyE="
PUBLIC_KEY = "UHVibGljS2V5Rm9yVW5pdFRlc3RzQWJjZGVmZ2hpamsh"
WGLV0_CONF = """\
[Interface]
Address = 172.16.1.1/24
ListenPort = 51820
Saveconfig = false
PostUp = wg set %i private-key /etc/wireguard/wglv0.privatekey
"""


@pytest.fixture
def wireguard(tmp_path: pathlib.Path):
    """A _WireguardConfig whose files are under tmp_path, with `wg` faked."""
    wireguard_dir = tmp_path / "etc" / "wireguard"
    wireguard_dir.mkdir(parents=True)
    (tmp_path / "etc" / "ifplugd").mkdir(parents=True)

    def rooted(cls):
        return lambda path: cls(tmp_path / pathlib.Path(path).relative_to("/"))

    def fake_run(argv, *args, **kwargs):
        if argv[1] == "genkey":
            return subprocess.CompletedProcess(argv, 0, stdout=f"{GENERATED_KEY}\n".encode())
        return subprocess.CompletedProcess(argv, 0, stdout=f"{PUBLIC_KEY}\n")

    config = _wireguard_config._WireguardConfig()
    with patch.object(
        _wireguard_config, "_ConfigFile", side_effect=rooted(_wireguard_config._ConfigFile)
    ), patch.object(
        _wireguard_config,
        "EqualsDelimitedConfigFile",
        side_effect=rooted(_wireguard_config.EqualsDelimitedConfigFile),
    ), patch.object(_wireguard_config, "run_with_logging"), patch.object(
        _wireguard_config.subprocess, "run", side_effect=fake_run
    ), patch.object(config._opkg_helper, "install"):
        yield config, wireguard_dir


def _configure(config: _wireguard_config._WireguardConfig, dry_run: bool = False) -> None:
    config.configure(argparse.Namespace(dry_run=dry_run))


def test_configure_does_not_log_generated_private_key(wireguard, caplog):
    config, wireguard_dir = wireguard
    (wireguard_dir / "wglv0.conf").write_text(WGLV0_CONF)
    with caplog.at_level(logging.DEBUG):
        _configure(config)
    assert (wireguard_dir / "wglv0.privatekey").read_text() == GENERATED_KEY
    assert "Not logging the contents" in caplog.text
    assert GENERATED_KEY not in caplog.text


@pytest.mark.parametrize("dry_run", [False, True])
def test_configure_does_not_log_inline_private_key(wireguard, caplog, dry_run):
    config, wireguard_dir = wireguard
    (wireguard_dir / "wglv0.conf").write_text(WGLV0_CONF + f"PrivateKey = {INLINE_KEY}\n")
    with caplog.at_level(logging.DEBUG):
        _configure(config, dry_run=dry_run)
    assert "Not logging the contents" in caplog.text
    assert INLINE_KEY not in caplog.text


def test_configure_does_not_log_existing_private_key(wireguard, caplog):
    config, wireguard_dir = wireguard
    (wireguard_dir / "wglv0.conf").write_text(WGLV0_CONF)
    (wireguard_dir / "wglv0.privatekey").write_text(GENERATED_KEY)
    (wireguard_dir / "wglv0.publickey").write_text(PUBLIC_KEY)
    with caplog.at_level(logging.DEBUG):
        _configure(config)
    assert "Not logging the contents" in caplog.text
    assert GENERATED_KEY not in caplog.text
