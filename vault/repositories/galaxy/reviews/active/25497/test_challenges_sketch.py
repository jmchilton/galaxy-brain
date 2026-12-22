import json
import pytest
import requests
from galaxy.tool_util.deps.container_resolvers import ResolutionCache
from galaxy.tool_util.deps.container_resolvers.mulled import targets_to_mulled_name, CachedMulledSingularityContainerResolver
from galaxy.tool_util.deps.dependencies import AppInfo, ToolInfo
from galaxy.tool_util.deps.requirements import ToolRequirement
from galaxy.tool_util.deps.mulled import util
from galaxy.tool_util.deps.mulled.util import build_target, find_remote_mulled_name, v2_image_name

class QuaySession(requests.Session):
    """Serve Quay repository and manifest responses; platforms=None is a single-arch manifest."""
    def __init__(self, tags):
        super().__init__()
        self.tags = tags
        self.manifest_requests = []
    def get(self, url, **kwargs):
        r = requests.Response(); r.status_code = 200
        if "/manifest/" in url:
            tag = url.rsplit("/", 1)[1]; self.manifest_requests.append(tag)
            p = self.tags[tag]
            data = {"is_manifest_list": p is not None, "manifest_data": json.dumps({"manifests": [{"platform": {"os": "linux", "architecture": a}} for a in p or []]})}
        else:
            data = {"tags": {t: {"manifest_digest": t} for t in self.tags}}
        r._content = json.dumps(data).encode()
        return r

NG = {"0.2.6--0": None, "0.2.7--h9a82719_3": None, "0.2.7--h3be2455_12": ["amd64"], "0.2.7--h3be2455_12-amd64": None, "0.2.7--h84a7dbf_12": ["arm64"], "0.2.7--h84a7dbf_12-arm64": None}

@pytest.fixture(autouse=True)
def repos(monkeypatch):
    monkeypatch.setattr(util, "quay_repositories", lambda ns: ["ngmlr", v2_image_name(T2).split(":")[0]])
T2 = [build_target("bwa", version="0.7.17"), build_target("samtools", version="1.17")]

@pytest.mark.parametrize("platform,expected", [("linux/amd64", "ngmlr:0.2.7--h3be2455_12"), ("linux/arm64", "ngmlr:0.2.7--h84a7dbf_12")])
def test_resolves(platform, expected):
    m = find_remote_mulled_name([build_target("ngmlr", version="0.2.7")], "biocontainers", resolution_cache=ResolutionCache(), session=QuaySession(NG), target_platform=platform)
    assert m.name == expected

def test_other_versions_not_inspected():
    s = QuaySession(NG)
    find_remote_mulled_name([build_target("ngmlr", version="0.2.7")], "biocontainers", resolution_cache=ResolutionCache(), session=s, target_platform="linux/amd64")
    assert "0.2.6--0" not in s.manifest_requests

def test_single_arch_cached():
    s = QuaySession(NG); rc = ResolutionCache()
    for _ in range(2):
        find_remote_mulled_name([build_target("ngmlr", version="0.2.7")], "biocontainers", resolution_cache=rc, session=s, target_platform="linux/amd64")
    assert len(s.manifest_requests) == len(set(s.manifest_requests))

def test_two_platforms_share_cache():
    rc = ResolutionCache(); rc.mulled_resolution_cache = None
    import tempfile
    from beaker.cache import CacheManager
    rc.mulled_resolution_cache = CacheManager(type="memory").get_cache("x")
    r = [targets_to_mulled_name([build_target("ngmlr", version="0.2.7")], "v2", "biocontainers", resolution_cache=rc, session=QuaySession(NG), target_platform=p) for p in ("linux/amd64", "linux/arm64")]
    assert r == ["ngmlr:0.2.7--h3be2455_12", "ngmlr:0.2.7--h84a7dbf_12"]

@pytest.mark.parametrize("platform,sfx", [("linux/amd64", "amd64"), ("linux/arm64", "arm64")])
def test_multi(platform, sfx, tmp_path):
    repo, vh = v2_image_name(T2).split(":")
    s = QuaySession({f"{vh}-0-amd64": None, f"{vh}-0-arm64": None})
    m = find_remote_mulled_name(T2, "biocontainers", resolution_cache=ResolutionCache(), session=s, target_platform=platform)
    assert m.name == f"{repo}:{vh}-0-{sfx}"
    for x in ("amd64", "arm64"): (tmp_path / f"{repo}:{vh}-0-{x}").touch()
    r = CachedMulledSingularityContainerResolver(app_info=AppInfo(container_image_cache_path=str(tmp_path)), cache_directory=str(tmp_path), target_platform=platform)
    d = r.resolve(enabled_container_types=["singularity"], tool_info=ToolInfo(requirements=[ToolRequirement(name=t.package, version=t.version, type="package") for t in T2]))
    assert d.identifier.endswith(f"-0-{sfx}")

def test_metadata_failure_arm64(monkeypatch):
    s = QuaySession(NG)
    monkeypatch.setattr(util, "mulled_tags_for", lambda *a, **k: ["0.2.7--h9a82719_3"])
    def boom(*a, **k): raise requests.ConnectionError()
    monkeypatch.setattr(util, "quay_tag_metadata", boom)
    assert find_remote_mulled_name([build_target("ngmlr", version="0.2.7")], "biocontainers", resolution_cache=ResolutionCache(), session=s, target_platform="linux/arm64") is None

@pytest.mark.parametrize("machine,b", [("x86_64", "h3be2455"), ("aarch64", "h84a7dbf")])
def test_host_default(monkeypatch, machine, b):
    monkeypatch.setattr(util._platform_module, "machine", lambda: machine)
    m = find_remote_mulled_name([build_target("ngmlr", version="0.2.7")], "biocontainers", resolution_cache=ResolutionCache(), session=QuaySession(NG))
    assert b in m.name
