import string

BASE62_ALPHABET = string.digits + string.ascii_lowercase + string.ascii_uppercase

def encode_base62(num: int) -> str:
    if num == 0:
        return BASE62_ALPHABET[0]
    
    encoded = []
    while num > 0:
        num, remainder = divmod(num, 62)
        encoded.append(BASE62_ALPHABET[remainder])
    
    return ''.join(reversed(encoded))

def decode_base62(base62_str: str) -> int:
    """Decodes a base62 string back to an integer."""
    base = len(BASE62_ALPHABET)
    num = 0
    
    for char in base62_str:
        num = num * base + BASE62_ALPHABET.index(char)
    
    return num