"""Publish only the shop collector's recent, connection-tested public configs."""
import base64
import hashlib
import json
from pathlib import Path
import re
import tempfile
import time
import urllib.request

SOURCE_URL = "https://mhxbot.sashabikee.ir/lord/v1/feed"
OUTPUTS = ("feed.json", "configs.txt", "base64.txt", "status.json")


def validated_feed(value, now=None):
    now = int(time.time()) if now is None else now
    if not isinstance(value, dict) or type(value.get("version")) is not int or value["version"] != 1:
        raise ValueError("unsupported feed")
    items = value.get("configs")
    if not isinstance(items, list) or len(items) > 500:
        raise ValueError("feed size")
    configs = []
    seen = set()
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("config shape")
        uri, ident, latency, updated, name = (item.get(k) for k in ("uri", "id", "latency_ms", "updated", "name"))
        if not isinstance(uri, str) or len(uri) > 8192 or not re.fullmatch(r"(?:vless|vmess|trojan|ss)://\S+", uri):
            raise ValueError("config protocol")
        if not isinstance(ident, str) or ident != hashlib.sha256(uri.encode()).hexdigest()[:32] or ident in seen:
            raise ValueError("config identity")
        if type(latency) is not int or not 0 <= latency <= 7000:
            raise ValueError("connection test evidence")
        if type(updated) is not int or updated > now + 300 or updated <= 0:
            raise ValueError("config time")
        if not isinstance(name, str) or len(name) > 512:
            raise ValueError("config name")
        seen.add(ident)
        if updated < now - 86400:
            continue
        configs.append(dict(id=ident, uri=uri, name=name or "Lord", latency_ms=latency, updated=updated))
    configs.sort(key=lambda item: (-item["updated"], item["id"]))
    return dict(version=1, configs=configs)


def write_snapshot(value, directory, now=None):
    feed = validated_feed(value, now)
    raw = "\n".join(item["uri"] for item in feed["configs"])
    if raw:
        raw += "\n"
    status = dict(count=len(feed["configs"]), latest_test_unix=max((item["updated"] for item in feed["configs"]), default=0), source="bot-connection-test")
    payloads = {
        "feed.json": json.dumps(feed, ensure_ascii=False, separators=(",", ":")).encode(),
        "configs.txt": raw.encode(),
        "base64.txt": base64.b64encode(raw.encode()) + b"\n",
        "status.json": (json.dumps(status, indent=2) + "\n").encode(),
    }
    if len(payloads["feed.json"]) > 2_000_000:
        raise ValueError("feed too large for app")
    root = Path(directory)
    with tempfile.TemporaryDirectory(prefix=".publish-", dir=root) as temporary:
        temporary = Path(temporary)
        for name, content in payloads.items():
            (temporary / name).write_bytes(content)
        for name in OUTPUTS:
            (temporary / name).replace(root / name)
    return status["count"]


def fetch_bytes(url, limit=1_000_000):
    request = urllib.request.Request(url, headers={"User-Agent": "Lord-Public-Feed/1"})
    with urllib.request.urlopen(request, timeout=20) as response:
        raw = response.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("source size")
    return raw


def publish_personal(directory, fetch=fetch_bytes):
    origin = "https://mhxbot.sashabikee.ir"
    manifest = json.loads(fetch(origin + "/lord/v1/public-subscriptions"))
    if not isinstance(manifest, dict) or manifest.get("version") != 1:
        raise ValueError("personal manifest")
    items = manifest.get("subscriptions")
    if not isinstance(items, list) or len(items) > 2000:
        raise ValueError("personal capacity")
    root = Path(directory).resolve() / "personal"
    if root.is_symlink():
        raise ValueError("personal directory")
    payloads = {}
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("personal item")
        ident, revision = item.get("id"), item.get("revision")
        if not isinstance(ident, str) or not re.fullmatch(r"[a-f0-9]{32}", ident) or ident in payloads:
            raise ValueError("personal identity")
        if not isinstance(revision, str) or not re.fullmatch(r"[a-f0-9]{64}", revision):
            raise ValueError("personal revision")
        target = root / (ident + ".txt")
        if target.is_symlink():
            raise ValueError("personal file")
        raw = target.read_bytes() if target.exists() else b""
        if hashlib.sha256(raw).hexdigest() != revision:
            raw = fetch(origin + "/lord/public/" + ident + ".txt")
        if hashlib.sha256(raw).hexdigest() != revision:
            raise ValueError("personal content revision")
        lines = base64.b64decode(raw.strip(), validate=True).decode().splitlines()
        if not 1 <= len(lines) <= 50 or any(len(line) > 8192 or not re.fullmatch(r"(?:vless|vmess|trojan|ss)://\S+", line) for line in lines):
            raise ValueError("personal content")
        payloads[ident] = raw
    # Validate every download before changing any generated file.
    root.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".publish-", dir=root.parent) as temporary:
        for ident, raw in payloads.items():
            source = Path(temporary) / (ident + ".txt")
            source.write_bytes(raw)
            source.replace(root / source.name)
    for target in root.iterdir():
        if re.fullmatch(r"[a-f0-9]{32}\.txt", target.name) and target.stem not in payloads:
            if target.is_symlink() or target.resolve().parent != root.resolve():
                raise ValueError("personal removal path")
            target.unlink()
    return len(payloads)


def main():
    request = urllib.request.Request(SOURCE_URL, headers={"Accept": "application/json", "User-Agent": "Lord-Public-Feed/1"})
    with urllib.request.urlopen(request, timeout=20) as response:
        raw = response.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("source too large")
    count = write_snapshot(json.loads(raw), Path(__file__).resolve().parent)
    print("Published connection-tested configs:", count)
    print("Personal subscriptions:", publish_personal(Path(__file__).resolve().parent))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        # Never print config URIs, response bodies, or credentials in Actions logs.
        raise SystemExit("Publish failed: " + type(error).__name__) from None
