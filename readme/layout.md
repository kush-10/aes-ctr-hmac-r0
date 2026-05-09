# Layout

This repository is a standalone extraction of the AES-CTR+HMAC benchmark target.

```text
aes-ctr-hmac-r0/
  aesencryption/
  host/
  methods/
    guest/
  scripts/
  artifacts/
```

## Code Areas

- `aesencryption`: `no_std` AES-192 CTR helpers and HMAC-SHA256-192 tag helpers.
- `host`: prepares fixed benchmark inputs, runs the RISC Zero guest, verifies the
  receipt, checks ciphertext and tag outputs, and emits human or JSON output.
- `methods`: RISC Zero method build wrapper.
- `methods/guest`: guest program that performs encrypt-then-MAC and commits the
  ciphertext plus truncated tag.
- `scripts/report_benchmark.py`: standalone report benchmark runner.

## Execution Flow

1. The host prepares plaintext, encryption key, MAC key, IV, and AAD.
2. The guest encrypts with AES-192 CTR.
3. The guest computes an HMAC-SHA256 tag truncated to 192 bits.
4. The guest commits ciphertext and tag to the journal.
5. The host verifies the receipt and compares the journal against expected output.
