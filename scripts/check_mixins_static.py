#!/usr/bin/env python3
"""Static check of sable mixins against the 26.4 payload.

Checks, without launching the game:
  * @Shadow fields and methods exist in the target class hierarchy
  * @Inject/@Redirect/@WrapOperation/@ModifyVariable/... method selectors exist,
    and their descriptors (when given) match a real method

Usage: JAVA_HOME=<jdk25> python3 scripts/check_mixins_static.py
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JAR = os.path.join(
    ROOT,
    ".gradle/loom-cache/minecraftMaven/net/minecraft/minecraft-merged-09a164c6b7/26.4",
    "minecraft-merged-09a164c6b7-26.4.jar",
)
JAVAP = os.path.join(os.environ.get("JAVA_HOME", ""), "bin", "javap")

_INJECTORS = (
    "Inject",
    "Redirect",
    "ModifyVariable",
    "ModifyReturnValue",
    "ModifyArgs",
    "WrapOperation",
    "WrapWithCondition",
    "ModifyExpressionValue",
)

_cache = {}


def javap(cls):
    if cls in _cache:
        return _cache[cls]
    try:
        out = subprocess.run(
            [JAVAP, "-p", "-cp", JAR, cls], capture_output=True, text=True, timeout=120
        )
        text = out.stdout if out.returncode == 0 else ""
    except Exception:
        text = ""
    _cache[cls] = text
    return text


def members(cls, seen=None):
    """Return (fields, methods) for cls and its superclasses."""
    seen = seen or set()
    if cls in seen or not cls:
        return set(), set()
    seen.add(cls)
    text = javap(cls)
    if not text:
        return set(), set()
    fields, methods = set(), set()
    parents = []
    for line in text.splitlines():
        line = line.strip()
        if (" class " in line or "interface " in line) and not "(" in line:
            m = re.search(r"\bextends\s+([\w.$]+(?:\s*,\s*[\w.$]+)*)", line)
            if m:
                parents += [p.strip() for p in m.group(1).split(",")]
            m = re.search(r"\bimplements\s+([\w.$]+(?:\s*,\s*[\w.$]+)*)", line)
            if m:
                parents += [p.strip() for p in m.group(1).split(",")]
        if line.startswith(("public ", "protected ", "private ", "static ", "final ", "abstract ")):
            if "(" in line:
                name = line.split("(")[0].split()[-1]
                params = line[line.index("(") : line.index(")") + 1]
                methods.add((name, params))
            elif line.endswith(";"):
                name = line.rstrip(";").split()[-1]
                fields.add(name)
    for parent in parents:
        pf, pm = members(parent, seen)
        fields |= pf
        methods |= pm
    return fields, methods


def resolve_imports(src):
    out = {}
    for m in re.finditer(r"^import\s+([\w.$]+);", src, re.M):
        fq = m.group(1)
        out[fq.split(".")[-1]] = fq
    return out


def target_class(path, src):
    m = re.search(r"@Mixin\(\s*(?:value\s*=\s*)?([\w.]+)\.class", src)
    if not m:
        return None
    name = m.group(1)
    if "." not in name:
        name = resolve_imports(src).get(name, name)
    return name


def _params(text):
    """Split a javap parameter list or a mixin descriptor into comparable simple names."""
    text = text.strip()
    if text.startswith("("):
        text = text[1:]
    text = text.rstrip(")")
    if not text:
        return []
    out, depth, cur = [], 0, ""
    for ch in text:
        if ch == "<":
            depth += 1
        elif ch == ">":
            depth -= 1
        if ch in ",;" and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    res = []
    prim = {"boolean": "Z", "byte": "B", "char": "C", "short": "S", "int": "I",
            "long": "J", "float": "F", "double": "D", "void": "V"}
    for p in out:
        p = p.strip()
        while p:
            if p[0] in "ZBCSIJFD":
                res.append(p[0])
                p = p[1:]
            elif p[0] == "[":
                n = 0
                while p and p[0] == "[":
                    n += 1
                    p = p[1:]
                if p and p[0] == "L":
                    p = p[1:]
                    name, _, p = p.partition(";")
                    res.append(name.replace("/", ".").split(".")[-1] + "[]" * n)
                else:
                    res.append(p[0] + "[]" * n if p else "[]")
                    p = p[1:]
            elif p[0] == "L":
                p = p[1:]
                name, _, p = p.partition(";")
                res.append(name.replace("/", ".").split(".")[-1])
            else:
                name = p.split("<")[0].split(",")[0].strip().rstrip(".")
                if name in prim:
                    res.append(prim[name])
                elif re.fullmatch(r"[A-Z]{1,2}", name):
                    res.append("Object")
                else:
                    res.append(name.replace(".", "/").split("/")[-1])
                p = p[len(name):]
                if p.startswith("<"):
                    depth = 0
                    while p:
                        if p[0] == "<":
                            depth += 1
                        elif p[0] == ">":
                            depth -= 1
                        p = p[1:]
                        if depth == 0:
                            break
    return res


def _same_params(javap_desc, mixin_desc):
    a = _params(javap_desc)
    b = _params(mixin_desc)
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        if x.replace("$", ".") != y.replace("$", "."):
            return False
    return True


def check_file(path):
    src = open(path, encoding="utf-8").read()
    cls = target_class(path, src)
    if not cls or not cls.startswith("net.minecraft"):
        return []
    if not javap(cls):
        return [(path, f"target class {cls} missing from payload")]
    fields, methods = members(cls)
    problems = []

    for block in re.finditer(r"((?:@\w+(?:\([^)]*\))?\s*)+)((?:public |protected |private |static |final |abstract )*[\w.<>\[\], ?]+?\s+(\w+)\s*(?:\([^)]*\))?;)", src):
        anns = block.group(1)
        if "@Shadow" not in anns:
            continue
        name = block.group(3)
        is_method = "(" in block.group(2)
        if is_method:
            if name not in {n for n, _ in methods}:
                problems.append((path, f"@Shadow method {name} not found in {cls}"))
        elif name not in fields:
            problems.append((path, f"@Shadow field {name} not found in {cls}"))

    for m in re.finditer(r"@(" + "|".join(_INJECTORS) + r")\((.*?)\)\s*\n", src, re.S):
        args = m.group(2)
        sel = re.search(r"method\s*=\s*\"([^\"]+)\"", args)
        if not sel:
            continue
        selector = sel.group(1)
        if "*" in selector or "<init>" in selector or "<clinit>" in selector:
            continue
        name = selector.split("(")[0]
        if name not in {n for n, _ in methods}:
            problems.append((path, f"{m.group(1)} method {name} not found in {cls}"))
            continue
        if "(" in selector:
            inner = selector.split("(", 1)[1]
            desc = "(" + inner[: inner.index(")")]
            if not any(n == name and _same_params(d, desc) for n, d in methods):
                problems.append(
                    (path, f"{m.group(1)} descriptor {name}{desc} not found in {cls}")
                )
    problems += check_at_targets(path, src)
    return problems


def check_at_targets(path, src):
    """Validate @At INVOKE/FIELD/NEW owner+member against the payload."""
    problems = []
    for m in re.finditer(r'target\s*=\s*"L([\w/$]+);([\w$<>]+)(\([^"]*?\))?(\[?[\w/$;]+)?"', src):
        owner, name, params, ret = m.group(1), m.group(2), m.group(3), m.group(4)
        owner_cls = owner.replace("/", ".")
        if not owner_cls.startswith("net.minecraft"):
            continue
        if not javap(owner_cls):
            problems.append((path, f"@At owner class {owner_cls} missing from payload"))
            continue
        fields, methods = members(owner_cls)
        if params is None:
            if name not in fields:
                problems.append((path, f"@At field {owner_cls}.{name} missing"))
        else:
            if not any(n == name and _same_params(d, params) for n, d in methods):
                problems.append((path, f"@At method {owner_cls}.{name}{params} missing"))
    return problems


def main():
    base = os.path.join(ROOT, "common/src/main/java")
    problems = []
    for dirpath, _, files in os.walk(base):
        for f in files:
            if f.endswith(".java") and "/mixin/" in dirpath.replace(os.sep, "/"):
                problems += check_file(os.path.join(dirpath, f))
    seen = set()
    for path, msg in problems:
        key = (path, msg)
        if key in seen:
            continue
        seen.add(key)
        print(f"{os.path.relpath(path, ROOT)}: {msg}")
    print(f"\n{len(seen)} static mixin problem(s)")
    return 1 if seen else 0


if __name__ == "__main__":
    sys.exit(main())
