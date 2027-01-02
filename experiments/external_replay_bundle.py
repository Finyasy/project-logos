"""Stage and verify an observed standard-library replay footprint."""

import base64
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import sysconfig
import time

ROOT = Path(__file__).resolve().parents[1]
STD_LIB = Path(sysconfig.get_path("stdlib")).resolve()
PYTHON = Path(sys._base_executable).resolve()


def invoke(executable, entry, jobs, *, inventory=False):
    start = time.monotonic()
    env = {"PATH": "/usr/bin:/bin", "LC_CTYPE": "UTF-8"}
    if inventory and sys.platform == "darwin":
        env["DYLD_PRINT_LIBRARIES"] = "1"
    result = subprocess.run([str(executable), "-I", "-S", "-B", str(entry)],
                            input=json.dumps(dict(jobs=jobs, inventory=inventory), allow_nan=False),
                            text=True, capture_output=True, check=True, timeout=30,
                            env=env)
    payload = json.loads(result.stdout)
    if inventory:
        payload["native_log"] = result.stderr
    payload["elapsed_ms"] = (time.monotonic()-start)*1000
    return payload


def deployable_size(artifact):
    return len(json.dumps(artifact, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())


def verify_isolation(bundle, inventory):
    root = bundle.resolve()
    if Path(inventory["prefix"]).resolve() != root:
        raise ValueError("staged interpreter fell back to the host")
    if any(not Path(p).is_relative_to(root) for p in inventory["modules"]):
        raise ValueError("staged replay imported a file outside its bundle")
    loaded = re.findall(r"^dyld\[\d+\]: <[^>]+> (/.+)$", inventory["native_log"], re.MULTILINE)
    if not loaded:
        raise ValueError("native library inventory is missing")
    for name in loaded:
        library = Path(name)
        if not name.startswith(("/usr/lib/", "/System/Library/")) and not library.resolve().is_relative_to(root):
            raise ValueError(f"staged replay loaded an external native library: {name}")


def prepare(directory, kind, *, source_app=None, jobs=None):
    bundle = directory/kind
    entry = bundle/"app/replay.py"
    entry.parent.mkdir(parents=True)
    shutil.copy2(source_app/"replay.py" if source_app else ROOT/"experiments/replay_external_model.py", entry)
    code = [entry]
    if kind == "expression":
        dsl = entry.parent/"logos/dsl.py"
        dsl.parent.mkdir()
        shutil.copy2(source_app/"logos/dsl.py" if source_app else ROOT/"src/logos/dsl.py", dsl)
        code.append(dsl)
        dummy = dict(kind=kind, expression={"var": "x"})
    else:
        dummy = dict(kind="mlp", widths=[1, 32, 32, 1], activation="tanh", center=0, scale=1,
                     weights=base64.b64encode(struct.pack("<1153d", *([0]*1153))).decode())
    smoke = dict(artifact=dummy, points=[0, 0.25, 1])
    jobs = [smoke, *(jobs or ())]
    host = invoke(PYTHON, entry, jobs, inventory=True)
    if "predictions" not in host["results"][0]:
        raise RuntimeError(f"{kind} host replay smoke failed")
    marginal = sum(p.stat().st_size for p in code)
    binary = bundle/"bin"/PYTHON.name
    try:
        binary.parent.mkdir()
        shutil.copy2(PYTHON, binary)
        std = bundle/"lib"/STD_LIB.name
        files = {Path(name) for name in host["modules"] if Path(name).is_relative_to(STD_LIB)}
        files.add(STD_LIB/"os.py")  # CPython's path discovery landmark.
        binaries = [binary]
        for path in sorted(files):
            if "site-packages" in path.parts:
                raise ValueError("replay unexpectedly imports site packages")
            target = std/path.relative_to(STD_LIB)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
            if target.suffix == ".so":
                binaries.append(target)
        if sys.platform != "darwin":
            raise RuntimeError("native staged dependency audit is implemented for macOS")
        audited = set()
        while binaries:
            file = binaries.pop()
            if file in audited:
                continue
            audited.add(file)
            dependencies = subprocess.check_output(["otool", "-L", str(file)], text=True).splitlines()[1:]
            for line in dependencies:
                name = line.strip().split(" (", 1)[0]
                if name.startswith(("/usr/lib/", "/System/Library/")):
                    continue
                prefix, _, leaf = name.partition("/")
                if prefix != "@rpath" or Path(leaf).name != leaf or not leaf.endswith(".dylib"):
                    raise ValueError(f"unsupported native dependency {name} in {file.name}")
                destination = bundle/"lib"/leaf
                if not destination.exists():
                    shutil.copy2(Path(sys.base_prefix)/"lib"/leaf, destination)
                binaries.append(destination)
        staged = invoke(binary, entry, jobs, inventory=True)
        verify_isolation(bundle, staged)
        if staged["results"] != host["results"]:
            raise RuntimeError("staged interpreter changed predictions")
        installed = sum(path.stat().st_size for path in bundle.rglob("*") if path.is_file())
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
        return PYTHON, entry, dict(marginal_code_bytes=marginal, staged_bytes=None,
                                   staged_failure=str(exc), os_libraries_excluded=True)
    return binary, entry, dict(marginal_code_bytes=marginal, staged_bytes=installed,
                               os_libraries_excluded=True, verified_python=sys.version.split()[0])
