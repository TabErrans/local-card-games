# Security

Use the [latest release](https://github.com/TabErrans/local-card-games/releases/latest) for fixes.
Compare the SHA-256 digest of your download with its entry in SHA256SUMS.txt.
The VirusTotal badges link to reports for individual release files. Scans can miss threats.

## Report privately

[Open a private security report](https://github.com/TabErrans/local-card-games/security/advisories/new)
for suspected vulnerabilities, including unsafe history imports, installer problems
that could compromise a device, or unexpected exposure of saved games.

Include your game version, operating system, affected feature, observed impact
and the smallest example that reproduces the problem. Use synthetic data where
possible. Remove personal details, credentials, signing keys and real match histories.
Keep sensitive details out of public issues and discussions.

Maintainers can use the private advisory to discuss reproduction, coordinate
a fix and agree on disclosure with the reporter. For ordinary gameplay bugs,
[open an issue](https://github.com/TabErrans/local-card-games/issues/new/choose).

## Verify the official Android app

Get the APK from [TabErrans releases](https://github.com/TabErrans/local-card-games/releases).
For a first install, use Android SDK Build Tools on your computer. Replace the filename for later versions.

```sh
apksigner verify --print-certs Cartas-locales-0.5.2.1.apk
```

Check that verification succeeds and the **signer certificate SHA-256 digest** matches
the official 0.5.2.1 signing identity below. The APK file checksum changes with each build.

```text
44d4603c285ef979e781c24dc506c50deed7cfab5bf4186839beaace8772bced
```

Anyone can build a copy with a different key. If the certificate differs, stop and check
the official release page. Never uninstall your existing game to work around an update
signature error. You could lose local games or install an unrelated build.
[Android signing documentation](https://developer.android.com/studio/publish/app-signing)
