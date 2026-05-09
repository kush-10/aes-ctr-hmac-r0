# Security Notes

This repository is a benchmark target, not a production encryption package.

The benchmark uses fixed test material so that runs are repeatable and outputs
can be compared across trials. Production use would require fresh IVs/nonces,
independent encryption and MAC keys, and a protocol-level identity layer where
sender identity matters.

The construction measured here is encrypt-then-MAC:

- AES-192 CTR encrypts the plaintext.
- HMAC-SHA256 authenticates AAD, IV, and ciphertext.
- The tag is truncated to 192 bits for the benchmark target.

See `SECURITY_GAME.txt` for the benchmark security-game framing.
