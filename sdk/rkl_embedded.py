"""Generate an allocation-free embedded C bundle; no device deployment implied."""
import json
from recognition_sdk.rkl_native import export_c99

def embedded_bundle(source, *, residue=False, rational=False):
    e = export_c99(source,residue=residue,rational=rational)
    header = """#ifndef RKL_NATIVE_H
#define RKL_NATIVE_H
#include <stdint.h>
#include <stddef.h>
#ifdef __cplusplus
extern "C" {
#endif
int rkl_eval(const int32_t *x, size_t nx, int64_t *y, size_t ny);
#ifdef __cplusplus
}
#endif
#endif
"""
    manifest = dict(input_width=e.input_width,output_width=e.output_width,
                    input_units=e.input_units,output_units=e.output_units,
                    denominators=e.denominators,temporary_payload_bytes=8*e.output_width,
                    unique_rows=e.unique_rows,nonzero_terms=e.nonzero_terms)
    return {"rkl.c":e.c_source,"rkl.h":header,
            "rkl.json":json.dumps(manifest,sort_keys=True)}
