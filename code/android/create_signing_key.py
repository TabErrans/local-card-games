"""Create a persistent local APK signing key once. Never print its password."""
import os
from pathlib import Path
import secrets
import shutil
import subprocess

directory = Path(__file__).resolve().parent / '.signing'
directory.mkdir(mode=0o700, exist_ok=True)
key = directory / 'release.jks'
settings = directory / 'signing.properties'
if key.exists():
    if not settings.exists():
        raise SystemExit('Existing key has no password file; restore it before building.')
else:
    keytool = shutil.which('keytool')
    if not keytool and os.environ.get('JAVA_HOME'):
        candidate = Path(os.environ['JAVA_HOME']) / 'bin' / ('keytool.exe' if os.name == 'nt' else 'keytool')
        if candidate.is_file():
            keytool = str(candidate)
    if not keytool:
        raise SystemExit('JDK keytool not found. Set JAVA_HOME or add the JDK bin directory to PATH.')
    password = secrets.token_hex(32)
    with settings.open('x') as out:
        os.chmod(settings, 0o600)
        out.write('password=' + password + '\n')
    env = dict(os.environ, CARDS_SIGN_PASSWORD=password)
    subprocess.run([
        keytool, '-genkeypair', '-keystore', str(key),
        '-storepass:env', 'CARDS_SIGN_PASSWORD', '-keypass:env', 'CARDS_SIGN_PASSWORD',
        '-alias', 'local-cards', '-keyalg', 'RSA', '-keysize', '3072',
        '-validity', '10000', '-dname', 'CN=Local Cards', '-storetype', 'PKCS12',
    ], env=env, check=True)
    os.chmod(key, 0o600)
print('Local signing key ready.')
