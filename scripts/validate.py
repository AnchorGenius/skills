#!/usr/bin/env python3
"""Validate the AnchorGenius plugin bundle. Standard library only.

Run:  python3 -I scripts/validate.py
      python3 -I scripts/validate.py --self-test

Every finding has a rule id (R01, R02, ...). The self-test breaks a copy of the
bundle in many ways and checks that the matching rule fires for each break. It
also checks that every rule has at least one case.
"""
import json
import re
import shutil
import struct
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlparse

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
URL_RE = re.compile(r"https?://[^\s<>\"'`)\]]+")
TEXT_EXT = {".md", ".json", ".yml", ".yaml", ".py", ".txt", ""}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv"}
ALLOWED_HOSTS = {
    "anchorgenius.com",
    "modelcontextprotocol.io",
    "agentskills.io",
    "code.claude.com",
    "claude.com",
}
ALLOWED_GITHUB_PREFIX = "/AnchorGenius"
SERVER_URL = "https://anchorgenius.com/mcp"
LISTING_URLS = [
    "homepage",
    "repository",
    "documentationUrl",
    "supportUrl",
    "privacyPolicyUrl",
    "termsOfServiceUrl",
]
SECRET_PATTERNS = [
    ("api key sk-", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("AnchorGenius token", re.compile(r"\bag_[A-Za-z0-9]{16,}")),
    ("bearer token", re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{20,}")),
    ("GitHub token", re.compile(r"\b(?:ghp|gho|ghs|ghu|github_pat)_[A-Za-z0-9_]{20,}")),
    ("AWS key id", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("e-mail address", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")),
]
RULES = {
    "R01": "JSON file missing or not valid JSON",
    "R02": "plugin.json required field missing or wrong",
    "R03": "marketplace.json required field missing or wrong",
    "R04": ".mcp.json is not exactly the one AnchorGenius server",
    "R05": "name or version differs between the manifests",
    "R06": "skill file missing, or frontmatter lacks name or description",
    "R07": "skill name differs from its folder or breaks the name pattern",
    "R08": "skill description longer than 1024 characters",
    "R09": "skill body longer than 500 lines",
    "R10": "URL is not https or not on an allowed host",
    "R11": "README missing or shorter than 40 words",
    "R12": "bin/ folder or root CLAUDE.md present",
    "R13": "secret pattern found",
    "R14": "icon missing, not a square PNG, or too large",
    "R15": "forbidden file (symlink, system file, oversize text file or too many files)",
    "R16": "README lacks an install line or the sign-in step",
}


def load_json(path, errors):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(("R01", f"{path.name}: file missing"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        errors.append(("R01", f"{path.name}: {exc}"))
    return None


def is_text(value):
    return isinstance(value, str) and value.strip() != ""


def check_plugin(plugin, errors):
    if not isinstance(plugin, dict):
        errors.append(("R02", "plugin.json is not an object"))
        return
    for key in ("name", "version", "description", "license", "icon"):
        if not is_text(plugin.get(key)):
            errors.append(("R02", f"plugin.json: {key} missing"))
    author = plugin.get("author")
    if not isinstance(author, dict) or not is_text(author.get("name")):
        errors.append(("R02", "plugin.json: author.name missing"))
    if isinstance(plugin.get("name"), str) and not NAME_RE.match(plugin["name"]):
        errors.append(("R02", "plugin.json: name breaks the kebab-case pattern"))
    if isinstance(plugin.get("version"), str) and not re.match(r"^\d+\.\d+\.\d+$", plugin["version"]):
        errors.append(("R02", "plugin.json: version is not semver"))
    if plugin.get("license") != "MIT":
        errors.append(("R02", "plugin.json: license must be MIT"))
    if plugin.get("icon") != "./icon.png":
        errors.append(("R02", "plugin.json: icon must be ./icon.png"))
    for key in LISTING_URLS:
        value = plugin.get(key)
        if not (isinstance(value, str) and value.startswith("https://")):
            errors.append(("R02", f"plugin.json: {key} must be an https URL"))
    keywords = plugin.get("keywords")
    if not (isinstance(keywords, list) and keywords and all(is_text(k) for k in keywords)):
        errors.append(("R02", "plugin.json: keywords must be a list of strings"))


def check_marketplace(market, errors):
    if not isinstance(market, dict):
        errors.append(("R03", "marketplace.json is not an object"))
        return
    if not is_text(market.get("name")):
        errors.append(("R03", "marketplace.json: name missing"))
    owner = market.get("owner")
    if not isinstance(owner, dict) or not is_text(owner.get("name")):
        errors.append(("R03", "marketplace.json: owner.name missing"))
    plugins = market.get("plugins")
    if not (isinstance(plugins, list) and len(plugins) == 1 and isinstance(plugins[0], dict)):
        errors.append(("R03", "marketplace.json: plugins must hold exactly one entry"))
        return
    entry = plugins[0]
    if not is_text(entry.get("name")):
        errors.append(("R03", "marketplace.json: plugin entry name missing"))
    if entry.get("source") != "./":
        errors.append(("R03", "marketplace.json: plugin entry source must be ./"))
    if not is_text(entry.get("description")):
        errors.append(("R03", "marketplace.json: plugin entry description missing"))
    if "version" in entry:
        errors.append(("R03", "marketplace.json: the plugin entry must not set version (plugin.json owns it)"))


def check_agreement(plugin, market, errors):
    if not (isinstance(plugin, dict) and isinstance(market, dict)):
        return
    plugins = market.get("plugins")
    entry = plugins[0] if isinstance(plugins, list) and plugins and isinstance(plugins[0], dict) else {}
    names = {
        "plugin.json name": plugin.get("name"),
        "marketplace name": market.get("name"),
        "marketplace entry name": entry.get("name"),
    }
    if len(set(names.values())) != 1:
        errors.append(("R05", f"names differ: {names}"))
    meta = market.get("metadata") if isinstance(market.get("metadata"), dict) else {}
    versions = {"plugin.json version": plugin.get("version"), "marketplace metadata.version": meta.get("version")}
    if len(set(versions.values())) != 1:
        errors.append(("R05", f"versions differ: {versions}"))
    if plugin.get("author") != market.get("owner"):
        errors.append(("R05", "plugin.json author differs from marketplace owner"))
    if plugin.get("description") != entry.get("description"):
        errors.append(("R05", "plugin.json description differs from the marketplace entry description"))


def check_mcp(mcp, errors):
    expected = {"mcpServers": {"anchorgenius": {"type": "http", "url": SERVER_URL}}}
    if mcp is not None and mcp != expected:
        errors.append(("R04", f".mcp.json must be exactly {json.dumps(expected)}"))


def parse_frontmatter(text):
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            meta = {}
            for line in lines[1:i]:
                m = re.match(r"^([A-Za-z][A-Za-z0-9_-]*):\s*(.*)$", line)
                if m:
                    value = m.group(2).strip()
                    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                        value = value[1:-1]
                    meta[m.group(1)] = value
            return meta, "\n".join(lines[i + 1:])
    return None, text


def check_skill(root, errors):
    skills_dir = root / "skills"
    folders = sorted(p for p in skills_dir.iterdir() if p.is_dir()) if skills_dir.is_dir() else []
    if not folders:
        errors.append(("R06", "no skill folder under skills/"))
        return
    for folder in folders:
        path = folder / "SKILL.md"
        if not path.is_file():
            errors.append(("R06", f"{folder.name}: SKILL.md missing"))
            continue
        meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
        if not meta or not meta.get("name") or not meta.get("description"):
            errors.append(("R06", f"{folder.name}: frontmatter needs name and description"))
            continue
        name = meta["name"]
        if name != folder.name or not NAME_RE.match(name) or len(name) > 64:
            errors.append(("R07", f"{folder.name}: name {name!r} must equal the folder and match the pattern (max 64)"))
        if len(meta["description"]) > 1024:
            errors.append(("R08", f"{folder.name}: description has {len(meta['description'])} characters"))
        if len(body.strip("\n").split("\n")) > 500:
            errors.append(("R09", f"{folder.name}: body has more than 500 lines"))


def host_allowed(url):
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        return False
    host = parsed.hostname.lower()
    if host in ALLOWED_HOSTS:
        return True
    if host == "github.com":
        path = parsed.path
        return path == ALLOWED_GITHUB_PREFIX or path.startswith(ALLOWED_GITHUB_PREFIX + "/")
    return False


def walk_files(root):
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if path.is_symlink() or path.is_file():
            yield path


def check_files(root, errors):
    files = list(walk_files(root))
    if len(files) > 512:
        errors.append(("R15", f"{len(files)} files, the limit is 512"))
    for path in files:
        rel = path.relative_to(root).as_posix()
        if path.is_symlink():
            errors.append(("R15", f"{rel}: symbolic link"))
            continue
        if path.name in {".DS_Store", "Thumbs.db", "desktop.ini"}:
            errors.append(("R15", f"{rel}: system file"))
            continue
        ext = path.suffix.lower()
        size = path.stat().st_size
        if ext in IMAGE_EXT:
            continue
        if size > 256 * 1024:
            errors.append(("R15", f"{rel}: {size} bytes, text files stay under 256 KiB"))
            continue
        if ext not in TEXT_EXT:
            errors.append(("R15", f"{rel}: file type {ext!r} is not allowed"))
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(("R15", f"{rel}: not UTF-8 text"))
            continue
        for url in URL_RE.findall(text):
            url = url.rstrip(".,;:!?")
            if not host_allowed(url):
                errors.append(("R10", f"{rel}: URL not allowed: {url}"))
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(("R13", f"{rel}: looks like a {label}"))


def check_layout(root, errors):
    if (root / "bin").exists():
        errors.append(("R12", "bin/ exists"))
    if (root / "CLAUDE.md").exists():
        errors.append(("R12", "CLAUDE.md exists at the root"))


def readme_words(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    return len(re.findall(r"\S+", text))


def check_readme(root, errors):
    path = root / "README.md"
    if not path.is_file():
        errors.append(("R11", "README.md missing"))
        return
    text = path.read_text(encoding="utf-8")
    words = readme_words(text)
    if words < 40:
        errors.append(("R11", f"README.md has {words} words outside code blocks, the minimum is 40"))
    for needle in ("/plugin marketplace add AnchorGenius/skills", "/plugin install anchorgenius@anchorgenius", "/mcp"):
        if needle not in text:
            errors.append(("R16", f"README.md lacks {needle!r}"))


def png_size(path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", data[16:24])


def check_icon(root, errors):
    path = root / "icon.png"
    if not path.is_file():
        errors.append(("R14", "icon.png missing"))
        return
    size = png_size(path)
    if size is None:
        errors.append(("R14", "icon.png is not a PNG"))
    elif size[0] != size[1] or not 48 <= size[0] <= 4096:
        errors.append(("R14", f"icon.png is {size[0]}x{size[1]}, it must be square and 48 to 4096 px"))
    if path.stat().st_size > 5 * 1024 * 1024:
        errors.append(("R14", "icon.png is larger than 5 MiB"))


def validate(root):
    errors = []
    plugin = load_json(root / ".claude-plugin" / "plugin.json", errors)
    market = load_json(root / ".claude-plugin" / "marketplace.json", errors)
    mcp = load_json(root / ".mcp.json", errors)
    check_plugin(plugin, errors)
    check_marketplace(market, errors)
    check_mcp(mcp, errors)
    check_agreement(plugin, market, errors)
    check_skill(root, errors)
    check_files(root, errors)
    check_layout(root, errors)
    check_readme(root, errors)
    check_icon(root, errors)
    return errors


def edit_json(path, fn):
    data = json.loads(path.read_text(encoding="utf-8"))
    fn(data)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def replace_in(path, old, new):
    text = path.read_text(encoding="utf-8")
    if old not in text:
        raise AssertionError(f"self-test setup: {old!r} not found in {path.name}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def mutations():
    pj = ".claude-plugin/plugin.json"
    mj = ".claude-plugin/marketplace.json"
    sk = "skills/get-started/SKILL.md"

    def rm(rel):
        return lambda r: (r / rel).unlink()

    def write_file(rel, text):
        def run(r):
            (r / rel).parent.mkdir(parents=True, exist_ok=True)
            (r / rel).write_text(text, encoding="utf-8")
        return run

    def rename_skill_folder(r):
        (r / "skills" / "get-started").rename(r / "skills" / "other")

    def pop_key(rel, key):
        return lambda r: edit_json(r / rel, lambda d: d.pop(key))

    def set_key(rel, key, value):
        return lambda r: edit_json(r / rel, lambda d: d.__setitem__(key, value))

    def symlink(r):
        (r / "link.md").symlink_to(r / "README.md")

    def big_file(r):
        (r / "big.md").write_text("x" * (257 * 1024), encoding="utf-8")

    def square_to_wide(r):
        data = bytearray((r / "icon.png").read_bytes())
        data[16:24] = struct.pack(">II", 512, 256)
        (r / "icon.png").write_bytes(bytes(data))

    def long_body(r):
        with (r / sk).open("a", encoding="utf-8") as fh:
            fh.write("line\n" * 600)

    def long_description(r):
        replace_in(r / sk, 'description: "', 'description: "' + "word " * 220)

    def short_readme(r):
        (r / "README.md").write_text(
            "# Title\n\nToo short.\n\n/plugin marketplace add AnchorGenius/skills\n/plugin install anchorgenius@anchorgenius\n/mcp\n",
            encoding="utf-8",
        )

    def drop_install(r):
        replace_in(r / "README.md", "/plugin install anchorgenius@anchorgenius", "install it")

    return [
        ("R01", write_file(pj, "{ not json")),
        ("R01", rm(".mcp.json")),
        ("R02", pop_key(pj, "version")),
        ("R02", pop_key(pj, "privacyPolicyUrl")),
        ("R02", set_key(pj, "supportUrl", "http" + "://anchorgenius.com/support")),
        ("R02", set_key(pj, "license", "GPL-3.0")),
        ("R03", pop_key(mj, "owner")),
        ("R03", lambda r: edit_json(r / mj, lambda d: d["plugins"][0].__setitem__("source", "./sub"))),
        ("R03", lambda r: edit_json(r / mj, lambda d: d["plugins"][0].__setitem__("version", "1.0.0"))),
        ("R04", set_key(".mcp.json", "mcpServers", {"anchorgenius": {"type": "http", "url": "https://anchorgenius.com/mcp/"}})),
        ("R04", set_key(".mcp.json", "mcpServers", {"anchorgenius": {"type": "http", "url": SERVER_URL, "headers": {"X-Test": "1"}}})),
        ("R05", set_key(pj, "version", "1.0.1")),
        ("R05", lambda r: edit_json(r / mj, lambda d: d.__setitem__("name", "other"))),
        ("R06", rm(sk)),
        ("R06", lambda r: replace_in(r / sk, "name: get-started\n", "")),
        ("R07", rename_skill_folder),
        ("R08", long_description),
        ("R09", long_body),
        ("R10", lambda r: replace_in(r / "README.md", "https://anchorgenius.com/privacy", "http" + "://anchorgenius.com/docs")),
        ("R10", lambda r: replace_in(r / "README.md", "https://anchorgenius.com/privacy", "https" + "://example.com/docs")),
        ("R10", lambda r: replace_in(r / "README.md", "https://anchorgenius.com/privacy", "https" + "://github.com/other/repo")),
        ("R11", short_readme),
        ("R11", rm("README.md")),
        ("R12", write_file("CLAUDE.md", "# Notes\n")),
        ("R12", write_file("bin/tool", "x\n")),
        ("R13", write_file("notes.md", "key sk-" + "abcdefghijklmnopqrstuvwxyz0123456789\n")),
        ("R13", write_file("notes.md", "token ag_" + "abcdefghijklmnopqrstuvwxyz0123456789\n")),
        ("R13", write_file("notes.md", "write to person" + "@" + "example.org\n")),
        ("R14", rm("icon.png")),
        ("R14", square_to_wide),
        ("R15", symlink),
        ("R15", big_file),
        ("R15", write_file(".DS_Store", "x")),
        ("R15", write_file("data.bin", "x")),
        ("R16", drop_install),
    ]


def self_test():
    source = Path(__file__).resolve().parent.parent
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "base"
        shutil.copytree(source, base, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        baseline = validate(base)
        if baseline:
            failures.append(f"baseline has findings: {baseline}")
        seen = set()
        for number, (rule, mutate) in enumerate(mutations()):
            work = Path(tmp) / f"case{number}"
            shutil.copytree(base, work, symlinks=True)
            mutate(work)
            found = {code for code, _ in validate(work)}
            seen.add(rule)
            if rule not in found:
                failures.append(f"case {number}: rule {rule} did not fire, got {sorted(found)}")
        missing = set(RULES) - seen
        if missing:
            failures.append(f"no self-test case for {sorted(missing)}")
    for line in failures:
        print("SELF-TEST FAIL:", line)
    if failures:
        return 1
    print(f"self-test passed: {len(mutations())} cases, {len(RULES)} rules")
    return 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    root = Path(__file__).resolve().parent.parent
    errors = validate(root)
    for code, message in errors:
        print(f"{code} {message}")
    if errors:
        print(f"validation failed: {len(errors)} finding(s)")
        return 1
    print("validation passed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
