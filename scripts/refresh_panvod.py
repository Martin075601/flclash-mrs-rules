#!/usr/bin/env python3
"""从 eulac-dev/Proxy 的 Shadowrocket 规则列表重建 PanVod / ResourceSite 的 mrs。

用法：python3 scripts/refresh_panvod.py --mihomo ./mihomo
输出：仓库根目录的 PanVod_D.mrs、ResourceSite_D.mrs、ResourceSite_I.mrs
"""
import argparse
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

BASE = ("https://raw.githubusercontent.com/eulac-dev/Proxy/"
        "refs/heads/main/Shadowrocket/Rules")

DOMAIN_TYPES = ("DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-WILDCARD")


def fetch_rules(name: str) -> list[str]:
    url = f"{BASE}/{name}.list"
    with urllib.request.urlopen(url, timeout=30) as resp:
        text = resp.read().decode("utf-8")
    return [ln.strip() for ln in text.splitlines()
            if ln.strip() and not ln.strip().startswith("#")]


def domain_rules(lines: list[str]) -> list[str]:
    """转成 domain 规则集能直接吃的条目：DOMAIN -> 精确，DOMAIN-SUFFIX -> +.前缀。"""
    out = []
    for ln in lines:
        kind, _, rest = ln.partition(",")
        if kind == "DOMAIN":
            out.append(rest.strip())
        elif kind == "DOMAIN-SUFFIX":
            out.append(f"+.{rest.strip()}")
    return out


def cidr_rules(lines: list[str]) -> list[str]:
    out = []
    for ln in lines:
        kind, _, rest = ln.partition(",")
        if kind in ("IP-CIDR", "IP-CIDR6"):
            out.append(rest.split(",")[0].strip())
    return out


def convert(mihomo: Path, behavior: str, rules: list[str], target: Path) -> None:
    if not rules:
        print(f"skip {target.name}: no rules")
        return
    with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False,
                                     encoding="utf-8") as tmp:
        tmp.write("payload:\n")
        for rule in rules:
            tmp.write(f"  - {rule}\n")
        src = Path(tmp.name)
    try:
        subprocess.run([str(mihomo), "convert-ruleset", behavior, "yaml",
                        str(src), str(target)], check=True)
    finally:
        src.unlink(missing_ok=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mihomo", required=True)
    ap.add_argument("--out", default=".")
    args = ap.parse_args()

    mihomo = Path(args.mihomo).resolve()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)

    panvod_lines = fetch_rules("PanVod")
    resource_lines = fetch_rules("ResourceSite")
    panvod = domain_rules(panvod_lines)
    resource = resource_lines
    convert(mihomo, "domain", panvod, out / "PanVod_D.mrs")
    convert(mihomo, "domain", domain_rules(resource), out / "ResourceSite_D.mrs")
    convert(mihomo, "ipcidr", cidr_rules(resource), out / "ResourceSite_I.mrs")

    keywords = [ln for ln in panvod_lines + resource_lines
                if ln.startswith("DOMAIN-KEYWORD")]
    if keywords:
        print("keyword rules (keep in config): " + " | ".join(keywords))
    return 0


if __name__ == "__main__":
    sys.exit(main())
