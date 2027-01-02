"""Export a freestanding C bundle for clang wasm32; no browser runtime required to generate."""
import json
from recognition_sdk.rkl_native import export_c99

def wasm_bundle(source, *, residue=False, rational=False):
    e = export_c99(source,residue=residue,rational=rational)
    # Freestanding module uses fixed internal buffers, no allocator or libc.
    c = e.c_source + f"""
static int32_t inputs[{e.input_width}];
static int64_t outputs[{e.output_width}];
int set_input(int i, int32_t value) {{
    if (i < 0 || i >= {e.input_width}) return 1;
    inputs[i] = value; return 0;
}}
int evaluate(void) {{ return rkl_eval(inputs,{e.input_width},outputs,{e.output_width}); }}
int64_t get_output(int i) {{
    if (i < 0 || i >= {e.output_width}) return 0;
    return outputs[i];
}}
"""
    manifest = dict(input_width=e.input_width,output_width=e.output_width,
                    input_units=e.input_units,output_units=e.output_units,
                    denominators=e.denominators,output_encoding="signed i64 numerator")
    command = ("clang","--target=wasm32","-O2","-nostdlib","-Wl,--no-entry",
               "-Wl,--export=set_input","-Wl,--export=evaluate",
               "-Wl,--export=get_output","rkl.c","-o","rkl.wasm")
    return c,json.dumps(manifest,sort_keys=True),command
