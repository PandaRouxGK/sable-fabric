#!/usr/bin/env python3
"""Check every Sable mixin injection target against the mapped Minecraft 26.4 jar.

For each @Mixin class, resolve the injector `method` selectors and the @At
INVOKE/FIELD targets, then confirm the target method exists and really contains
that call. Prints one line per unresolved target so a port can fix them all at
once instead of one crash at a time.
"""
import json
import os
import re
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JDK = os.environ.get("JAVA_HOME", "")
JAVAP = os.path.join(JDK, "bin", "javap") if JDK else "javap"


def mapped_jar():
    base = os.path.join(ROOT, ".gradle", "loom-cache", "minecraftMaven")
    for dirpath, _, files in os.walk(base):
        for f in files:
            if f.endswith("-26.4.jar"):
                return os.path.join(dirpath, f)
    sys.exit("mapped Minecraft jar not found; run ./gradlew compileJava first")


JAR = mapped_jar()
_cache = {}


def javap(cls):
    if cls in _cache:
        return _cache[cls]
    out = subprocess.run([JAVAP, "-p", "-c", "-cp", JAR, cls], capture_output=True, text=True)
    _cache[cls] = out.stdout if out.returncode == 0 else ""
    return _cache[cls]


def methods_of(cls):
    """method name -> list of invoked member ids, from javap -c."""
    text = javap(cls)
    result, current = {}, None
    for line in text.splitlines():
        m = re.match(r"^  [^ ]+.*?\b([\w$<>]+)\((.*?)\)(?:;|$)", line)
        if line.startswith("  ") and not line.startswith("   ") and "(" in line and ")" in line:
            name = line.split("(")[0].split()[-1].split(".")[-1]
            current = name
            result.setdefault(current, set())
        if current is None:
            continue
        call = re.search(r"// (Method|Field) (\S+)", line)
        if call:
            owner_dot_name, _, desc = call.group(2).partition(":")
            owner, _, name = owner_dot_name.rpartition(".")
            if call.group(1) == "Method":
                # desc is (params)ret
                p = re.match(r"\((.*)\)(.*)", desc)
                if p:
                    result[current].add(f"L{owner};{name}({p.group(1)}){p.group(2)}")
            else:
                result[current].add(f"L{owner};{name}:{desc}")
    return result


def resolve_imports(src):
    """simple name -> fully qualified name, from the file imports."""
    table = {}
    for m in re.finditer(r"^import\s+([\w\.]+);", src, re.M):
        full = m.group(1)
        if full.startswith("java.") or full.startswith("org.spongepowered"):
            continue
        table[full.rsplit(".", 1)[-1]] = full
    return table


def method_exists(cls, name, desc=None):
    text = javap(cls)
    if name == "<init>":
        simple = cls.rsplit(".", 1)[-1]
        return re.search(r"\b" + re.escape(simple) + r"\(", text) is not None
    if desc is None:
        return re.search(r"\b" + re.escape(name) + r"\(", text) is not None
    needle = desc
    return any(needle in line for line in text.splitlines() if re.search(r"\b" + re.escape(name) + r"\(", line))


def mixin_files():
    files = []
    for cfg in ("common/src/main/resources/sable.mixins.json", "fabric/src/main/resources/sable-fabric.mixins.json"):
        path = os.path.join(ROOT, cfg)
        if not os.path.exists(path):
            continue
        data = json.load(open(path))
        pkg = data["package"]
        for key in ("mixins", "client", "server"):
            for entry in data.get(key, []):
                files.append((cfg, os.path.join(ROOT, "common/src/main/java", pkg.replace(".", "/"), entry.replace(".", "/") + ".java")))
    for cfg, path in list(files):
        if not os.path.exists(path):
            alt = path.replace("common/src/main/java", "fabric/src/main/java")
            files[files.index((cfg, path))] = (cfg, alt)
    return files


INJ = re.compile(r"@(Inject|Redirect|WrapOperation|WrapWithCondition|ModifyVariable|ModifyArg|ModifyArgs|ModifyConstant|ModifyExpressionValue|ModifyReturnValue|ModifyReceiver)\s*\(", re.S)
AT_TARGET = re.compile(r"target\s*=\s*\"(L[^\"]+)\"")
METHOD_SEL = re.compile(r"method\s*=\s*\"([^\"]+)\"")


def analyse():
    problems = []
    for cfg, path in mixin_files():
        if not os.path.exists(path):
            problems.append((cfg, path, "missing mixin source"))
            continue
        src = open(path, encoding="utf-8", errors="replace").read()
        mixin = re.search(r"@Mixin\(\s*(?:value\s*=\s*)?([\w\.]+)\.class", src)
        if not mixin:
            continue  # targets such as @Mixin(targets = "...") are checked by hand
        target = mixin.group(1)
        imports = resolve_imports(src)
        if "." not in target:
            simple = target
            target = imports.get(simple, simple)
            if not javap(target):
                # nested classes such as SectionRenderDispatcher.RenderSection
                outer = imports.get(simple.split(".")[0])
                if outer:
                    target = f"{outer}${simple.split('.')[-1]}"
        if not target.startswith("net.minecraft"):
            continue  # optional compatibility mods and own classes
        if not javap(target):
            problems.append((cfg, path, f"target class {target} not found in payload"))
            continue
        for m in INJ.finditer(src):
            block = src[m.start():src.find(")", m.start()) + 1]
            sel = METHOD_SEL.search(block)
            at = AT_TARGET.search(block)
            if not sel:
                continue
            selector = sel.group(1)
            if "*" in selector or "<clinit>" in selector:
                continue
            name = selector.split("(")[0]
            desc = selector[len(name):] if "(" in selector else None
            if desc and not desc.startswith("("):
                desc = None
            if not method_exists(target, name, desc):
                problems.append((cfg, path, f"{target}.{selector} does not exist"))
                continue
            if not at:
                continue
            at_target = at.group(1)
            calls = methods_of(target)
            candidates = [n for n in calls if method_matches(n, selector)]
            if not candidates:
                continue
            if not any(at_target in calls[c] for c in candidates):
                problems.append((cfg, path, f"{target}.{selector} never calls {at_target}"))
    return problems


def method_matches(name, selector):
    if "(" not in selector:
        return name == selector
    return name == selector.split("(")[0]


def main():
    problems = analyse()
    for cfg, path, msg in problems:
        print(f"{os.path.relpath(path, ROOT)}: {msg}")
    print(f"\n{len(problems)} unresolved mixin target(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
