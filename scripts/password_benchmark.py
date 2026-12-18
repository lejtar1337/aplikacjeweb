"""Porównanie kosztu haszowania SHA-256 i Argon2id."""

import hashlib
import time

from argon2 import PasswordHasher


PASSWORD = "dlugie haslo do taskboard"
ROUNDS = 100_000


def measure(label: str, function) -> None:
    started = time.perf_counter()
    for _ in range(ROUNDS):
        function()
    elapsed = time.perf_counter() - started
    print(f"{label}: {ROUNDS / elapsed:.1f} operacji/s")


sha256 = lambda: hashlib.sha256(PASSWORD.encode()).hexdigest()
argon2 = PasswordHasher()

measure("SHA-256", sha256)

started = time.perf_counter()
for _ in range(5):
    argon2.hash(PASSWORD)
argon2_elapsed = time.perf_counter() - started
print(f"Argon2id: {5 / argon2_elapsed:.1f} haszy/s")
