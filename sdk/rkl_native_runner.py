"""Local trusted compiler adapter. No remote execution or binary attestation."""
import ctypes as C
from fractions import Fraction
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from contextlib import contextmanager
from recognition_sdk.rkl_native import export_c99

@contextmanager
def native_runner(source, *, residue=False, rational=False, optimization="-O2"):
    if optimization not in ("-O0", "-O2", "-O3"):
        raise ValueError("unsupported optimization")
    export = export_c99(source, residue=residue, rational=rational)
    with TemporaryDirectory(prefix="rkl-native-") as directory:
        src = Path(directory)/"rkl.c"
        lib = Path(directory)/"rkl.so"
        src.write_text(export.c_source, encoding="utf-8")
        subprocess.run(["cc",optimization,"-std=c99","-shared","-fPIC",str(src),"-o",str(lib)],
                       check=True, timeout=60)
        fn = C.CDLL(str(lib)).rkl_eval
        fn.argtypes = [C.POINTER(C.c_int32), C.c_size_t, C.POINTER(C.c_int64), C.c_size_t]
        fn.restype = C.c_int
        active = True
        def run(values):
            if not active:
                raise RuntimeError("runner closed")
            if len(values) != export.input_width or any(type(v) is not int or not -(2**31)<=v<2**31 for v in values):
                raise ValueError("invalid native input")
            x = (C.c_int32*export.input_width)(*values)
            y = (C.c_int64*export.output_width)()
            if fn(x,len(x),y,len(y)):
                raise RuntimeError("native refusal")
            return tuple(Fraction(v,d) for v,d in zip(y,export.denominators))
        try:
            yield run
        finally:
            active = False
