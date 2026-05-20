"""Tests des primitives cryptographiques."""
import os
import pytest
from app.services.crypto import encrypt_document, decrypt_document, sha256_file
from app.core.security import sha256_hash, compute_act_integrity_hash


def test_encrypt_decrypt_roundtrip():
    plaintext = b"Document confidentiel de test Signacte"
    ciphertext, iv_hex, tag_hex = encrypt_document(plaintext)

    assert ciphertext != plaintext
    assert len(iv_hex) == 24   # 12 bytes hex
    assert len(tag_hex) == 32  # 16 bytes hex

    recovered = decrypt_document(ciphertext, iv_hex, tag_hex)
    assert recovered == plaintext


def test_encrypt_produces_different_ciphertexts():
    plaintext = b"Meme contenu"
    ct1, iv1, _ = encrypt_document(plaintext)
    ct2, iv2, _ = encrypt_document(plaintext)
    # IV aléatoire → ciphertexts différents
    assert iv1 != iv2
    assert ct1 != ct2


def test_tampered_ciphertext_raises():
    plaintext = b"Contenu authentique"
    ciphertext, iv_hex, tag_hex = encrypt_document(plaintext)

    # Altération d'un byte du ciphertext
    tampered = bytearray(ciphertext)
    tampered[0] ^= 0xFF
    with pytest.raises(Exception):
        decrypt_document(bytes(tampered), iv_hex, tag_hex)


def test_sha256_file_consistency():
    data = b"fichier test signacte"
    h1 = sha256_file(data)
    h2 = sha256_file(data)
    assert h1 == h2
    assert len(h1) == 64


def test_integrity_hash_deterministic():
    h1 = compute_act_integrity_hash("SIG-20240101-ABCD", ["abc123", "def456"])
    h2 = compute_act_integrity_hash("SIG-20240101-ABCD", ["abc123", "def456"])
    assert h1 == h2


def test_integrity_hash_order_independent():
    h1 = compute_act_integrity_hash("SIG-REF", ["aaa", "bbb"])
    h2 = compute_act_integrity_hash("SIG-REF", ["bbb", "aaa"])
    # Les hashes sont triés donc l'ordre ne compte pas
    assert h1 == h2


def test_integrity_hash_changes_with_content():
    h1 = compute_act_integrity_hash("SIG-REF", ["aaa"])
    h2 = compute_act_integrity_hash("SIG-REF", ["bbb"])
    assert h1 != h2
