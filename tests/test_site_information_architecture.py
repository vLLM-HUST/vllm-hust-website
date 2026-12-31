import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE_JS = (ROOT / "assets" / "site.js").read_text(encoding="utf-8")
SITE_CSS = (ROOT / "assets" / "site.css").read_text(encoding="utf-8")
HOME = (ROOT / "index.html").read_text(encoding="utf-8")
HOME_CSS = (ROOT / "assets" / "home.css").read_text(encoding="utf-8")


def test_labels_titles_and_footer_use_bilingual_public_copy() -> None:
    assert "navPlugins: 'MOD catalog'" in SITE_JS
    assert "navPlugins: 'MOD 目录'" in SITE_JS
    assert "navContributors: '贡献者'" in SITE_JS
    assert "navMembers: 'Organization members'" in SITE_JS
    for name in (
        "index.html",
        "bonus.html",
        "b0-b1.html",
        "dataset-introductions.html",
        "serving-plan.html",
    ):
        assert f"'{name}':" in SITE_JS
        assert any(
            f'class="{footer}"' in (ROOT / name).read_text()
            for footer in ("site-footer", "execution-footer")
        )
    for title in (
        "Inference Engine for Domestic Compute",
        "B0/B1 results",
        "Designated dataset tests",
    ):
        assert title in SITE_JS
    assert "footerNavigation: '页脚导航'" in SITE_JS
    assert "plugin availability alone is not proof" not in HOME


def test_engine_explains_mod_first_focus_and_two_supporting_forks() -> None:
    assert "vLLM 与昇腾分支为 MOD 优化提供引擎适配。" in HOME
    assert "The vLLM and Ascend forks support MOD optimizations." in HOME
    section = HOME.split('id="stack"', 1)[1].split('id="ecosystem"', 1)[0]
    for repo in ("vllm-hust", "vllm-ascend-hust"):
        assert f'href="https://github.com/vLLM-HUST/{repo}"' in section
    assert 'href="./plugins.html#plugin-catalog"' in section
    assert 'href="./mod-results.html"' not in section
    assert "SINGLE · COMBINATION · COMPATIBILITY" not in section
    archive = (ROOT / "ecosystem-archive.html").read_text(encoding="utf-8")
    assert "https://github.com/vLLM-HUST/llm-workloads-and-benchmarks" in archive
    assert "gennova" not in HOME.lower()
    assert "Independent inference engine" not in HOME
    assert "独立的推理引擎" not in HOME


def test_homepage_credits_the_group_in_static_bilingual_copy() -> None:
    data = HOME.split('<script type="application/ld+json">', 1)[1].split("</script>", 1)
    group = json.loads(data[0])["maintainer"]
    assert group["@id"] == "https://me.sage.org.ai/team.html#research-group"
    assert group["url"] == "https://me.sage.org.ai/team.html"
    byline = HOME.split('id="home-maintainer"', 1)[1].split("</p>", 1)[0]
    research = HOME.split('id="group-research"', 1)[1].split("</div>", 1)[0]
    for lang, key in (("en", "name"), ("zh-CN", "alternateName")):
        credit = byline.split(f'<span lang="{lang}">', 1)[1].split("</span>", 1)[0]
        assert f'<a href="{group["url"]}">{group[key]}</a>' in credit
        copy = research.split(f'<p lang="{lang}">', 1)[1].split("</p>", 1)[0]
        assert group[key] in copy
        assert all(name in copy for name in ("CGCL", "vLLM-HUST", "BidKV", "LatchMoE"))


def test_performance_navigation_keeps_three_steps_and_separate_bonus() -> None:
    groups = SITE_JS.split("const NAV_GROUPS =", 1)[1].split("function navLink", 1)[0]
    performance = groups.split("id: 'performance'", 1)[1].split("id: 'community'", 1)[0]
    assert (
        "pages: ['dataset-entrypoints', 'dataset-standard', 'dataset-validation', 'leaderboard-v2', 'test-plan', 'b0-b1', 'serving-plan', 'bonus']"
        in performance
    )
    assert (
        performance.index("./dataset-introductions.html")
        < performance.index("./b0-b1.html")
        < performance.index("./serving-plan.html")
        < performance.index("./bonus.html")
    )
    assert groups.count("id:") == 4
    for name in ("products", "community", "resources"):
        assert f"id: '{name}'" in groups
    assert "id: 'engine'" not in groups
    assert "navLink('engine', './engine.html', 'navEngine')" not in SITE_JS
    assert "['engine', './engine.html', 'navEngine']" in groups
    assert (ROOT / "engine.html").is_file()
    for old in ("leaderboard-runs.html", "dataset-validation.html"):
        assert old not in performance
    for section in ("products", "stack"):
        href = "./index.html" if section == "products" else f"./index.html#{section}"
        if section != "stack":
            assert href not in groups
            assert 'class="brand-link" href="./index.html"' in HOME
        assert f'id="{section}"' in HOME
    assert "const MOD_LINK = ['plugins', './plugins.html', 'navPlugins']" in SITE_JS
    for name in (
        "achievements",
        "news",
        "members",
        "contributors",
        "conferences",
        "courses",
        "resources",
        "versions",
        "issues",
        "plugins",
        "ecosystem-archive",
    ):
        assert 'content="noindex, follow"' not in (ROOT / f"{name}.html").read_text()


def test_resources_navigation_lists_two_distinct_verified_cluster_frontends() -> None:
    page = (ROOT / "resources.html").read_text(encoding="utf-8")

    assert 'data-page="resources"' in page
    assert "两个私有云昇腾 910B2 集群" in page
    assert 'class="content-panel resources-intro"' not in page
    assert "2 台 RDMA 互联的 8 卡机器，合计 16 张昇腾 910B2" in page
    assert "4 台 RDMA 互联的 8 卡机器，合计 32 张昇腾 910B2" in page
    assert "48 张昇腾 910B2" in page
    assert "数十张" not in page
    for cluster in (9443, 9450):
        assert (
            f"https://coder-{cluster}.sage.org.ai/login?redirect=%2Fworkspaces%3Ffilter%3D"
            in page
        )
    assert "coder.sage.org.ai:" not in page
    assert "· port " not in page and "端口" not in page


def test_current_results_and_guide_are_in_shared_navigation() -> None:
    assert (
        "['dataset-entrypoints', './dataset-introductions.html', 'navDatasetGuide']"
        in SITE_JS
    )
    assert "['b0-b1', './b0-b1.html', 'navComparison']" in SITE_JS


def test_benchmark_pages_share_the_ordered_workflow() -> None:
    for name in (
        "dataset-introductions.html",
        "b0-b1.html",
        "serving-plan.html",
        "leaderboard-runs.html",
        "dataset-validation.html",
    ):
        text = (ROOT / name).read_text()
        assert 'class="benchmark-tabs"' in text
        for href in ("dataset-introductions.html", "b0-b1.html", "serving-plan.html"):
            assert f'href="./{href}"' in text


def test_brand_always_returns_home_and_workflow_marks_current_page() -> None:
    import re

    for page in ROOT.glob("*.html"):
        brand = re.search(r'<a\b[^>]*class="brand-link"[^>]*>', page.read_text())
        assert brand and 'href="./index.html"' in brand.group(), page.name
    assert "3. Capacity & cost" in SITE_JS
    assert "3. 产能与成本" in SITE_JS
    assert "function updateNavigationState()" in SITE_JS
    assert "window.addEventListener('hashchange', updateNavigationState)" in SITE_JS
    assert "normalizePath(target.pathname) === pathname" in SITE_JS
    assert "link.removeAttribute('aria-current')" in SITE_JS
    assert '.benchmark-tabs a[aria-current="page"]' in SITE_CSS


def test_every_public_page_has_a_cache_safe_static_ecosystem_navigation_entry() -> None:
    for name in (
        "ecosystem-archive.html",
        "leaderboard-runs.html",
        "achievements.html",
        "contributors.html",
        "members.html",
        "archive.html",
        "courses.html",
        "versions.html",
        "plugins.html",
    ):
        text = (ROOT / name).read_text(encoding="utf-8")
        assert 'id="nav-plugins"' in text, name
        assert 'href="./plugins.html">MOD catalog</a>' in text, name
        assert "assets/site.js?v=public-audit-20261101" in text, name
    assert "page === 'plugins' ? ' nav-plugin-link'" in SITE_JS


def test_mobile_navigation_uses_compact_accessible_disclosure() -> None:
    assert "button.setAttribute('aria-controls', links.id)" in SITE_JS
    assert "button.setAttribute('aria-expanded', 'false')" in SITE_JS
    assert "event.key !== 'Escape'" in SITE_JS
    assert ".site-nav.enhanced.nav-open .nav-links" in SITE_CSS
    assert "min-height: 64px;" in SITE_CSS
    assert "min-height: 160px;" not in HOME_CSS


def test_homepage_section_index_links_to_existing_primary_sections() -> None:
    navigation = HOME.split('<nav class="home-section-nav"', 1)[1].split("</nav>", 1)[0]
    for section_id in ("applications", "products", "stack", "ecosystem"):
        assert f'href="#{section_id}"' in navigation
        assert f'id="{section_id}"' in HOME
    assert ".home-section-nav a:focus-visible" in HOME_CSS
    assert 'id="projects"' not in HOME
    assert "./index.html#projects" not in SITE_JS
    archive = (ROOT / "ecosystem-archive.html").read_text(encoding="utf-8")
    assert 'id="projects"' in archive
    assert "location.replace('./ecosystem-archive.html#projects')" in HOME


def test_homepage_leads_with_engine_and_mod_positioning() -> None:
    assert "LLM inference and MODs for domestic accelerators." in HOME
    assert "面向国产算力的大模型推理引擎与 MOD 生态。" in HOME
    assert (
        "Each MOD lists its activation records and measured results separately." in HOME
    )
    assert "目录为每个 MOD 分别列出启用记录与实测结果。" in HOME


def test_shared_directory_footer_and_versions_shell_are_site_wide() -> None:
    assert "function renderFooter()" in SITE_JS
    assert "site-directory-links" in SITE_JS
    assert ".site-directory-inner" in SITE_CSS

    versions = (ROOT / "versions.html").read_text(encoding="utf-8")
    assert 'data-page="versions"' in versions
    assert 'class="site-nav"' in versions
    assert 'class="site-footer"' in versions
    assert "assets/site.css?v=benchmarks-ia-20261003" in versions
    assert "assets/site.js?v=public-audit-20261101" in versions
    assert "assets/versions.css?v=0.3.7" in versions


def test_all_public_pages_use_the_same_shared_shell_release() -> None:
    pages = (
        "ecosystem-archive.html",
        "leaderboard-runs.html",
        "achievements.html",
        "contributors.html",
        "members.html",
        "archive.html",
        "courses.html",
        "versions.html",
        "resources.html",
        "plugins.html",
    )
    for name in pages:
        text = (ROOT / name).read_text(encoding="utf-8")
        assert "assets/site.css?v=benchmarks-ia-20261003" in text
        assert "assets/site.js?v=public-audit-20261101" in text
        if name not in ("ecosystem-archive.html", "versions.html"):
            assert "assets/subpages.css?v=site-structure-20260816" in text


def test_ecosystem_page_marks_entry_point_standard_as_legacy() -> None:
    page = (ROOT / "plugins.html").read_text(encoding="utf-8")
    standard = (ROOT / "docs" / "PLUGIN_STANDARD.md").read_text(encoding="utf-8")

    assert 'id="plugin-standard"' in page
    assert 'href="#plugin-standard"' in page
    assert 'href="#plugin-catalog"' in page
    assert "TRANSITION" in page
    assert "Domain contracts first; bundles second." in page
    assert "former entry-point-based Plugin Standard 1.0" in page
    assert "Manifest `0.3`" in standard
    assert "`0.3-experimental` remain readable migration inputs" in standard
    assert "Connector and policy compatibility" in page
    assert "Zero typed providers retain legacy auto-discovery" in page
    assert "explicit victim_selector_plugin must select exactly one" in page
    assert "Platform, operator, and model-runner materializers remain pending" in page
    assert "explicit ordered composition" in page
    assert "declared HMA, piecewise, and cache-layout capabilities" in page
    assert "API-plane telemetry components" in page
    assert "Conflicting ordered layouts fail before import" in page
    assert "KVTransferConfig keeps typed and legacy paths mutually exclusive" in page
    assert "forwards recovery lifecycle signals" in page
    assert "Typed single and ordered_multi selections now materialize" in page
    assert "keyed by logical connector ID instead of class name" in page
    assert "Legacy entry-point profile" in page
    assert "plugin-standard-v1.0.pdf" not in page

    assert '[project.entry-points."vllm_hust.extension_bundles"]' in standard
    assert "## Current commands" in standard
    assert "## Acceptance before alpha" in standard
    assert "rollback/restart, `extension disable`, `extension forget`" in standard


def test_plugin_standard_has_provider_owned_lifecycle_semantics() -> None:
    standard = (ROOT / "docs" / "PLUGIN_STANDARD.md").read_text(encoding="utf-8")

    assert "Extension Manager calls Provider `plan`, `render`, and `check`" in standard
    assert "The initial Provider protocol has no apply or delete operation." in standard
    assert "No Provider performs an implicit service start" in standard
    assert "Uninstall is a package-manager operation" in standard
    for forbidden in (
        "/home/shuhao",
        "npu-smi",
        "CUDA_VISIBLE_DEVICES=",
        "ASCEND_RT_VISIBLE_DEVICES=",
        "pkill",
    ):
        assert forbidden not in standard


def test_ecosystem_registry_has_benchmark_as_its_canonical_owner() -> None:
    registry = json.loads(
        (ROOT / "data" / "ecosystem.json").read_text(encoding="utf-8")
    )

    assert registry["schema_version"] == "1.0"
    assert registry["canonical_owner"] == "vLLM-HUST/vllm-hust-benchmark"
    assert not (ROOT / "data" / "plugins.legacy.json").exists()
    standard = (ROOT / "docs" / "PLUGIN_STANDARD.md").read_text(encoding="utf-8")
    assert "Manifest `0.3`" in standard
    assert "`0.3-experimental` remain readable migration inputs" in standard


def test_versions_external_links_have_safe_new_tab_contract() -> None:
    script = (ROOT / "assets" / "versions-page.js").read_text(encoding="utf-8")
    assert 'target="_blank" rel="noopener noreferrer"' in script
    assert "function sourceLink(url, label)" in script
    assert "sourceLink(pkg.repo, 'GitHub')" in script
    assert "sourceLink(pkg.source_commit_url, text.commit)" in script
    assert "parsed.protocol !== 'https:'" in script
    assert "const text = COPY[lang]" in script
    assert "仓库 main 快照；不代表该组合已通过生产兼容性验证。" in script
    assert "window.addEventListener('vllm-hust:langchange'" in script
