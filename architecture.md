# Ransomware Simulator (Safe): System Architecture

## 1. High-Level Architecture Overview
The **Ransomware Simulator (Safe)** is an educational command-line utility built in Python. It simulates the core lifecycle of cryptographic ransomware (encryption, ransom note generation, and decryption). To ensure the tool remains strictly educational and harmless to host systems, it incorporates a mandatory safety sandbox, preventing execution against critical OS directories and requiring explicit user authorization before any cryptographic operations.

## 2. Core Components

### A. Safety Sandbox & Ingestion Module
- **Responsibility**: Parse user commands, validate the target directory, and enforce safety guardrails.
- **Mechanism**:
  - `argparse` for CLI flags (`--encrypt`, `--decrypt`, `--directory`, `--key`).
  - **Path Blacklist**: Rejects any execution targeting root drives (`C:\`, `/`), system folders (`/etc`, `C:\Windows`), or user profiles (`C:\Users\Username`).
  - **Interactive Warning**: Presents a stark, color-coded warning prompting the user for a `y/N` confirmation to prevent accidental triggering.

### B. Cryptographic Engine (AES-256-GCM)
- **Responsibility**: Encrypt and decrypt file contents securely.
- **Mechanism**:
  - Utilizes `pycryptodome` for AES-256-GCM encryption.
  - Derives the 32-byte encryption key from the user-provided password using PBKDF2 (100,000 iterations).
  - Prepends cryptographic metadata (Salt, Nonce, MAC tag) to the output ciphertext.
  - Safely chunks large files during I/O to maintain a low memory footprint.

### C. File Operations & Traversal Engine
- **Responsibility**: Discover target files and orchestrate the renaming process.
- **Mechanism (Encrypt)**:
  - Recursively walks the target directory (`os.walk`).
  - Reads the original file, passes data to the Cryptographic Engine, writes the ciphertext to `filename.ext.locked`.
  - Securely deletes the original plaintext file.
- **Mechanism (Decrypt)**:
  - Scans for files ending in `.locked`.
  - Reads ciphertext, passes data and metadata to Cryptographic Engine, writes restored plaintext to the original `filename.ext`.
  - Deletes the `.locked` file.

### D. Ransom Note Generator
- **Responsibility**: Drop a simulated ransom note to mimic threat actor behavior.
- **Mechanism**:
  - Creates a `RANSOM_NOTE.txt` in the root of the targeted directory detailing simulated instructions for decryption.

### E. Telemetry & User Interface
- **Responsibility**: Provide real-time feedback during the encryption/decryption sequence.
- **Mechanism**:
  - Employs the `rich` library to render progress bars, success/failure counts, and visual dashboards indicating the progress of the ransomware simulation.

## 3. Data Flow
1. **Encryption**: `[Plaintext File] -> [AES-256-GCM] -> [.locked File] -> [Delete Original] -> [Drop Ransom Note]`
2. **Decryption**: `[.locked File] -> [AES-256-GCM] -> [Plaintext File] -> [Delete .locked]`
