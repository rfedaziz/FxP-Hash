"""Regenerate the NIST SP 800-22 input file of experiment E7 (needs only fxp_hash.py)."""
import hashlib
import math
from fxp_hash import fxp_hash

SEQS, SEQ_BITS = 100, 1_000_000
per_seq = math.ceil(SEQ_BITS / 128)
ctr = 0
with open("nist_fxp_v2_counter_mode.bin", "wb") as f:
    for s in range(SEQS):
        buf = bytearray()
        for _ in range(per_seq):
            buf += fxp_hash(ctr.to_bytes(8, "big"))
            ctr += 1
        f.write(buf[: SEQ_BITS // 8])
        print(f"sequence {s + 1}/{SEQS}", end="\r")
print("\nMD5 of file:", hashlib.md5(open("nist_fxp_v2_counter_mode.bin", "rb").read()).hexdigest())
