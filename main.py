# My subset of SUN XDR followed by RFC 4506

from enum import StrEnum, IntEnum, Enum
import struct
from typing import Any
import pdb
from io import BytesIO
from functools import wraps
import xdrlib

DATA_SIZE_BYTES: int = 4
INT_MIN, INT_MAX = -2**31, 2**31 - 1
UINT_MIN, UINT_MAX = 0, 2**32 - 1
HYPER_MIN, HYPER_MAX = -2**63, 2**63 - 1
UHYPER_MIN, UHYPER_MAX = 0, 2**64 - 1

def pad_length(length: int):
    return (4 - (length % 4)) % 4

def add_padding(data: bytes):
    padding = pad_length(len(data))
    if padding:
        data += b'\x00' * padding
    return data

def strip_padding(data: bytes, original_length: int) -> bytes:
    return data[:original_length]

def xdr_encode_int(value: int) -> bytes:
    if not (INT_MIN <= value < INT_MAX):
        raise OverflowError("Value out of 32-bit signed range")
    return struct.pack(">i", value)

def xdr_encode_uint(value: int) -> bytes:
    if not (UINT_MIN <= value < UINT_MAX):
        raise OverflowError("Value out of 32-bit unsigned range")
    return struct.pack(">i", value)

def xdr_encode_hyint(value: int) -> bytes:
    if not (HYPER_MIN <= value < HYPER_MAX):
        raise OverflowError("Value out of 64-bit signed range")

def xdr_encode_uhyint(value: int) -> bytes:
    if not (UHYPER_MIN <= value < UHYPER_MAX):
        raise OverflowError("Value out of 64-bit unsigned range")

def xdr_decode_int(data: bytes, offset: int = 0) -> tuple[int, int]:
    value: tuple[Any, ...] = struct.unpack_from(">i", data, offset)[0]
    return value, offset + 4

def xdr_encode_enum_value(value: IntEnum):
    return struct.pack(">i", int(value))

def xdr_decode_enum_value(data: bytes, enum_type: type[IntEnum], offset: int = 0):
    value = struct.unpack_from(">i", data, offset)[0]
    return enum_type(value), offset + 4

def xdr_encode_bool(value: bool):
    return struct.pack(">i", value)

def xdr_decode_bool(data: bytes, offset: int = 0):
    value = struct.unpack_from(">i", data, offset)[0]
    return bool(value)

def xdr_encode_float(value: float):
    return struct.pack(">f", value)

def xdr_decode_float(data: bytes, offset: int = 0):
    value = struct.unpack_from(">f", data, offset)[0]
    return value, offset + 4

def xdr_encode_double(value: float):
    return struct.pack(">d", value)

def xdr_encode_quad_double(): # Python supports only 64bit floats, meaning, this 128 bit float 
    raise NotImplementedError # should be implemented manually following IEEE 754

def xdr_encode_opaque(value: bytes, n: int) -> bytes:
    if len(value) > n:
        raise ValueError(f"Opaque data longer than declared size {n}")

    padded = value.ljust(n, b'\x00')

    padded = add_padding(padded)
    return padded

def xdr_decode_opaque(data: bytes, n: int, offset: int = 0) -> tuple[bytes, int]:
    end = offset + n
    value = data[offset:end]

    offset = end + pad_length(n)
    return value, offset

def xdr_encode_var_opaque(data: bytes) -> bytes:
    length = len(data)
    encoded = struct.pack('>I', length) + add_padding(data)
    return encoded

def xdr_decode_var_opaque(encoded: bytes):
    length = struct.unpack('>I', encoded[:4])[0]
    data = encoded[4:4 + length]
    return data

def xdr_encode_string(value: str, max_length: int = (2**32) - 1) -> bytes:
    encoded = value.encode("ascii")
    n = len(encoded)
    
    if n > max_length:
        raise ValueError(f"String too long (max {max_length}, got {n})")
    
    padded = add_padding(encoded)
    return xdr_encode_uint(n) + padded

def xdr_decode_string(data: bytes, offset: int = 0) -> tuple[str, int]:
    length, offset = xdr_decode_uint(data, offset)
    end = offset + length
    if end > len(data):
        raise ValueError("Not enough bytes for string data")
    raw = data[offset:end]
    offset = end
    padding = (4 - (length % 4)) % 4
    offset += padding

    try:
        decoded = raw.decode("ascii")
    except UnicodeDecodeError:
        raise ValueError("XDR string contains non-ASCII characters")

    return decoded, offset

val = xdr_encode_opaque(b'niga2', 5)
print(val)
val = xdr_decode_opaque(val, 5)
print(val)

class XDRDataTypes(StrEnum):
    INT = "int"
    UINT = "uint"
    ENUM = "enum"
    BOOL = "bool"
    HYINT = "hyint" # 64bit int
    FLOAT = "float" # 32
    DOUBLE = "double" # 64
    QUADRO = "quadro" # 128
    OPAQUE = "opaque"
    STRING = "string"
    ARRAY = "array"
    STRUCT = "struct"
    VOID = "void"

def encode_xdr():
    pass

def decode_xdr():
    pass


class Encoder:
    pass


class Decoder:
    pass


class LameXDR:

    def reset(self):
        self.__buffer = BytesIO() # buffer file
    
    def __init__(self, encoder: Any, decoder: Any):
        self.encoder = encoder
        self.decoder = decoder
        self.reset()


if __name__ == '__main__':
    pass