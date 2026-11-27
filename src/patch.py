"""Genera la libsensorservice.so parcheada a partir de la original."""
import hashlib, os, struct, subprocess, sys, tempfile
ORIG_SHA = "bb89fe6a8cfc465c6384b1f2c89a81f894f3379e9ae7bb172d81c60a84e1923e"
NDK = os.path.expanduser("~/Android/sdk/ndk/28.2.13676358/toolchains/llvm/prebuilt/darwin-x86_64/bin")
HOOK, OUT, CAVE = 0x53f40, 0x53ef8, 0x68ac0
here = os.path.dirname(os.path.abspath(__file__))
src, dst = sys.argv[1], sys.argv[2]
d = bytearray(open(src, "rb").read())
assert hashlib.sha256(d).hexdigest() == ORIG_SHA, "libreria distinta a la esperada"

def beq(frm, to):
    return struct.pack("<I", 0x54000000 | ((((to - frm) >> 2) & 0x7ffff) << 5))

with tempfile.TemporaryDirectory() as t:
    s = open(os.path.join(here, "cave.s")).read()
    open(f"{t}/c.s", "w").write(s + f"\n.set out, cave - {CAVE - OUT}\n")
    subprocess.run([f"{NDK}/clang", "--target=aarch64-linux-android34", "-nostdlib", "-shared",
                    "-Wl,-Ttext=" + hex(CAVE), "-Wl,-e,cave", f"{t}/c.s", "-o", f"{t}/c.elf"], check=True)
    subprocess.run([f"{NDK}/llvm-objcopy", "-O", "binary", "--only-section=.text", f"{t}/c.elf", f"{t}/c.bin"], check=True)
    code = open(f"{t}/c.bin", "rb").read()

assert d[HOOK:HOOK+4] == beq(HOOK, OUT), "instruccion original inesperada"
assert not any(d[CAVE:CAVE+len(code)]), "el hueco no esta vacio"
d[HOOK:HOOK+4] = beq(HOOK, CAVE)
d[CAVE:CAVE+len(code)] = code

# Ampliar el segmento ejecutable para que incluya el codigo nuevo
phoff, = struct.unpack_from("<Q", d, 0x20)
phsz, phnum = struct.unpack_from("<HH", d, 0x36)
done = 0
for i in range(phnum):
    o = phoff + i * phsz
    typ, flags, off, va, pa, fsz, msz = struct.unpack_from("<IIQQQQQ", d, o)
    if typ == 1 and flags & 1:
        new = CAVE + len(code) - va
        assert va + fsz <= CAVE and va + new <= 0x69000
        struct.pack_into("<QQ", d, o + 32, new, new); done += 1
assert done == 1
open(dst, "wb").write(d)
print("codigo nuevo:", len(code), "bytes; sha256:", hashlib.sha256(d).hexdigest())
