import hashlib

from django.contrib.auth.hashers import BasePasswordHasher


# FLAW 2: plain sha256 without salt. Same password gives the same hash
# and sha256 is very fast so it is easy to brute force if the database leaks.
class SHA256Hasher(BasePasswordHasher):
    algorithm = 'sha256'

    def encode(self, password, salt):
        return 'sha256$$' + hashlib.sha256(password.encode()).hexdigest()

    def verify(self, password, encoded):
        return encoded == self.encode(password, '')

    def decode(self, encoded):
        return {'algorithm': 'sha256', 'hash': encoded[8:], 'salt': ''}

    def safe_summary(self, encoded):
        return {'algorithm': 'sha256'}
