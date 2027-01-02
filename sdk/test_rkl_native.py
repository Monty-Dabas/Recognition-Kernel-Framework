import ctypes as C
import pathlib
import subprocess
import tempfile
import unittest
from recognition_sdk.rkl import compile_rkl
from recognition_sdk.rkl_native import export_c99

SOURCE = "axis a V\naxis b V\ntarget x V 2 -3\ntarget z V 0 0\nflip a\ninvariant x\ninvariant z"

class NativeTests(unittest.TestCase):
    def test_native(self):
        p = compile_rkl(SOURCE)
        for residue in (False, True):
            e = export_c99(SOURCE,residue=residue)
            with tempfile.TemporaryDirectory() as d:
                src = pathlib.Path(d)/"rkl.c"
                lib = pathlib.Path(d)/"rkl.so"
                src.write_text(e.c_source)
                subprocess.run(["cc","-std=c99","-O2","-Wall","-Wextra","-Werror","-shared","-fPIC",str(src),"-o",str(lib)],check=True)
                fn = C.CDLL(str(lib)).rkl_eval
                fn.argtypes = [C.POINTER(C.c_int32),C.c_size_t,C.POINTER(C.c_int64),C.c_size_t]
                fn.restype = C.c_int
                for a,b in [(i,j) for i in range(-5,6) for j in range(-5,6)]+[(-2**31,2**31-1),(2**31-1,-2**31)]:
                    x = (C.c_int32*2)(a,b)
                    y = (C.c_int64*2)()
                    self.assertEqual(fn(x,2,y,2),0)
                    expected = p.verify("r",(a,b))["residue"] if residue else p.run("r",(a,b)).value.fractions()
                    self.assertEqual(tuple(y),expected)
                    self.assertEqual(fn(x,1,y,2),1)
    def test_refusal(self):
        for coefficient in ("1/2","1000001"):
            with self.assertRaises(ValueError):
                export_c99("axis a V\ntarget x V "+coefficient)

    def test_rational(self):
        from fractions import Fraction
        source = "axis a V\naxis b V\ntarget x V 1/3 -2/5"
        e = export_c99(source,rational=True)
        self.assertEqual(e.denominators,(15,))
        with tempfile.TemporaryDirectory() as d:
            src = pathlib.Path(d)/"rkl.c"
            lib = pathlib.Path(d)/"rkl.so"
            src.write_text(e.c_source)
            subprocess.run(["cc","-std=c99","-O2","-shared","-fPIC",str(src),"-o",str(lib)],check=True)
            fn = C.CDLL(str(lib)).rkl_eval
            fn.argtypes = [C.POINTER(C.c_int32),C.c_size_t,C.POINTER(C.c_int64),C.c_size_t]
            fn.restype = C.c_int
            p = compile_rkl(source)
            for a,b in [(i,j) for i in range(-5,6) for j in range(-5,6)]:
                x,y = (C.c_int32*2)(a,b),(C.c_int64*1)()
                self.assertEqual(fn(x,2,y,1),0)
                self.assertEqual((Fraction(y[0],e.denominators[0]),),p.run("r",(a,b)).value.fractions())
        with self.assertRaises(ValueError):
            export_c99("axis a V\ntarget x V 1/1000001",rational=True)
