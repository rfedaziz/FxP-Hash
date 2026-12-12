"""
FxP-Hash v2 - Reference implementation (128-bit, unkeyed).

Changes from v1 (submitted manuscript, IJIES 20267088):
  1. Message schedule: all 32 sub-words are injected in rounds 0-3, then re-injected
     in rounds 4-7 under the bijection sigma(w) = (5w + 3) mod 32. In v1, words
     W24..W31 first entered at rounds 5-6, which left the last bytes of every final
     block under-diffused (35% avalanche, ML-distinguishable at R = 8).
  2. Rounds: R = 12 (was 8). The ML benchmark distinguishes up to 6 rounds,
     so 12 rounds give a 2x security margin against this attack class.
  3. Key schedule: the 16-bit fixed-point tent map of Teh et al. is kept, but each
     iteration is perturbed by a Weyl sequence c_n = (n * 0x9E37) mod 2^16.
     The unperturbed 16-bit map collapses to cycles of length <= 15 (fixed points
     0, 1, 43689); the perturbation is the standard remedy for this dynamical
     degradation and yields 64 distinct subkeys.

Legacy v1 behaviour (fxp_hash(m, rounds=8, schedule="v1", perturb=False)) is kept for the
ablation / before-after experiments only.
"""
import struct

MASK_16 = 0xFFFF
MU_FXP = 65532          # mu = 65532 / 2^15 = 1.9998779296875
WEYL = 0x9E37           # odd constant, floor(2^16 / golden ratio)
SEED = 0x9E37
WARMUP = 16
ALPHA = [3 if i % 2 == 0 else 7 for i in range(8)]   # rotation amounts
DEFAULT_ROUNDS = 12    # v2: 12 rounds (ML distinguishes up to 6; 2x margin)
IV_128 = [0x6A09, 0xBB67, 0x3C6E, 0xA54F, 0x510E, 0x9B05, 0x1F83, 0x5BE0]


def rotl16(val: int, shift: int) -> int:
    """16-bit circular left rotation."""
    shift &= 15
    val &= MASK_16
    return ((val << shift) | (val >> (16 - shift))) & MASK_16


def tent_fxp(x: int) -> int:
    """One step of the 16-bit fixed-point tent map, Eq. (1)."""
    if x < 32768:
        return (MU_FXP * x) >> 15
    return (MU_FXP * (MASK_16 - x)) >> 15


def generate_tent_subkeys(rounds: int = DEFAULT_ROUNDS, seed: int = SEED, perturb: bool = True) -> list[list[int]]:
    """
    Subkey matrix K[r][i] (rounds x 8) from the perturbed fixed-point tent map:
        x_{n+1} = T(x_n) XOR c_{n+1},   c_n = (n * WEYL) mod 2^16
    The first WARMUP outputs are discarded. With perturb=False the plain map is used
    (v1 behaviour: only 15 distinct subkeys).
    """
    x = seed & MASK_16
    n = 0
    out = []
    while len(out) < rounds * 8:
        x = tent_fxp(x)
        n += 1
        if perturb:
            x ^= (n * WEYL) & MASK_16
        elif x in (0, MASK_16):          # v1 degenerate-state handling
            x ^= 0xA5A5
        if n > WARMUP:
            out.append(x)
    return [out[8 * r: 8 * r + 8] for r in range(rounds)]


def word_index(r: int, i: int, schedule: str = "v2") -> int:
    """Index of the 16-bit message word injected into block i at round r."""
    if schedule == "v1":
        return (4 * r + i) % 32
    j = (8 * r + i) % 32
    return j if r < 4 else (5 * j + 3) % 32


def merkle_damgard_pad(message: bytes) -> bytes:
    """0x80, zeros to 56 mod 64, then 64-bit big-endian bit length."""
    bit_len = len(message) * 8
    padded = bytearray(message) + b"\x80"
    while len(padded) % 64 != 56:
        padded.append(0)
    padded += struct.pack(">Q", bit_len)
    return bytes(padded)


_KEY_CACHE: dict = {}


def _subkeys(rounds: int, perturb: bool):
    key = (rounds, perturb)
    if key not in _KEY_CACHE:
        _KEY_CACHE[key] = generate_tent_subkeys(rounds, SEED, perturb)
    return _KEY_CACHE[key]


def compress(state: list[int], block: bytes, rounds: int = DEFAULT_ROUNDS, use_diffusion: bool = True,
             schedule: str = "v2", perturb: bool = True) -> list[int]:
    """Compression function: 128-bit chaining value x 512-bit block -> 128-bit value."""
    K = _subkeys(rounds, perturb)
    W = struct.unpack(">32H", block)
    B = list(state)
    for r in range(rounds):
        Bp = [0] * 8
        for i in range(8):
            mixed = (B[i] + K[r][i]) & MASK_16                               # modular addition
            Bp[i] = rotl16(mixed, ALPHA[i]) ^ B[i] ^ W[word_index(r, i, schedule)]
        if use_diffusion:                                                    # inter-block diffusion
            B = [Bp[i] ^ Bp[(i + 1) % 8] ^ Bp[(i + 3) % 8] for i in range(8)]
        else:
            B = Bp
    return [(s ^ b) & MASK_16 for s, b in zip(state, B)]                     # feed-forward


def fxp_hash(message: bytes, rounds: int = DEFAULT_ROUNDS, use_diffusion: bool = True,
             schedule: str = "v2", perturb: bool = True) -> bytes:
    """FxP-Hash digest (16 bytes). Defaults are the v2 specification."""
    padded = merkle_damgard_pad(message)
    state = list(IV_128)
    for off in range(0, len(padded), 64):
        state = compress(state, padded[off: off + 64], rounds, use_diffusion, schedule, perturb)
    return struct.pack(">8H", *state)


def fxp_hash_hex(message: bytes, **kw) -> str:
    return fxp_hash(message, **kw).hex()


TEST_VECTORS = [
    b"",
    b"abc",
    b"FxP-Hash: Lightweight 128-bit Fixed-Point Cryptographic Hash",
    b"The quick brown fox jumps over the lazy dog",
    b"a" * 55,       # longest single-block message
    b"a" * 56,       # forces a second (padding) block
    b"a" * 1000,
]

if __name__ == "__main__":
    print(f"=== FxP-Hash v2 Known-Answer Test Vectors (R = {DEFAULT_ROUNDS}) ===")
    for msg in TEST_VECTORS:
        label = repr(msg) if len(msg) <= 64 else f"b'a' * {len(msg)}"
        print(f"Input : {label}\nDigest: {fxp_hash_hex(msg)}\n")
    print("Subkey matrix K[r][i]:")
    for r, row in enumerate(_subkeys(DEFAULT_ROUNDS, True)):
        print(f"  r={r}: " + " ".join(f"{k:04x}" for k in row))
