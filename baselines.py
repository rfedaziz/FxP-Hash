"""
Baselines and controls for the FxP-Hash evaluation.

- sha256_py, md5_py : pure-Python implementations (same-language throughput baselines),
                      verified against hashlib in self_test().
- linear_hash128    : deliberately LINEAR 128-bit control (four CRC-32 lanes). Its output
                      difference is a fixed linear function of the input difference, so any
                      working ML pipeline must predict it perfectly (positive control).
- md5_128, sha256_128 : hashlib digests truncated to 128 bits (negative controls).
"""
import hashlib
import struct
import zlib

M32 = 0xFFFFFFFF

# ---------------------------------------------------------------- SHA-256 (pure Python)
_K256 = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2]
_H256 = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19]


def _rotr(x, n):
    return ((x >> n) | (x << (32 - n))) & M32


def _md_pad(msg: bytes, little: bool) -> bytes:
    ml = len(msg) * 8
    p = bytearray(msg) + b"\x80"
    while len(p) % 64 != 56:
        p.append(0)
    p += struct.pack("<Q" if little else ">Q", ml)
    return bytes(p)


def sha256_py(msg: bytes) -> bytes:
    h = list(_H256)
    p = _md_pad(msg, little=False)
    for off in range(0, len(p), 64):
        w = list(struct.unpack(">16I", p[off:off + 64]))
        for t in range(16, 64):
            s0 = _rotr(w[t - 15], 7) ^ _rotr(w[t - 15], 18) ^ (w[t - 15] >> 3)
            s1 = _rotr(w[t - 2], 17) ^ _rotr(w[t - 2], 19) ^ (w[t - 2] >> 10)
            w.append((w[t - 16] + s0 + w[t - 7] + s1) & M32)
        a, b, c, d, e, f, g, hh = h
        for t in range(64):
            S1 = _rotr(e, 6) ^ _rotr(e, 11) ^ _rotr(e, 25)
            ch = (e & f) ^ (~e & g)
            t1 = (hh + S1 + ch + _K256[t] + w[t]) & M32
            S0 = _rotr(a, 2) ^ _rotr(a, 13) ^ _rotr(a, 22)
            maj = (a & b) ^ (a & c) ^ (b & c)
            t2 = (S0 + maj) & M32
            hh, g, f, e, d, c, b, a = g, f, e, (d + t1) & M32, c, b, a, (t1 + t2) & M32
        h = [(x + y) & M32 for x, y in zip(h, [a, b, c, d, e, f, g, hh])]
    return struct.pack(">8I", *h)


# ---------------------------------------------------------------- MD5 (pure Python)
_S = [7, 12, 17, 22] * 4 + [5, 9, 14, 20] * 4 + [4, 11, 16, 23] * 4 + [6, 10, 15, 21] * 4
_KMD5 = [int(abs(__import__("math").sin(i + 1)) * 2 ** 32) & M32 for i in range(64)]


def _rotl32(x, n):
    return ((x << n) | (x >> (32 - n))) & M32


def md5_py(msg: bytes) -> bytes:
    a0, b0, c0, d0 = 0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476
    p = _md_pad(msg, little=True)
    for off in range(0, len(p), 64):
        m = struct.unpack("<16I", p[off:off + 64])
        a, b, c, d = a0, b0, c0, d0
        for i in range(64):
            if i < 16:
                f, g = (b & c) | (~b & d), i
            elif i < 32:
                f, g = (d & b) | (~d & c), (5 * i + 1) % 16
            elif i < 48:
                f, g = b ^ c ^ d, (3 * i + 5) % 16
            else:
                f, g = c ^ (b | (~d & M32)), (7 * i) % 16
            f = (f + a + _KMD5[i] + m[g]) & M32
            a, d, c = d, c, b
            b = (b + _rotl32(f, _S[i])) & M32
        a0, b0, c0, d0 = [(x + y) & M32 for x, y in zip((a0, b0, c0, d0), (a, b, c, d))]
    return struct.pack("<4I", a0, b0, c0, d0)


# ---------------------------------------------------------------- controls
def linear_hash128(msg: bytes) -> bytes:
    """Linear (affine over GF(2)) 128-bit control: four CRC-32 lanes with distinct seeds."""
    return b"".join(struct.pack(">I", zlib.crc32(msg, seed) & M32)
                    for seed in (0x00000000, 0x9E3779B9, 0x7F4A7C15, 0x85EBCA6B))


def md5_128(msg: bytes) -> bytes:
    return hashlib.md5(msg).digest()


def sha256_128(msg: bytes) -> bytes:
    return hashlib.sha256(msg).digest()[:16]


def self_test():
    for m in (b"", b"abc", b"a" * 55, b"a" * 56, b"a" * 1000):
        assert sha256_py(m) == hashlib.sha256(m).digest(), "sha256_py mismatch"
        assert md5_py(m) == hashlib.md5(m).digest(), "md5_py mismatch"
    return True


if __name__ == "__main__":
    print("pure-Python SHA-256 / MD5 match hashlib:", self_test())
