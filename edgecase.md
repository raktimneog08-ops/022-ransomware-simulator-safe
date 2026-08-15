# Ransomware Simulator (Safe): Edge Cases & Resilience

This document outlines potential failure modes, operational limitations, and edge cases the Simulator must handle gracefully to ensure safety and data integrity.

## 1. Safety & Sandboxing Edge Cases

### A. Targeting Critical Directories
- **Scenario**: The user inadvertently runs the encryption command against `C:\`, `C:\Windows`, or their entire user profile.
- **Impact**: Operating system corruption, unrecoverable data loss, and severe system instability.
- **Mitigation**: The tool must strictly enforce a hardcoded blacklist. If the target directory matches or is a parent/child of a blacklisted path, the tool must immediately abort with a fatal error.

## 2. Cryptographic & Data Integrity Edge Cases

### A. Incorrect Decryption Key
- **Scenario**: The user attempts to decrypt a `.locked` file using an incorrect password.
- **Impact**: The AES-GCM decryption will fail the MAC (Message Authentication Code) tag verification, raising a `ValueError`.
- **Mitigation**: Catch decryption exceptions. Log the failure, leave the `.locked` file intact, and ensure the tool does not generate corrupted plaintext files.

### B. Double Encryption
- **Scenario**: The user runs the encryption routine twice on the same directory.
- **Impact**: The tool attempts to encrypt already encrypted `.locked` files, creating `.locked.locked` files, which complicates the decryption chain.
- **Mitigation**: The encryption traversal loop must explicitly skip files that already possess the `.locked` extension.

### C. Incomplete Encryption / Process Interruption
- **Scenario**: The user forcefully terminates the tool (Ctrl+C) mid-encryption, or the tool crashes due to file permission errors.
- **Impact**: The directory is left in an inconsistent state (some files encrypted, some original files partially deleted).
- **Mitigation**: 
  - Ensure the `.locked` file is completely written and flushed to disk *before* attempting to delete the original plaintext file. 
  - Catch `PermissionError` and `KeyboardInterrupt` to log exactly which file the process stopped on.

## 3. Resource & Memory Edge Cases

### A. Extremely Large Files
- **Scenario**: The target directory contains multi-gigabyte files.
- **Impact**: Reading the entire file into memory with `f.read()` triggers a `MemoryError` and kills the process.
- **Mitigation**: Implement file chunking. Read, encrypt, and write the file in fixed-size blocks (e.g., 64 KB chunks) to keep memory footprint minimal and constant regardless of file size.
