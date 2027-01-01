"""Build a local review wheel using only the SDK and pinned public engine bytes."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
PROJECT="""[build-system]
requires = ["setuptools>=77", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "recognition-kernel-sdk"
version = "1.0.0rc2"
description = "Scoped exact finite Recognition Kernel public review SDK"
readme = "README.md"
requires-python = ">=3.12"
authors = [{name = "Monty"}]
license-files = ["NOTICE.md", "PATENT_NOTICE.md", "GOVERNANCE.md"]
dependencies = []

[tool.setuptools]
packages = ["recognition_sdk", "applications", "applications.recognition_unified", "applications.recognition_spectral"]

[tool.setuptools.package-data]
recognition_sdk = ["engine_sources.json"]
"""


def build(destination):
    sys.path.insert(0,str(ROOT))
    try:
        from recognition_sdk import verify_engine_sources
        verify_engine_sources()
    finally:
        sys.path.pop(0)
    manifest=json.loads((ROOT/"recognition_sdk/engine_sources.json").read_text())
    output=Path(destination).resolve()
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="rkf-sdk-") as tmp:
        stage=Path(tmp)
        project_files=list(manifest["files"])+[
            "recognition_sdk/__init__.py","recognition_sdk/engine_sources.json",
            "recognition_sdk/crypto_continuity.py","recognition_sdk/reference_neutrality.py",
            "recognition_sdk/public_assurance.py",
            "NOTICE.md","PATENT_NOTICE.md","GOVERNANCE.md"]
        for relative in project_files:
            target=stage/relative
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/relative,target)
        shutil.copyfile(ROOT/"sdk/README.md",stage/"README.md")
        (stage/"pyproject.toml").write_text(PROJECT,encoding="utf-8")
        # Building is offline and uses preinstalled setuptools and wheel.
        # No registry upload or dependency fetching.
        subprocess.run([sys.executable,"-m","pip","wheel","--no-index","--no-deps",
                        "--no-build-isolation","--wheel-dir",str(output),"."],
                       cwd=stage,check=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist",type=Path,required=True)
    build(parser.parse_args().dist)
