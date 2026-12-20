"""Create a persistent local APK signing key once. Never print its password."""
import os
from pathlib import Path
import secrets
import subprocess

directory = Path(__file__).resolve().parent / '.signing'
directory.mkdir(mode=0o700, exist_ok=True)
key = directory / 'release.jks'
settings = directory / 'signing.properties'
if key.exists():
    if not settings.exists():
        raise SystemExit('Existing key has no password file; restore it before building.')
else:
    password = secrets.token_hex(32)
    with settings.open('x') as out:
        os.chmod(settings, 0o600)
        out.write('password=' + password + '\n')
    env = dict(os.environ, CARDS_SIGN_PASSWORD=password)
    subprocess.run([
        '/usr/lib/jvm/java-21-openjdk/bin/keytool', '-genkeypair', '-keystore', str(key),
        '-storepass:env', 'CARDS_SIGN_PASSWORD', '-keypass:env', 'CARDS_SIGN_PASSWORD',
        '-alias', 'local-cards', '-keyalg', 'RSA', '-keysize', '3072',
        '-validity', '10000', '-dname', 'CN=Local Cards', '-storetype', 'PKCS12',
    ], env=env, check=True)
    os.chmod(key, 0o600)
print('Local signing key ready.')
