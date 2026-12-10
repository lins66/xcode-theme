#!/usr/bin/env python3
"""Minimal OpenIDEA theme-plugin packer/verifier.

The official `openidea-plugin` CLI is distributed as a Linux binary. This script
reproduces its documented behaviour for data-only theme plugins on any OS:

  * digest  = BLAKE3 over sorted("path" + NUL + contents + NUL), forward slashes
  * message = "openidea-plugin/1\n<id>\n<version>\n<digest>"
  * signature = Ed25519(message), SIGNATURE.json = {publisher, key, signature}
  * key file = Base64 of the 32-byte Ed25519 seed (same as `keygen`)

It is a convenience for this repository, not a replacement for the official
checker. Requires: pip install blake3 cryptography
"""
from __future__ import annotations

import argparse
import base64
import json
import pathlib
import sys
import tomllib
import zipfile

import blake3
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.exceptions import InvalidSignature

MANIFEST = "plugin.toml"
SIGNATURE = "SIGNATURE.json"
EXTRA = ("LICENSE", "LICENSE.md", "LICENSE.txt", "NOTICE", "NOTICE.md", "COPYING", "README.md")


def manifest(root: pathlib.Path) -> dict:
    return tomllib.loads((root / MANIFEST).read_text(encoding="utf-8"))


def referenced_files(man: dict) -> list[str]:
    files = [MANIFEST]
    for theme in man.get("contributes", {}).get("themes", []):
        files.append(theme["path"])
        if theme.get("editor-scheme"):
            files.append(theme["editor-scheme"])
    for icon in man.get("contributes", {}).get("iconThemes", []):
        files.append(icon["path"])
    if man.get("wasm"):
        files.append(man["wasm"])
    return files


def digest(root: pathlib.Path, files: list[str]) -> str:
    hasher = blake3.blake3()
    for rel in sorted(set(files)):
        path = root / rel
        if not path.is_file():
            raise SystemExit(f"missing referenced file: {rel}")
        hasher.update(rel.replace("\\", "/").encode("utf-8"))
        hasher.update(b"\0")
        hasher.update(path.read_bytes())
        hasher.update(b"\0")
    return hasher.hexdigest()


def load_key(path: pathlib.Path) -> Ed25519PrivateKey:
    seed = base64.b64decode(path.read_text().strip())
    if len(seed) != 32:
        raise SystemExit(f"{path}: expected a Base64 Ed25519 seed (32 bytes)")
    return Ed25519PrivateKey.from_private_bytes(seed)


def public_b64(key: Ed25519PrivateKey) -> str:
    raw = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return base64.b64encode(raw).decode()


def cmd_keygen(args) -> None:
    path = pathlib.Path(args.file)
    if path.exists():
        raise SystemExit(f"{path} exists; not overwriting a key")
    import secrets
    seed = secrets.token_bytes(32)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(base64.b64encode(seed).decode() + "\n", encoding="utf-8")
    print(f"public key: {public_b64(Ed25519PrivateKey.from_private_bytes(seed))}")
    print(f"keep {path} secret")


def cmd_digest(args) -> None:
    root = pathlib.Path(args.dir)
    print(digest(root, referenced_files(manifest(root))))


def cmd_pack(args) -> None:
    root = pathlib.Path(args.dir)
    man = manifest(root)
    files = referenced_files(man)
    if not man["id"].startswith(f"{args.publisher}."):
        raise SystemExit(f"publisher {args.publisher!r} may only sign {args.publisher}.* plugins")
    hx = digest(root, files)
    msg = f"openidea-plugin/1\n{man['id']}\n{man['version']}\n{hx}".encode()
    key = load_key(pathlib.Path(args.key))
    sig = {
        "publisher": args.publisher,
        "key": public_b64(key),
        "signature": base64.b64encode(key.sign(msg)).decode(),
    }
    out = pathlib.Path(args.out) if args.out else pathlib.Path(
        f"{man['id']}-{man['version']}.oiplugin")
    out.parent.mkdir(parents=True, exist_ok=True)
    names = sorted(set(files) | {n for n in EXTRA if (root / n).is_file()})
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in names:
            z.write(root / rel, rel.replace("\\", "/"))
        z.writestr(SIGNATURE, json.dumps(sig, indent=2, ensure_ascii=False))
    print(f"packed {out}")
    print(f"digest {hx}")
    print(f"public key {sig['key']}")


def cmd_verify(args) -> None:
    pkg = pathlib.Path(args.package)
    with zipfile.ZipFile(pkg) as z:
        names = z.namelist()
        prefix = ""
        if MANIFEST not in names:
            roots = {n.split("/", 1)[0] for n in names if "/" in n}
            if len(roots) == 1 and f"{roots.pop()}/{MANIFEST}" in names:
                prefix = next(n.split("/", 1)[0] for n in names if n.endswith(MANIFEST))
                prefix += "/"
            else:
                raise SystemExit("package has no plugin.toml at its root")
        raw = {n[len(prefix):]: z.read(n) for n in names if not n.endswith("/")}
    man = tomllib.loads(raw[MANIFEST].decode())
    hx = digest_bytes(raw, referenced_files(man))
    sig = json.loads(raw[SIGNATURE])
    msg = f"openidea-plugin/1\n{man['id']}\n{man['version']}\n{hx}".encode()
    pk = Ed25519PublicKey.from_public_bytes(base64.b64decode(sig["key"]))
    try:
        pk.verify(base64.b64decode(sig["signature"]), msg)
    except InvalidSignature:
        raise SystemExit("signature does not match the package")
    if not man["id"].startswith(sig["publisher"] + "."):
        raise SystemExit("publisher does not own the plugin id prefix")
    print(f"OK {man['id']} {man['version']} signed by {sig['publisher']} ({hx})")


def digest_bytes(raw: dict[str, bytes], files: list[str]) -> str:
    hasher = blake3.blake3()
    for rel in sorted(set(files)):
        if rel not in raw:
            raise SystemExit(f"missing referenced file in package: {rel}")
        hasher.update(rel.replace("\\", "/").encode())
        hasher.update(b"\0")
        hasher.update(raw[rel])
        hasher.update(b"\0")
    return hasher.hexdigest()


def main() -> None:
    p = argparse.ArgumentParser(description="OpenIDEA theme plugin packer")
    sub = p.add_subparsers(required=True)
    k = sub.add_parser("keygen"); k.add_argument("file"); k.set_defaults(fn=cmd_keygen)
    d = sub.add_parser("digest"); d.add_argument("dir"); d.set_defaults(fn=cmd_digest)
    pk = sub.add_parser("pack"); pk.add_argument("dir")
    pk.add_argument("--key", required=True); pk.add_argument("--publisher", required=True)
    pk.add_argument("--out"); pk.set_defaults(fn=cmd_pack)
    v = sub.add_parser("verify"); v.add_argument("package"); v.set_defaults(fn=cmd_verify)
    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
