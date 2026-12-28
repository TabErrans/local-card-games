"""Create a persistent local APK signing key once. Never print its password."""
import os
from pathlib import Path
import shutil
import subprocess

directory = Path(__file__).resolve().parent / '.signing'
directory.mkdir(mode=0o700, exist_ok=True)
key = directory / 'release.jks'
settings = directory / 'signing.properties'
password = os.environ.get("CARDS_SIGN_PASSWORD")
if key.exists():
    if not password and not settings.exists():
        raise SystemExit('Set CARDS_SIGN_PASSWORD for the existing key.')
else:
    keytool = shutil.which('keytool')
    if not keytool and os.environ.get('JAVA_HOME'):
        candidate = Path(os.environ['JAVA_HOME']) / 'bin' / ('keytool.exe' if os.name == 'nt' else 'keytool')
        if candidate.is_file():
            keytool = str(candidate)
    if not keytool:
        raise SystemExit('JDK keytool not found. Set JAVA_HOME or add the JDK bin directory to PATH.')
    if settings.exists():
        raise SystemExit('Restore the original keystore before building.')
    if not password or len(password) < 16:
        raise SystemExit('Set CARDS_SIGN_PASSWORD to a strong password of at least 16 characters.')
    subprocess.run([
        keytool, '-genkeypair', '-keystore', str(key),
        '-storepass:env', 'CARDS_SIGN_PASSWORD', '-keypass:env', 'CARDS_SIGN_PASSWORD',
        '-alias', 'local-cards', '-keyalg', 'RSA', '-keysize', '3072',
        '-validity', '10000', '-dname', 'CN=Local Cards', '-storetype', 'PKCS12',
    ], check=True)
    os.chmod(key, 0o600)
print('Local signing key ready.')
