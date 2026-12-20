# -*- coding: utf-8 -*-

"""
===============================================================================
Custom Encryption/Decryption Module (seckey.py)
===============================================================================
INSTRUCTIONS:
1. This template file ('seckey_example.py') is tracked by Git.
2. The actual implementation file ('seckey.py') is ignored by Git (.gitignore).
   
If Git is currently tracking your local 'seckey.py' and you want to stop 
tracking your local modifications, run the following command in your terminal:
    
    git rm --cached seckey.py

TARGET FIELDS IN setting.ini (Pre-defined list):
- googleai.seckey
- (You can add more sensitive keys here in the future)
===============================================================================
"""

def encrypt(plain_text: str) -> str:
    """
    Encrypt the plain text string before saving to setting.ini or processing.
    
    Args:
        plain_text (str): The original plain text.
        
    Returns:
        str: The encrypted cipher text.
    """
    # TODO: Implement your custom encryption logic here.
    # Default behavior: Returns the plain text as-is (No encryption).
    return plain_text


def decrypt(cipher_text: str) -> str:
    """
    Decrypt the cipher text read from setting.ini.
    
    Args:
        cipher_text (str): The encrypted text from setting.ini.
        
    Returns:
        str: The decrypted plain text.
    """
    # TODO: Implement your custom decryption logic here.
    # Default behavior: Returns the cipher text as-is (No decryption).
    return cipher_text