# Ransomware Simulator (Safe): Phase-Wise Implementation Plan

This implementation plan outlines the incremental construction of the Ransomware Simulator.

## Phase 1: Environment Setup & Safety Sandboxing
**Goal:** Establish CLI parsing and strictly enforce safety boundaries.
- **Tasks:**
  - Setup CLI parsing (`argparse`) for `--encrypt`, `--decrypt`, `-d` (directory), and `-k` (key).
  - Implement the `is_safe_directory()` function to reject root drives (`C:\`, `/`) and system paths (`/etc`, `/Windows`, `User Profiles`).
  - Implement the interactive `y/N` safety prompt before proceeding with any action.

## Phase 2: Cryptographic Engine (AES-GCM)
**Goal:** Implement memory-efficient file encryption and decryption.
- **Tasks:**
  - Implement PBKDF2 key derivation using the user's password.
  - Implement `encrypt_file()` utilizing `hashlib` and `pycryptodome` (AES-256-GCM).
    - Read files in 64KB chunks.
    - Write Salt, Nonce, MAC, and Ciphertext sequentially to the new file.
  - Implement `decrypt_file()`.
    - Extract Salt, Nonce, and MAC.
    - Decrypt Ciphertext in chunks and verify the MAC to ensure data integrity.

## Phase 3: Directory Traversal & Orchestration
**Goal:** Traverse the target directory and process files at scale.
- **Tasks:**
  - Implement the encryption loop: Walk directory, skip `.locked` files, encrypt, and securely delete originals.
  - Implement the decryption loop: Walk directory, target only `.locked` files, decrypt, and securely delete the `.locked` versions.
  - Handle `PermissionError` seamlessly to avoid process crashes.

## Phase 4: Ransom Note Generation
**Goal:** Simulate threat actor extortion tactics.
- **Tasks:**
  - Draft a standard educational ransom note (`RANSOM_NOTE.txt`).
  - Automatically write this note to the root of the targeted directory upon successful encryption.
  - Automatically remove this note upon successful decryption.

## Phase 5: Telemetry & Polish
**Goal:** Add visual feedback and report generation.
- **Tasks:**
  - Integrate `rich` for colored progress bars tracking file encryption/decryption progress.
  - Display success/failure counts at the end of the operation.
  - Write `requirements.txt` (`rich`, `pycryptodome`).
  - Write comprehensive `README.md` emphasizing the educational intent.
