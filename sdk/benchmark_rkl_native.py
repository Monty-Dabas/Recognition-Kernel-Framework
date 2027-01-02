"""Host CPU benchmark, including Python-to-C call overhead; no GPU claim."""
import ctypes as C
import json
import pathlib
import statistics
import subprocess
import tempfile
import time
from recognition_sdk.rkl import compile_rkl
from recognition_sdk.rkl_native import export_c99

def main():
    source = "axis a V\naxis b V\ntarget x V 2 -3\ntarget y V 2 -3"
    p,e = compile_rkl(source),export_c99(source)
    values = [(i,i-17) for i in range(1000)]
    with tempfile.TemporaryDirectory() as d:
        src,lib = pathlib.Path(d)/"rkl.c",pathlib.Path(d)/"rkl.so"
        src.write_text(e.c_source)
        start=time.perf_counter_ns()
        subprocess.run(["cc","-O2","-std=c99","-shared","-fPIC",str(src),"-o",str(lib)],check=True)
        compile_ns=time.perf_counter_ns()-start
        fn=C.CDLL(str(lib)).rkl_eval
        fn.argtypes=[C.POINTER(C.c_int32),C.c_size_t,C.POINTER(C.c_int64),C.c_size_t]
        fn.restype=C.c_int
        def native():
            result=[]
            for a,b in values:
                x,y=(C.c_int32*2)(a,b),(C.c_int64*2)()
                if fn(x,2,y,2): raise RuntimeError("native refusal")
                result.append(tuple(y))
            return result
        def sdk():
            return [tuple(int(v) for v in p.run("bench",x).value.fractions()) for x in values]
        if native()!=sdk(): raise RuntimeError("mismatch")
        times={"native":[],"sdk":[]}
        for i in range(5):
            for name,run in ([("native",native),("sdk",sdk)] if i%2==0 else [("sdk",sdk),("native",native)]):
                start=time.perf_counter_ns()
                result=run()
                times[name].append(time.perf_counter_ns()-start)
                if len(result)!=len(values): raise RuntimeError("width")
        print(json.dumps(dict(exact_match=True,compile_ns=compile_ns,observations=len(values),
             samples_ns=times,median_ns={k:statistics.median(v) for k,v in times.items()},
             scope="host CPU, integer linear readout, ctypes overhead included"),sort_keys=True))
if __name__=="__main__":
    main()
