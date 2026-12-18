# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).


## [Unreleased]



## [4.0.0] - 2026-12-18

Release adding support for the major and breaking changes that have been put into the NILRT 27.0 release for CRA compliance.
Service for the NI coordinated 27Q1 release, NILRT 27.0.
This version includes GitHub changes through PR #119.

This release contains a rearchitecture of how SNAC builds the device firewall (see below).


### Added

* ``nilrt-snac configure`` now installs and uses the Advanced Intrusion Detection Environment (AIDE) scanner that NILRT now offers in the package feed. The module can be disabled from the SNAC config file. (#102)


### Changed

* ``nilrt-snac configure`` now sets ``firewall.enabled`` to ``True`` in ``ni-rt.ini`` and starts firewalld if it isn't running, as NILRT 27.0 requires. ``nilrt-snac verify`` fails if ``firewall.enabled`` isn't ``True``. (#92)
* The SNAC firewall now opens the NI RPC server port (43973/tcp) through the WireGuard tunnel with a new ``ni-orb-rpc-server`` firewalld service that ``nilrt-snac`` installs, instead of with ``ni-rpc-server``. (#92)
* ``nilrt-snac --dry-run configure`` now logs the firewall packages it would install. (#93)
* ``nilrt-snac configure`` now installs ``ni-firewall-dropins``, and opens the services that installed NI packages declare in ``/etc/ni/firewall/open.d`` on both the plain network and the WireGuard tunnel. Services that no package declares stay open only through the tunnel, as before. ``nilrt-snac verify`` fails if the ``ni-dropins`` policy is missing, isn't attached to the ``public`` and ``work`` zones, or doesn't open a declared service. (#95)
* The SNAC firewall now blocks outbound HTTP (port 80) on both the plain network and the WireGuard tunnel, and ``nilrt-snac verify`` fails if the ``public-out`` or ``work-out`` policy allows it. Package feeds on other hosts must be served over HTTPS; offline feeds that NI Hardware Manager serves through its SSH connection to the device are not affected. (#99)
* ``nilrt-snac configure`` and ``nilrt-snac verify`` now check ``/etc/os-release`` and refuse to run, with exit code 128, unless the system is NI Linux RT 12.x. Previously they only checked that the system was NILRT, of any version. The check also runs with ``--dry-run``. Pass the new ``--force`` option to run on an unsupported OS anyway. (#101)


### Removed

* The ``niauth`` module. ``nilrt-snac configure`` no longer removes ``ni-auth`` and ``niacctbase-sudo`` or deletes the root password, because current NILRT releases no longer integrate NIAuth with PAM. ``nilrt-snac verify`` no longer fails if they are installed, and ``nilrt-snac-conflicts`` now conflicts only with ``ni-auth`` versions before 27.1.0. Remove any ``niauth`` line from ``/etc/snac/snac.conf``: ``configure`` and ``verify`` now fail on it with an unknown module name error. (#90)


### Fixed

* ``nilrt-snac configure`` no longer prints ``rmmod: ERROR: Module ... is not currently loaded`` lines when the WiFi modules it disables aren't loaded. (#90)
* ``nilrt-snac configure`` no longer appends a duplicate ``ARGS_wglv0`` block to ``/etc/ifplugd/ifplugd.conf`` on every run, and collapses duplicates left by earlier versions. (#94)
* If ``/etc/wireguard/wglv0.conf`` sets ``PrivateKey`` inline and ``wglv0.privatekey`` doesn't exist, ``nilrt-snac configure`` writes the inline key to the key files instead of generating a new one, so the ``PostUp`` hook no longer replaces the inline key. (#94)
* ``nilrt-snac verify`` no longer crashes with a traceback when firewalld is installed but not running. It now reports the failed ``firewall-cmd --check-config`` as a verification error. (#97)
* The ``Exit code:`` footer of ``/var/log/nilrt-snac`` logs now records the command's real exit code, instead of always ``0``. (#98)
* With ``-v``, the ``nilrt-snac`` version and arguments are now written to the ``/var/log/nilrt-snac`` log, not only to the console. (#98)
* Run as a normal user, ``nilrt-snac configure`` and ``nilrt-snac verify --log`` no longer crash with a traceback because they can't create ``/var/log/nilrt-snac``. They now report that they must run as root, with exit code 128. (#111)
* ``nilrt-snac --dry-run configure`` no longer runs ``opkg update`` or writes a log to ``/var/log/nilrt-snac``. ``nilrt-snac --dry-run verify --log`` writes no log either, and warns that ``--log`` is ignored. (#111)
* The reboot notice at the end of ``nilrt-snac configure`` no longer says to log in as ``root`` with no password. ``configure`` doesn't change the root password. (#111)
* ``nilrt-snac configure`` no longer replaces a valid audit email address, given with ``--audit-email`` or already set as ``action_mail_acct`` in ``/etc/audit/auditd.conf``, with ``root@<hostname>``. It uses ``root@<hostname>`` only when the address is missing or invalid and ``-y`` skips the prompt, and warns when this replaces an invalid ``--audit-email``. (#111)
* ``nilrt-snac --dry-run configure`` no longer creates a missing ``adm`` or ``sudo`` group. It logs the groups it would create instead. (#111)
* ``nilrt-snac configure`` installs the ``nilrt-snac-conflicts`` package again, which keeps opkg from installing packages that SNAC forbids. The new ``conflicts`` module installs it, and can be disabled in ``/etc/snac/snac.conf``. If opkg can't install it, ``configure`` fails with an error that points to the opkg output, and says to remove any installed packages that opkg reports it conflicts with. ``nilrt-snac verify`` now fails if ``nilrt-snac-conflicts`` is not installed. (#111)
* ``make install`` no longer fails in the source tarball that ``make dist`` builds, and installs the same files as from a git checkout. It no longer installs the unit tests, which run from the source tree. (#111)
* ``nilrt-snac`` now ignores inline ``#`` comments in ``/etc/snac/snac.conf``. Previously, uncommenting a module line from ``snac.conf.example``, as its header says to, made ``configure`` and ``verify`` fail with an invalid-value error. (#111)
* ``nilrt-snac configure`` now adds ``action_mail_acct`` to ``/etc/audit/auditd.conf`` if the file has no such line, and updates the recipient in an existing ``/etc/audit/audit_email_alert.pl``, keeping its SMTP settings. Previously, the address was not written in either case, so ``verify`` failed, or alerts kept going to the old address. (#111)
* ``nilrt-snac verify`` now checks that files are owned by ``root`` by looking up the owner's user name. Previously it looked the UID up as a group ID, and crashed with a ``KeyError`` when a file was owned by a UID that no group has. (#111)


### Security

* ``nilrt-snac verify`` now fails if an always-on NI service (``ni-service-locator``, ``ni-mxs``, ``ni-logos-xt``, ``http``, ``https`` or ``mdns``) is enabled in the ``public`` zone. Installing or upgrading ``ni-firewalld-servicedefs`` reopens them there, which exposes them on the plain network. Run ``nilrt-snac configure`` again to close them. (#95)
* ``nilrt-snac configure`` doesn't write the contents of ``/etc/audit/audit_email_alert.pl``, which can contain the SMTP password, to the console or to the ``/var/log/nilrt-snac`` log, even with ``-v``. (#111)
* With ``-v``, ``nilrt-snac configure`` no longer writes the WireGuard private key to the console or to the ``/var/log/nilrt-snac`` log, which the ``adm`` group can read. It logged the contents of ``/etc/wireguard/wglv0.privatekey``, and of ``/etc/wireguard/wglv0.conf``, which can set ``PrivateKey`` inline. Targets configured with ``-v`` by an earlier version, from 3.1.0 on, keep the key in their ``configure`` logs: replace their ``wglv0`` key pair, and remove those logs or restrict access to them. (#119)


## [3.2.0] - 2026-09-24

Release corresponding to the LV 2026Q4 / NILRT 11.7 release.

Includes github changes through PR #88.


### Changed

* ``nilrt-snac`` will no longer check to see if the ``iptables`` kernel module is loaded, as a condition of configuring the system. (#88)


## [3.1.1] - 2026-03-27

Release corresponding to the LV 2026Q2 / NILRT 11.5 release.

Includes github changes through PR #87.


### Added

* Added more helpful failure messages when common OS issues occur during file operations. (#86)


### Changed

* The nilrt-snac tool will now attempt to create an execution log, to help mitigate timestamp collisions in the file name. (#86)
* Syslog will now switch to the uid/gid of ``root:adm`` when performing log operations. This also fixes a warning about insecure log directory permissions issued during boot. (#87)


### Fixed

* Fixed a duplicate quote issue in some SNAC configuration settings which caused ``nirtcfg`` errors when parsing the ``ni-rt.ini`` file. (#85)


## [3.1.0] - 2025-12-11

Release corresponding to the LV 2026Q1 / NILRT 11.4 release.

Includes github changes through PR #84.


### Added

* Individual configuration steps can now be disabled/skipped via the `/etc/snac/snac.conf` file. (#74)
* A default configuration file is now installed to `$(docdir)/nilrt-snac/snac.conf.example`. (#76)
* Added `ClamAV` antivirus verification support. (#77)
	* When ClamAV packages are installed, `nilrt-snac verify` validates configuration files (`clamd.conf`, `freshclam.conf`) and virus signature databases (`.cvd`, `.cld` files)
* Output from tool execution is now logged to `/var/log/nilrt-snac`. (#78)
	* Log output can be suppressed by passing `--no-log` to the tool.
	* Logging is normally suppressed for the `verify` command, but can be enabled by passing the `--log` argument.


### Changed

* The 'extras' package feed is no longer removed when applying the SNAC configuration, as it is fully supported by NI. (#73)
* Clarified informational messages about the removal of the WIFI module. No functional changes. (#73)


## [3.0.0] - 2025-09-18

Release corresponding to the LV 2025Q4 / NILRT 11.3 release.

### Added
* When `usbguard` is installed to the NILRT system, `nilrt-snac verify` will now verify that it is enabled and has a valid configuration. (#68)

### Changed
* ni-logos-xt outbound traffic is now permitted on the firewall's 'work' zone. (#66)


## [2.1.0] - 2025-06-12

Release corresponding to the LV 2025Q3 / NILRT 11.2 release.

### Changed
* Syslog outbound traffic is now permitted on the firewall's 'work' zone. (#64)

### Fixed
* Fixed a bug in the auditd configuration where the service's initscript would not be registered with update-rc.d. (#63)
* Fixed a bug in the auditd configuration that would cause an internal python error when trying to verify a system where the `auditd.conf` file does not exist. (#65)


## [2.0.0] - 2025-03-21

Release corresponding to the LV 2025Q2 / NILRT 11.1 release.

### Added
* Install and configure `auditd` in order to log system activites.
* Install and configure `syslog-ng` in order to log system activites.
* Added service definitons for SNAC-supported NI services to the firewalld configuration. (#50)
* Added a `nilrt-snac verify` task for `ni-labview-realtime`. (#53)
* Auditd is now installed and configured by `nilrt-snac configure`. (#57)
* syslog-ng is now configured by `nilrt-snac configure`. (#59)

### Changed
* Restricted write access to system logs in `/var/log` to System Maintainers (root) and Auditors via the `adm` group.
* Restricted write access to `auditd.conf` to System Maintainers and Admins via the `sudo` group.
* NTP traffic is now permitted on the public network, by default. (#50)
* niroco traffic is now permitted on the work firewall zone. (#52)

### Fixed
* Corrected the `verify` operation to ensure it accurately detects configuration changes.
* Corrected the opkg config file permissions so that unprivileged users can perform read-only opkg operations. (#55)
* Fixed a bug in the `verify` operation that could cause it to return a sucess, if config values have been changed to super-strings of their current value. (#61)


## [1.0.0] - 2024-12-16

Release corresponding to the NILRT 11.0 (2025Q1) distribution release.


### Added
* Added a `verify` operation to non-destructively check that the system is still SNAC-compliant. (#15)
* Added a system test fixture that sets up a wireguard tunnel between a Windows host and a SNAC device (#41).


### Changed
* The dedicated wireguard interface is now called `wglv0` (#6).
* Most of the project's logic has been reimplemented as a python module (#15).
* Many changes to the `nilrt-snac configure` actions.
	* Disable WIFI interfaces. (#2, #13)
	* Install a `nilrt-snac-conflicts` meta-package, so that the tool can forbid re-installation of non-compliant packages. (#5)
	* Install `wireguard-tools` configuration files for `wglv0`, so it can persist between reboots (#6).
	* Install `libpwquality` and enable password quality checks. (#11, #25, #30)
	* Configure `sudo`. (#19)
	* Remove `packagegroup-ni-graphical` in addition to `packagegroup-core-x11` and `packagegroup-ni-xfce` (#44).
	* Install `wireguard-tools` from the NI IPK feed (#36, #39).
	* Install and configure `tmux` as the shell, including adding a 15 minute inactivity lock (#17)
	* Install `firewalld` with explicit control over both inbound and outbound traffic. (#29, #50)
		* `firewalld` is configured to permit selected NI service traffic over wireguard. (#50)
	* Create a valid `opasswd` file. (#35)
	* Install the `ni-sysapi-cli` package, to enable sysapi communications (#43).
	* Disable the graphical UI and console output (#45).


## [0.1.1] - 2024-08-19

Release corresponding to the SNAC v0.1 beta release.


### Added

* The `configure` operation now installs a `nilrt-snac-conflicts` meta-package, so that the tool can forbid re-installation of non-compliant packages. (#5)


### Changed

* The dedicated wireguard interface is now called `wglv0` (#6).
* The `configure` operation now installs `wireguard-tools` configuration files for `wglv0`, so it can persist between reboots (#6).



## [0.1.0] - 2024-07-23

Initial draft implementation.


[Unreleased]: https://github.com/ni/nilrt-snac/tree/master
[v4.0.0]: https://github.com/ni/nilrt-snac/releases/tag/v4.0.0
[3.2.0]: https://github.com/ni/nilrt-snac/releases/tag/v3.2.0
[3.1.1]: https://github.com/ni/nilrt-snac/releases/tag/v3.1.1
[3.1.0]: https://github.com/ni/nilrt-snac/releases/tag/v3.1.0
[3.0.0]: https://github.com/ni/nilrt-snac/releases/tag/v3.0.0
[2.1.0]: https://github.com/ni/nilrt-snac/releases/tag/v2.1.0
[2.0.0]: https://github.com/ni/nilrt-snac/releases/tag/v2.0.0
[1.0.0]: https://github.com/ni/nilrt-snac/releases/tag/v1.0.0
[0.1.1]: https://github.com/ni/nilrt-snac/releases/tag/v0.1.1
[0.1.0]: https://github.com/ni/nilrt-snac/releases/tag/v0.1.0
