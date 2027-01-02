"""Content identity for portable RKL artifacts; not authentication or proof."""
import hashlib
import json
from sdk.rkl_embedded import embedded_bundle

def _canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode("ascii")

def passport(source, *, residue=False, rational=False):
    files = embedded_bundle(source,residue=residue,rational=rational)
    manifest = json.loads(files["rkl.json"])
    body = {"version":"rkl-execution-passport/1",
            "source_sha256":hashlib.sha256(source.encode("utf-8")).hexdigest(),
            "residue":residue,"rational":rational,"abi":manifest,
            "files":{k:hashlib.sha256(v.encode("utf-8")).hexdigest() for k,v in files.items()}}
    return {"body":body,"sha256":hashlib.sha256(_canonical(body)).hexdigest()},files

def verify_passport(source, receipt, files, *, residue=False, rational=False):
    expected,bundle = passport(source,residue=residue,rational=rational)
    return receipt == expected and files == bundle
