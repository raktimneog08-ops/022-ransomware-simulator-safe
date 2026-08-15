# 022 - Ransomware Simulator (Safe)

An educational, command-line ransomware simulator built in Python. This tool demonstrates the core mechanics of modern ransomware—encrypting files with AES-256-GCM, dropping a ransom note, and subsequently decrypting the data when the "ransom" is met. To ensure completely safe operation, it is equipped with strict path blacklists and interactive safety gates to prevent accidental system corruption. It is part of a 100-project cybersecurity toolkit.

## 🚀 Features
- **AES-256-GCM Encryption**: Secure, chunked encryption that handles massive files without running out of memory.
- **Strict Safety Sandbox**: Hardcoded blacklists prevent the tool from running on `C:\`, `/etc`, Windows system folders, and user root profiles to prevent catastrophic data loss.
- **Ransom Note Generation**: Automatically drops a simulated `RANSOM_NOTE.txt` in the targeted directory during the "infection" phase.
- **Interactive Guardrails**: Employs mandatory `y/N` terminal prompts before initiating any destructive cryptographic operations.
- **Visual Telemetry**: Integrated `rich` progress bars track encryption/decryption loops in real-time.

## ⚙️ Setup & Installation
1. Ensure you have Python 3.10+ installed.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *(Dependencies include `rich` and `pycryptodome`)*

## 🛠️ Usage

### 1. Set Up a Safe Sandbox Directory
First, create a temporary directory and place some dummy files inside it. **Do not use this tool on a directory containing important files.**
```bash
mkdir test_sandbox
echo "Top secret data" > test_sandbox/secret1.txt
echo "Financial records" > test_sandbox/finances.csv
```

### 2. Simulate Infection (Encrypt)
Encrypt the sandbox directory. You will be prompted to confirm the action.
```bash
python ransomware_sim.py --encrypt -d test_sandbox -k "MySecretRansomKey"
```
*Observe that the original files are gone, replaced by `.locked` files, and a `RANSOM_NOTE.txt` has appeared.*

### 3. Simulate Recovery (Decrypt)
Decrypt the sandbox directory using the same password to restore the original files.
```bash
python ransomware_sim.py --decrypt -d test_sandbox -k "MySecretRansomKey"
```

## 📄 Documentation
For more detailed breakdowns of the tool's internals, see the included documentation files:
- [System Architecture](architecture.md)
- [Edge Cases & Resilience](edgecase.md)
- [Phase-Wise Implementation](phase-wise-implementation.md)

## ⚠️ Disclaimer
**WARNING:** This tool performs destructive cryptographic operations. While safety checks are in place, bugs or misconfigurations can result in permanent data loss. This tool was built exclusively for educational purposes, defensive training, and authorized security research. Run it **ONLY** on disposable directories containing test data. The author assumes no responsibility for data loss resulting from the use of this tool.
