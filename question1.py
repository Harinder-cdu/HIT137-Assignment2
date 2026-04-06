import sys

def encrypt_char(ch, shift1, shift2):
    if 'a' <= ch <= 'z':
        shift = (shift1 * shift2) % 26
        return chr((ord(ch) - ord('a') + shift) % 26 + ord('a'))
    elif 'A' <= ch <= 'Z':
        shift = (shift1 + shift2) % 26
        return chr((ord(ch) - ord('A') - shift) % 26 + ord('A'))
    else:
        return ch

def decrypt_char(ch, shift1, shift2):
    if 'a' <= ch <= 'z':
        shift = (shift1 * shift2) % 26
        return chr((ord(ch) - ord('a') - shift) % 26 + ord('a'))
    elif 'A' <= ch <= 'Z':
        shift = (shift1 + shift2) % 26
        return chr((ord(ch) - ord('A') + shift) % 26 + ord('A'))
    else:
        return ch

def encrypt_file(in_path, out_path, shift1, shift2):
    with open(in_path, 'r', encoding='utf-8') as f:
        text = f.read()
    encrypted = ''.join(encrypt_char(ch, shift1, shift2) for ch in text)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(encrypted)

def decrypt_file(in_path, out_path, shift1, shift2):
    with open(in_path, 'r', encoding='utf-8') as f:
        text = f.read()
    decrypted = ''.join(decrypt_char(ch, shift1, shift2) for ch in text)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(decrypted)

def verify(orig_path, decr_path):
    with open(orig_path, 'r', encoding='utf-8') as f1, \
         open(decr_path, 'r', encoding='utf-8') as f2:
        if f1.read() == f2.read():
            print("Verification: SUCCESS")
        else:
            print("Verification: FAILURE")
            sys.exit(1)

def main():
    print("=== Reversible Encryption/Decryption ===")
    shift1 = int(input("Enter shift1: "))
    shift2 = int(input("Enter shift2: "))
    encrypt_file("raw_text.txt", "encrypted_text.txt", shift1, shift2)
    decrypt_file("encrypted_text.txt", "decrypted_text.txt", shift1, shift2)
    verify("raw_text.txt", "decrypted_text.txt")

if __name__ == "__main__":
    main()