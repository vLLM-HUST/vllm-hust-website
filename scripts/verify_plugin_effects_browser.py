"""Check every MOD's people, current result and source in eight display modes."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from verify_product_homepages_browser import CONTRAST

LUMINA_TEXT = ["internlumina-u2-text", "u2-block-kv", "u2-ops"]


def check_engine_stacks(page, ids):
    main = page.locator('[data-engine-stack="main"] [data-stack-mod]')
    expect(main).to_have_count(len(ids))
    assert main.evaluate_all("nodes => nodes.map(n => n.dataset.stackMod)") == ids
    bio = page.locator('[data-engine-stack="bio"]')
    implemented = ["scientist-vllm"]
    planned = ["vllm-hust-extension-manager"]
    expect(bio.locator("[data-stack-mod]")).to_have_count(len(implemented + planned))
    for stage, targets in (("implemented", implemented), ("planned", planned)):
        for target in targets:
            chip = bio.locator(f'[data-stack-mod="{target}"]')
            expect(chip).to_have_attribute("data-bio-stage", stage)
            expect(chip).to_have_attribute(
                "href", re.compile(rf"(?:\./plugins\.html)?#{target}$")
            )
    assert set(implemented).isdisjoint(ids)
    assert set(planned) <= set(ids)
    candidates = bio.locator('[data-bio-stage="candidate"]')
    expect(candidates).to_have_count(3)
    expect(bio.locator(".stack-note")).to_contain_text("Scientist-vLLM")
    expect(bio.locator('[data-bio-stage="candidate"][data-stack-mod]')).to_have_count(0)
    for chip in candidates.all():
        expect(chip).to_have_attribute("href", re.compile(r"engine=bio#bio-[a-z-]+$"))
    lumina = page.locator('[data-engine-stack="lumina"]')
    expect(lumina).to_have_attribute("data-integration", "preview")
    expect(lumina.locator(".stack-summary")).to_contain_text(
        re.compile("开发预览版|Developer preview")
    )
    targets = [*LUMINA_TEXT, "vllm-hust-extension-manager", "internlumina-u2"]
    expect(lumina.locator("[data-stack-mod]")).to_have_count(len(targets))
    for target in targets:
        chip = lumina.locator(f'[data-stack-mod="{target}"]')
        expect(chip).to_be_visible()
        expect(chip).to_have_attribute(
            "href", re.compile(rf"(?:\./plugins\.html)?#{target}$")
        )
    expect(lumina).to_contain_text("vLLM-HUST R11")
    expect(lumina.locator(".stack-note")).to_contain_text("torch-npu")


def check_engine_scopes(page, ids, lang, components):
    buttons = page.locator("[data-engine-filter]")
    labels = (
        ["跨引擎通用", "vLLM-HUST 适配", "其他宿主"]
        if lang == "zh"
        else ["Cross-engine", "vLLM-HUST integrations", "Other hosts"]
    )
    assert (
        buttons.evaluate_all("nodes => nodes.map(n => n.firstChild.textContent)")
        == labels
    )
    cards = page.locator('[data-product-scope="engine"] .plugin-card')
    read_ids = "nodes => nodes.map(n => n.id)"
    expected = set(cards.evaluate_all(read_ids))
    groups = {}
    for scope in ("shared", "other", "hust"):
        button = page.locator(f'[data-engine-filter="{scope}"]')
        button.click()
        expect(button).to_be_focused()
        expect(button).to_have_attribute("aria-pressed", "true")
        groups[scope] = set(cards.evaluate_all(read_ids))
        assert len(groups[scope]) == int(button.locator("span").inner_text())
        expect(cards.locator(f'.engine-scope[data-scope="{scope}"]')).to_have_count(
            len(groups[scope])
        )
        if scope == "shared":
            expect(
                page.locator("#vllm-hust-extension-manager .engine-scope a")
            ).to_have_count(3)
        if scope == "other":
            expect(page.locator("[data-pinned-release]")).to_have_count(0)
            expect(page.locator("#internlumina-u2 .engine-scope")).to_contain_text(
                "torch-npu"
            )
            expect(page.locator("#internlumina-u2 .engine-scope a")).to_have_attribute(
                "href", "./engine.html#lumina"
            )
        if scope == "hust":
            expect(
                page.locator('[data-engine-hint] a[href="./engine.html#lumina"]')
            ).to_contain_text("vLLM-HUST R11")
            assert (
                page.locator(".plugin-category-lumina-text .plugin-card").evaluate_all(
                    read_ids
                )
                == LUMINA_TEXT
            )
            for target in LUMINA_TEXT:
                expect(page.locator(f"#{target} .engine-scope a")).to_have_attribute(
                    "href", "./engine.html#lumina"
                )
                expect(page.locator(f"#{target} .release-component")).to_have_count(0)
            expect(page.locator("#scientist-vllm .engine-scope a")).to_have_attribute(
                "href", "./engine.html#bio-vllm"
            )
            expect(page.locator("#scientist-vllm .release-component")).to_have_count(0)
            facts = page.locator("#scientist-vllm .plugin-compatibility-facts dd")
            expect(facts.nth(0)).to_have_text("vLLM-HUST")
            expect(facts.nth(1)).to_have_text("Bio-vLLM")
            expect(facts.nth(2)).to_have_text("vllm-hust-engine-bio")
            expect(page.locator("#swarmevolve")).to_be_visible()
            expect(page.locator("#swarmevolve .release-component")).to_have_count(0)
    assert set.union(*groups.values()) == expected
    assert sum(map(len, groups.values())) == len(expected)
    declared = {
        key: item["catalog_scope"]
        for key, item in components.items()
        if item.get("public_surface") and "catalog_scope" in item
    }
    for key, scope in declared.items():
        assert key in groups[scope], key
    assert groups["shared"] == {
        key for key, scope in declared.items() if scope == "shared"
    } | {
        "vllm-hust-extension-manager",
        "bidkv",
        "traceloom",
        "llm-serving-cost-pricing-model",
        "scheduler-policy-lab",
        "diescope",
        "freshkv-policy",
    }
    assert {
        "mooncake-vllm-connectors",
        "superload",
        "diffspec",
        "ascend-quant-toolkit",
        "kv-tiering-migration",
        "knorm-migration",
        "slicegpt-migration",
        "split-batch-full-graph-migration",
        "pipeline-microbatch-migration",
        "ascend-attention-boundary",
        "gdn-state-codec",
        "core-attention-boundary",
        "graph-coverage",
        "prefill-admission",
        "latchmoe",
        "ascend-adaptive-quantized-kv",
        "dla",
        "memory-tracker",
        "rsi-agent",
        "ascend-runtime-manager",
        "ascend-fia-decode-replay",
        "fg-910b2",
        "vocab-communication",
        "quantized-allreduce",
        "qwen35-interns2-ops",
        "tradeoff-tuning",
        "restore-gated-rms-fusion",
        "nz-scalar-compat",
        "nz-linear-compat",
        "router-precast",
        "nz-gates-nd",
        "kv-materialization-decision",
        "expert-nz-linear-nd",
        "scientist-vllm",
    } <= groups["hust"]
    assert set(ids) - groups["shared"] <= groups["hust"]
    assert {
        "internlumina-u2",
        "sglang-prepared-dispatch",
        "stateaxis-prefix-cache-policy",
        "stateaxis-automatic-prefix-cache",
        "stateaxis-async-kv-transfer",
        "stateaxis-pipelined-weight-loading",
        "cuda-mtp",
        "opfuse",
        "ascend-mapped-kv-offload",
        "exact-chunk",
        "ahead-vllm",
        "lmcache-ascend-connector",
        "pd-dual-path",
        "editspec",
    } <= groups["other"]
    page.locator('[data-engine-filter="hust"]').click()
    expect(page.locator('[data-engine-filter][aria-pressed="true"]')).to_have_count(0)
    assert "engine=" not in page.url
    assert set(cards.evaluate_all(read_ids)) == expected


def check_current_release_and_result_updates(page, components, release_history, lang):
    entry = next(
        row
        for row in release_history["entries"]
        if row["id"] == release_history["default_release"]
    )
    latest = page.locator("#r11-mods")
    release = entry["full_acceptance"]
    expect(latest).to_be_visible()
    expect(latest).not_to_have_attribute("open", "")
    latest.locator("summary").click()
    expect(latest.locator("[data-current-release-content]")).to_be_visible()
    expect(page.locator("#r10-mods, [data-r10-component]")).to_have_count(0)
    expect(latest).to_contain_text(release["pypi_version"])
    expect(latest).to_contain_text(release["scheduler_profile"])
    enabled = sorted(
        release["enabled_components"], key=lambda item: bool(item.get("condition"))
    )
    ids = [item["id"] for item in enabled]
    assert len(ids) == 12
    check_engine_stacks(page, ids)
    check_engine_scopes(page, ids, lang, components)
    expect(latest.locator("[data-release-component]")).to_have_count(len(ids))
    engine = page.locator('[data-product-scope="engine"]')
    pinned = engine.locator(".plugin-category").first
    expect(pinned).to_have_attribute("data-pinned-release", entry["id"])
    assert (
        pinned.locator(".plugin-card").evaluate_all(
            "cards => cards.map(card => card.id)"
        )
        == ids
    )
    for component in ids:
        link = latest.locator(f'[data-release-component="{component}"]')
        expect(link).to_have_attribute("href", f"#{component}")
        expect(page.locator(f"#{component}")).to_have_count(1)
        expect(pinned.locator(f"#{component} .release-component")).to_contain_text(
            entry["id"].upper()
        )
    for component, zh, en in [
        ("intern-s2", "仅 Intern-S2", "Intern-S2 only"),
        ("state-page-copy", "仅符合条件的自有状态", "Qualified owned state only"),
    ]:
        label = zh if lang == "zh" else en
        expect(
            latest.locator(f'[data-release-component="{component}"]')
        ).to_contain_text(label)
        expect(pinned.locator(f"#{component} .release-component")).to_contain_text(
            label
        )
    # The target is already rendered. Wait for the native navigation before filtering.
    page.evaluate("""() => {
        window.addEventListener('hashchange', () => {
            window.releaseNavigation = location.hash;
        }, {once: true});
    }""")
    latest.locator('[data-release-component="intern-s2"]').click()
    expect(page).to_have_url(re.compile(r"#intern-s2$"))
    page.wait_for_function("window.releaseNavigation === '#intern-s2'")
    expect(page.locator("#intern-s2")).to_be_visible()

    for component_id, evidence_path, values in (
        ("diffspec", "/diffspec/README.md", ("48b1828", "24", "1294c95")),
        ("prefix-router-migration", "/prefix-router/README.md", ("47.88%", "174.80")),
    ):
        panel = page.locator(f"#{component_id} > .plugin-public-effect")
        expect(panel).to_be_visible()
        effect = components[component_id]
        expect(panel.locator("p")).to_have_text(effect[f"public_effect_{lang}"])
        assert effect["public_effect_url"].endswith(evidence_path)
        expect(panel.locator("a")).to_have_attribute(
            "href", effect["public_effect_url"]
        )
        for value in values:
            expect(panel).to_contain_text(value)

    search = page.locator("[data-plugin-search]")
    expect(page.locator('.mod-links a[href="./bonus.html"]')).to_be_visible()
    for key in ("bio", "lumina", "main"):
        button = page.locator(f'[data-distribution-filter="{key}"]')
        expected = page.locator(
            f'[data-engine-stack="{key}"] [data-stack-mod]'
        ).evaluate_all("nodes => nodes.map(n => n.dataset.stackMod)")
        button.click()
        expect(button).to_have_attribute("aria-pressed", "true")
        expect(button).to_be_focused()
        assert f"engine={key}" in page.url
        assert int(button.locator("span").inner_text()) == len(expected)
        assert sorted(
            page.locator(".plugin-card").evaluate_all("nodes => nodes.map(n => n.id)")
        ) == sorted(expected)
        if key != "main":
            expect(page.locator(".release-component")).to_have_count(0)
            expect(page.locator(f'[data-engine-stack="{key}"]')).to_have_attribute(
                "data-integration", "preview" if key == "lumina" else "planned"
            )
        else:
            expect(page.locator('[data-engine-stack="main"]')).to_have_attribute(
                "data-integration", "integrated"
            )
            expect(page.locator("#swarmevolve")).to_have_count(0)
    expect(page.locator(".plugin-card")).to_have_count(len(ids))
    expect(page.locator(".continuum-mod-plan")).to_have_count(0)
    search.fill("InternLumina")
    expect(page.locator(".plugin-card")).to_have_count(0)
    page.locator("[data-reset-filters]").click()
    expect(
        page.locator('[data-distribution-filter][aria-pressed="true"]')
    ).to_have_count(0)
    expect(search).to_have_value("")
    for query, target in (
        ("packed_restore_gated_rms", "restore-gated-rms-fusion"),
        ("pd_weight_source", "pd-weight-source"),
        ("hust_fg", "fg-910b2"),
        ("HUST_Q35_OPS_ENABLE", "qwen35-interns2-ops"),
        ("rsi-microflow-fa", "rsi-agent"),
        ("gate-fp32", "split-batch-full-graph-migration"),
        ("vspec_school028_argmax", "vspec"),
    ):
        search.fill(query)
        expect(page.locator(f"#{target}")).to_be_visible()
    search.fill("InternLumina")
    expect(page.locator("#internlumina-u2")).to_be_visible()
    expect(page.locator("[data-pinned-release]")).to_have_count(0)
    search.fill("DiffSpec")
    expect(page.locator("#internlumina-u2")).to_have_count(0)
    expect(page.locator("#diffspec")).to_be_visible()
    expect(page.locator("[data-pinned-release]")).to_have_count(0)
    expect(page.locator("#prefix-router-migration")).to_have_count(0)
    search.fill("Prefix Router")
    expect(
        page.locator("#prefix-router-migration > .plugin-public-effect")
    ).to_be_visible()
    expect(page.locator("#diffspec")).to_have_count(0)
    latest.locator('[data-release-component="state-page-copy"]').click()
    expect(page.locator("#state-page-copy")).to_be_visible()
    expect(search).to_have_value("")
    page.locator('[data-product-filter="control-plane"]').click()
    expect(latest).to_be_hidden()
    expect(page.locator("[data-pinned-release]")).to_have_count(0)
    page.locator('[data-product-filter="engine"]').click()
    expect(latest).to_be_visible()
    expect(pinned).to_have_attribute("data-pinned-release", entry["id"])
    page.locator('[data-product-filter="all"]').click()
    return {"release": entry["release"], "enabled": ids, "result_panels": 2}


def check_product_views(page, taxonomy):
    """Product browsing must preserve identities, results and legacy guide links."""
    search = page.locator("[data-plugin-search]")
    search.fill("")
    cards = page.locator(".plugin-card")
    original = set(cards.evaluate_all("nodes => nodes.map(n => n.id)"))
    assert len(original) == cards.count()
    expected = {"engine": set(), "control-plane": set(), "archive": set()}
    for component_id in original:
        kind = taxonomy[component_id]["kind"]
        product = (
            "control-plane"
            if kind == "control_plane"
            else "archive"
            if kind == "retired"
            else "engine"
        )
        expected[product].add(component_id)
    assert expected["engine"] and expected["control-plane"]
    expect(page.locator(".mod-reference[open]")).to_have_count(0)
    for product, home in (
        ("engine", "engine.html"),
        ("control-plane", "control-plane.html"),
        ("continuum", "continuum.html"),
    ):
        button = page.locator(f'[data-product-filter="{product}"]')
        button.focus()
        button.press("Enter")
        expect(button).to_be_focused()
        expect(button).to_have_attribute("aria-pressed", "true")
        assert f"product={product}" in page.url
        scope = page.locator(f'[data-product-scope="{product}"]')
        expect(scope).to_be_visible()
        expect(scope.locator(".mod-product-results-heading a")).to_have_attribute(
            "href", f"./{home}"
        )
        expect(page.locator("[data-plugin-model]")).to_have_value("")
        if product == "continuum":
            expect(cards).to_have_count(0)
            expect(scope.locator(".mod-plan-status")).to_be_visible()
            expect(scope.locator("li")).to_have_count(4)
            expect(page.locator(".plugin-controls")).to_be_hidden()
            expect(page.locator(".workload-navigation")).to_be_hidden()
            expect(page.locator(".plugin-catalog-scope")).to_be_hidden()
            expect(page.locator(".continuum-mod-plan")).to_contain_text(
                "沙箱"
                if page.locator("html").get_attribute("lang") == "zh"
                else "Sandbox"
            )
        else:
            assert (
                set(cards.evaluate_all("nodes => nodes.map(n => n.id)"))
                == (expected[product])
            )
            expect(page.locator(".plugin-controls")).to_be_visible()
            expect(page.locator("[data-layer=retired]")).to_be_disabled()
            expect(page.locator("[data-layer=retired]")).to_be_hidden()
            assert page.locator("[data-layer=control_plane]").is_enabled() == (
                product == "control-plane"
            )
            # A filter with a real phase must not escape its product scope.
            advanced = page.locator(".mod-advanced")
            if not advanced.evaluate("d => d.open"):
                advanced.locator("summary").click()
            phases = page.locator("[data-phase]:enabled:not([data-phase=all])")
            if phases.count():
                phases.first.click()
                filtered = set(cards.evaluate_all("nodes => nodes.map(n => n.id)"))
                assert filtered and filtered <= expected[product]
                expect(advanced.locator(".active-filters")).not_to_be_empty()
                page.locator("[data-reset-filters]").click()
                expect(advanced.locator(".active-filters")).to_be_empty()
                expect(button).to_have_attribute("aria-pressed", "true")
                assert (
                    set(cards.evaluate_all("nodes => nodes.map(n => n.id)"))
                    == expected[product]
                )
            search.fill("no-such-product-mod-entry")
            expect(cards).to_have_count(0)
            # Switching products clears filters and search, including empty states.
            page.locator('[data-product-filter="all"]').click()
            button.click()
            expect(search).to_have_value("")
            assert (
                set(cards.evaluate_all("nodes => nodes.map(n => n.id)"))
                == (expected[product])
            )
        expect(page.locator(".r8-catalog-stack")).to_have_count(0)
        if product != "engine":
            expect(page.locator("[data-plugin-model]")).to_be_hidden()
        # Language changes keep the selected product rather than restoring all.
        page.locator("#langToggle").click()
        expect(button).to_have_attribute("aria-pressed", "true")
        page.locator("#langToggle").click()
        for title in page.locator(
            ".mod-products-heading h2, .mod-product-results-heading h2, "
            ".mod-product-option strong, .mod-product-option a, "
            '.mod-product-actions button[aria-pressed="true"], '
            ".r8-catalog-stack h2, .mod-plan-status"
        ).all():
            if title.is_visible():
                assert title.evaluate(CONTRAST) >= 4.5, title.inner_text()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    page.reload(wait_until="domcontentloaded")
    expect(page.locator('[data-product-filter="continuum"]')).to_have_attribute(
        "aria-pressed", "true"
    )
    expect(page.locator('[data-product-filter="continuum"]')).to_be_enabled()
    expect(cards).to_have_count(0)
    all_products = page.locator('[data-product-filter="all"]')
    all_products.focus()
    all_products.press("Space")
    expect(all_products).to_be_focused()
    assert "product=" not in page.url
    assert set(cards.evaluate_all("nodes => nodes.map(n => n.id)")) == original
    # Old anchors must open the relevant disclosure on initial load and clicks.
    base_url = page.url.split("?", 1)[0].split("#", 1)[0]
    page.goto(f"{base_url}#plugin-standard", wait_until="domcontentloaded")
    expect(page.locator(".mod-reference[open] #plugin-standard")).to_be_visible()
    page.locator('.mod-links a[href="#mod-test-protocol"]').click()
    expect(page.locator(".mod-reference[open] #mod-test-protocol")).to_be_visible()
    # Grouping shares a project card without removing constituent MOD anchors.
    page.goto(f"{base_url}?product=continuum#mooncake", wait_until="domcontentloaded")
    expect(
        page.locator("#mooncake-vllm-connectors details[open] #mooncake")
    ).to_be_visible()
    assert "product=continuum" not in page.url
    page.locator("[data-plugin-search]").fill("simllm-migration")
    expect(page.locator("#pegaflow")).to_have_count(0)
    page.evaluate("location.hash = 'pegaflow'")
    expect(
        page.locator("#pegaflow-vllm-connectors details[open] #pegaflow")
    ).to_be_visible()

    # Engine links can combine different host scopes without creating new filters.
    page.goto(
        f"{base_url}?product=engine&engine=lumina#plugin-catalog",
        wait_until="domcontentloaded",
    )
    expected_lumina = [*LUMINA_TEXT, "internlumina-u2", "vllm-hust-extension-manager"]
    expect(cards).to_have_count(len(expected_lumina))
    assert cards.evaluate_all("nodes => nodes.map(n => n.id)") == expected_lumina
    search = page.locator("[data-plugin-search]")
    for query, target in zip(
        ("Lumina 文本适配器", "Block KV", "U2 Ops"), LUMINA_TEXT, strict=True
    ):
        search.fill(query)
        expect(page.locator(f"#{target}")).to_be_visible()
    search.fill("")
    expect(page.locator("[data-pinned-release]")).to_have_count(0)
    page.goto(
        f"{base_url}?product=engine&engine=bio#plugin-catalog",
        wait_until="domcontentloaded",
    )
    expect(cards).to_have_count(2)
    assert set(cards.evaluate_all("nodes => nodes.map(n => n.id)")) == {
        "scientist-vllm",
        "vllm-hust-extension-manager",
    }
    expect(page.locator(".plugin-category-bio-implemented .plugin-card")).to_have_count(
        1
    )
    expect(
        page.locator(".plugin-category-bio-planned #vllm-hust-extension-manager")
    ).to_be_visible()
    expect(
        page.locator("#scientist-vllm span.plugin-repository.withheld")
    ).to_be_visible()
    expect(
        page.locator(
            '#scientist-vllm a[href*="github.com/vLLM-HUST/scientist-lightweight-vllm" i]'
        )
    ).to_have_count(0)
    expect(
        page.locator('#scientist-vllm a[href="./bonus.html#scientist-vllm"]')
    ).to_be_visible()
    expect(page.locator("#bio-candidates dt")).to_have_count(3)
    expect(page.locator('#catalog-results a[href="#bio-candidates"]')).to_contain_text(
        "3"
    )
    assert (
        page.locator("#scientist-vllm").bounding_box()["y"]
        < page.locator("#bio-candidates").bounding_box()["y"]
    )
    expect(page.locator("#bio-compose, #bio-component-graph-runtime")).to_have_count(0)
    candidate_links = page.locator('[data-bio-stage="candidate"]')
    expect(candidate_links).to_have_count(3)
    for candidate in candidate_links.all():
        href = candidate.get_attribute("href")
        assert href and href.startswith("./plugins.html?product=engine&engine=bio#bio-")
        target = href.split("#", 1)[1]
        expect(page.locator(f"#bio-candidates #{target} dt")).to_have_text(
            candidate.text_content().strip()
        )
    assert page.locator(".engine-filters").evaluate(
        "node => node.scrollHeight <= node.clientHeight + 1"
    )
    for query in ("Bio Compose", "bio-compose", "Component Graph Runtime"):
        page.locator("[data-plugin-search]").fill(query)
        expect(cards).to_have_count(1)
        expect(page.locator("#scientist-vllm")).to_be_visible()
        expect(page.locator("#bio-candidates dt")).to_have_count(0)
    page.locator("[data-plugin-search]").fill("MeanPool")
    expect(cards).to_have_count(0)
    expect(page.locator("#bio-candidates dt")).to_have_text("MeanPool Optimization")
    page.locator(
        '[data-bio-stage="candidate"][href$="#bio-hyena-native-pooling"]'
    ).click()
    expect(page.locator('#bio-candidates [aria-current="location"] dt')).to_have_text(
        "Hyena Native Pooling"
    )
    expect(cards).to_have_count(2)
    for anchor in ("bio-compose", "bio-component-graph-runtime"):
        page.goto(
            f"{base_url}?product=engine&engine=bio#{anchor}",
            wait_until="domcontentloaded",
        )
        expect(page).to_have_url(re.compile(r"#scientist-vllm$"))
        expect(page.locator("#scientist-vllm")).to_be_visible()
    expect(page.locator('[data-distribution-filter="bio"]')).to_have_attribute(
        "aria-pressed", "true"
    )
    for product in ("continuum", "control-plane"):
        page.goto(
            f"{base_url}?product={product}#bio-meanpool-optimization",
            wait_until="domcontentloaded",
        )
        expect(page.locator("#bio-meanpool-optimization")).to_be_visible()
        expect(page.locator('[data-product-filter="engine"]')).to_have_attribute(
            "aria-pressed", "true"
        )
        assert "product=engine" in page.url and "engine=bio" in page.url
        assert page.url.endswith("#bio-meanpool-optimization")
        page.locator('[data-distribution-filter="main"]').click()
        assert "#" not in page.url and "engine=main" in page.url
        expect(page.locator("#bio-meanpool-optimization")).to_have_count(0)
    page.goto(f"{base_url}?product=unknown", wait_until="domcontentloaded")
    expect(all_products).to_have_attribute("aria-pressed", "true")
    expect(cards).to_have_count(len(original))
    assert set(cards.evaluate_all("nodes => nodes.map(n => n.id)")) == original
    return {key: sorted(value) for key, value in expected.items()}


def check_people(page, components, metadata, lang):
    checked = []
    for card in page.locator(".plugin-card").all():
        component = components[card.get_attribute("id")]
        record = metadata.get(component["id"], {})
        maintainers = record.get("maintainers", [])
        logins = [person["login"] for person in maintainers] or component.get(
            "maintainers", []
        )
        advisors = record.get("advisors", component.get("advisors", []))
        if component.get("advisors") == []:
            advisors = []
        expect(card.locator("details[open]")).to_have_count(0)
        upstream = component.get("upstream_creators", [])
        assert logins or upstream, f"Missing creator attribution: {component['id']}"
        panel = card.locator(":scope > .plugin-community")
        expect(panel).to_be_visible()
        expect(panel.locator(".plugin-maintainer")).to_have_count(len(logins))
        for login in logins:
            person = next((p for p in maintainers if p["login"] == login), {})
            link = panel.locator(
                f'a.plugin-maintainer[href="{person.get("profile_url", f"https://github.com/{login}")}"]'
            )
            expect(link).to_be_visible()
            expect(link).to_contain_text(f"@{login}")
            declared = next(
                (
                    p
                    for p in component.get("maintainer_profiles", [])
                    if p["login"] == login
                ),
                {},
            )
            name = person.get("name") or declared.get("name")
            assert name, f"Missing creator name: {login}"
            expect(link).to_contain_text(name)
        for group in upstream:
            link = panel.locator(f'a.plugin-upstream-creator[href="{group["url"]}"]')
            expect(link).to_be_visible()
            expect(link).to_have_text(group[f"name_{lang}"])
        for advisor in advisors:
            selector = (
                ".plugin-external-advisors"
                if advisor.get("relationship") == "external_contributor"
                else ".plugin-advisors"
            )
            expect(panel.locator(selector)).to_be_visible()
            expect(panel.locator(selector)).to_contain_text(
                advisor.get(f"name_{lang}") or advisor["name_en"]
            )
        if component.get("advisors") == []:
            expect(panel.locator(".plugin-advisors")).to_have_count(0)
        expect(panel.locator(".plugin-repo-metrics")).to_have_count(0)
        checked.append(component["id"])
    assert "simllm-migration" in checked
    return checked


def check_engine_catalog_consistency(page, context, base_url, components):
    """Engine components share their names and creators with ordinary MOD cards."""
    expect(page.locator(".r8-catalog-stack")).to_have_count(0)
    engine = context.new_page()
    try:
        engine.goto(f"{base_url}/engine.html#r8-mods", wait_until="domcontentloaded")
        expect(engine.locator("#r8-mods")).to_be_visible()
        ids = page.locator("[data-pinned-release] .plugin-card").evaluate_all(
            "cards => cards.map(card => card.id)"
        )
        check_engine_stacks(engine, ids)
        expected = engine.locator("#r8-mods tbody tr").evaluate_all(
            """rows => rows.map(row => ({
                id: row.dataset.r8ModId,
                name: row.cells[0].innerText.trim(),
                creator: row.querySelector(".r8-mod-creator a").href
            }))"""
        )
    finally:
        engine.close()
    assert len(expected) == 10
    aliases = {
        "extension-manager": "vllm-hust-extension-manager",
        "microflow": "prefill-microflow",
        "kv-materialization": "kv-materialization-arrival-control",
        "m01-correction": "hust-m01-correction",
        "packed-host": "hust-joint-packed",
    }
    for row in expected:
        assert not re.search(r"\d", row["name"])
        component_id = aliases.get(row["id"], row["id"])
        component = components[component_id]
        card = page.locator(f"#{component_id}.plugin-card")
        expect(card).to_be_visible()
        expect(card.locator(":scope > h3")).to_have_text(row["name"])
        creator = card.locator(f'.plugin-maintainer[href="{row["creator"]}"]')
        expect(creator).to_be_visible()
        login = row["creator"].rstrip("/").rsplit("/", 1)[1]
        person = next(
            p for p in component["maintainer_profiles"] if p["login"] == login
        )
        expect(creator).to_contain_text(person["name"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--channel", help="Use an installed Chromium browser channel")
    parser.add_argument(
        "--output", type=Path, default=Path("output/playwright/plugin-effects")
    )
    parser.add_argument(
        "--host-ip", help="Optional verified origin IPv4 for browser DNS"
    )
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    receipts = []
    launch_args = []
    if args.host_ip:
        import socket
        from urllib.parse import urlparse

        host = urlparse(args.url).hostname
        assert args.host_ip in {r[4][0] for r in socket.getaddrinfo(host, 443)}
        launch_args = [
            "--disable-quic",
            f"--host-resolver-rules=MAP {host} {args.host_ip}",
        ]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=launch_args, channel=args.channel)
        for width in (390, 1440):
            for lang in ("zh", "en"):
                for theme in ("light", "dark"):
                    context = browser.new_context(
                        viewport={"width": width, "height": 1000}, color_scheme=theme
                    )
                    context.add_init_script(
                        f"localStorage.setItem('vllm-hust_lang', '{lang}')"
                    )
                    page = context.new_page()
                    errors = []
                    page.on(
                        "pageerror",
                        lambda error, target=errors: target.append(str(error)),
                    )
                    page.goto(f"{args.url}/plugins.html", wait_until="networkidle")
                    expect(
                        page.locator("#simllm-migration .plugin-public-effect")
                    ).to_be_visible()
                    response = context.request.get(
                        f"{args.url}/data/benchmark-source-manifest.json"
                    )
                    assert response.ok
                    manifest_raw = response.body()
                    manifest = response.json()
                    payloads = {}
                    for name in (
                        "ecosystem.json",
                        "engine-release-history-v1.json",
                        "plugin-performance.json",
                        "mod-taxonomy.json",
                        "mod-implementation-review.json",
                        "plugin-workshop-metadata.json",
                    ):
                        response = context.request.get(f"{args.url}/data/{name}")
                        assert response.ok
                        identity = next(
                            row
                            for row in manifest["files"]
                            if row["website_path"] == f"data/{name}"
                        )
                        assert (
                            hashlib.sha256(response.body()).hexdigest()
                            == identity["sha256"]
                        )
                        payloads[name] = response.json()
                    components = {
                        c["id"]: c for c in payloads["ecosystem.json"]["components"]
                    }
                    review = payloads["mod-implementation-review.json"]
                    rendered = page.locator(".plugin-card").evaluate_all(
                        "nodes => nodes.map(node => node.id)"
                    )
                    for key in (
                        *review["components"],
                        *review["additional_entry_points"],
                    ):
                        assert rendered.count(key) == 1, key
                        component = components[key]
                        if component.get("repository_visibility") == "private":
                            expect(
                                page.locator(f"#{key} span.plugin-repository.withheld")
                            ).to_have_count(1)
                            repo = component.get("canonical_repository")
                            if repo:
                                expect(
                                    page.locator(f'#{key} a[href^="{repo}"]')
                                ).to_have_count(0)
                    bonus = page.locator(
                        '#internlumina-u2 a[href="./bonus.html#internlumina-u2"]'
                    )
                    expect(bonus).to_be_visible()
                    expect(bonus).to_contain_text("Bonus")
                    if "concur-controller-mod" in components:
                        card = page.locator("#concur-controller-mod.plugin-card")
                        expect(card).to_be_visible()
                        expect(card.locator(":scope > h3")).to_contain_text("CONCUR")
                        expect(card.locator(".plugin-public-effect")).to_contain_text(
                            "87.23%"
                        )
                        expect(page.locator("#mod-concur-controller")).to_have_count(0)
                        assert (
                            components["concur-controller-mod"]["canonical_repository"]
                            == "https://github.com/vLLM-HUST/concur-controller-mod"
                        )
                    if "vspec" in components:
                        tooltip = page.locator("#plugin-launch-vspec")
                        access = (
                            "仓库权限" if lang == "zh" else "Repository access required"
                        )
                        expect(
                            tooltip.locator(".command-access-note + pre")
                        ).to_have_count(1)
                        expect(tooltip.locator(".command-access-note")).to_contain_text(
                            access
                        )
                        expect(tooltip.locator("code")).not_to_contain_text(access)
                    if "superload" in components:
                        card = page.locator("#superload")
                        expect(card).to_be_visible()
                        names = card.locator(".plugin-maintainer strong")
                        expect(names).to_have_text(["黄振业", "张睿诚"])
                        launch = card.locator(".plugin-launch-icon")
                        launch.click()
                        expect(launch).to_have_attribute("aria-expanded", "true")
                        expect(
                            card.locator(".plugin-launch-tooltip code")
                        ).to_contain_text("VLLM_HUST_SUPERLOAD_ENABLE=1")
                        expect(card.locator(".plugin-launch-tooltip")).to_contain_text(
                            "SuperLoadHybridConnector"
                        )
                        commit = "7f4f6b8d32b2d4ea4d0a65b74748337b13478f6c"  # pragma: allowlist secret
                        expect(
                            card.locator(".plugin-launch-tooltip code")
                        ).to_contain_text(f"KimmoZAG/SuperLoad.git@{commit}")
                        prefix = f"https://github.com/KimmoZAG/SuperLoad/blob/{commit}/"
                        guide = card.locator(f'a[href="{prefix}docs/qwen35-tp2.md"]')
                        expect(card.locator(".command-access-note")).to_have_count(0)
                        expect(
                            card.locator(f'a[href^="{prefix}README.md#"]')
                        ).to_be_visible()
                        expect(guide).to_be_visible()
                        expect(guide).to_contain_text(
                            "双卡配置与限制" if lang == "zh" else "TP2 configuration"
                        )
                        launch.press("Escape")
                        expect(launch).to_have_attribute("aria-expanded", "false")
                        entry = next(
                            row
                            for row in payloads["plugin-performance.json"]["entries"]
                            if row["id"] == "superload"
                        )
                        model = "Qwen3.5-35B-A3B"
                        observations = [
                            row
                            for row in entry["observations"]
                            if row.get("diagnostic_only")
                            and row["comparisons"][0]["model_label"] == model
                        ]
                        if observations:
                            selector = page.locator("[data-plugin-model]")
                            selector.select_option(model)
                            expect(card.locator(".plugin-performance")).to_have_count(0)
                            details = card.locator(".plugin-technical-details")
                            details.locator("summary").first.click()
                            records = details.locator(".plugin-diagnostic-record")
                            expect(records).to_have_count(len(observations))
                            for index, row in enumerate(observations):
                                record = records.nth(index)
                                expect(record).to_be_visible()
                                expect(record.locator("a")).to_have_attribute(
                                    "href", row.get("url", entry["url"])
                                )
                                expect(record).to_contain_text(
                                    row[f"setting_label_{lang}"]
                                )
                                expect(record).to_contain_text(
                                    row[f"aggregation_note_{lang}"]
                                )
                            details.locator("summary").first.click()
                            selector.select_option("")
                            expect(
                                card.locator(".plugin-diagnostic-record")
                            ).to_have_count(0)
                    for component_id in (
                        "traceloom",
                        "latchmoe",
                        "tricard-clm-lifecycle",
                        "ascend-adaptive-quantized-kv",
                        "dla",
                        "stateaxis-automatic-prefix-cache",
                        "stateaxis-async-kv-transfer",
                        "stateaxis-pipelined-weight-loading",
                        "cuda-mtp",
                        "memory-tracker",
                        "ascend-mapped-kv-offload",
                        "scheduler-policy-lab",
                        *review["components"],
                    ):
                        card = page.locator(f"#{component_id}")
                        expect(card).to_be_visible()
                        expect(card.locator(".plugin-summary")).to_have_text(
                            components[component_id][f"summary_{lang}"]
                        )
                        if component_id in {
                            "stateaxis-automatic-prefix-cache",
                            "stateaxis-async-kv-transfer",
                            "stateaxis-pipelined-weight-loading",
                        }:
                            component = components[component_id]
                            assert component["repository_visibility"] == "private"
                            assert "canonical_repository" not in component
                            expect(card.locator("a.plugin-repository")).to_have_count(0)
                            expect(card.locator(".plugin-maintainer")).to_contain_text(
                                "张书豪"
                            )
                        details = card.locator(".plugin-technical-details")
                        details.locator("summary").click()
                        expect(
                            details.locator(".plugin-technical-body")
                        ).to_be_visible()
                        details.locator("summary").click()
                    checked = []
                    people_checked = check_people(
                        page,
                        components,
                        payloads["plugin-workshop-metadata.json"]["plugins"],
                        lang,
                    )
                    check_engine_catalog_consistency(
                        page, context, args.url, components
                    )
                    for card in page.locator(".plugin-card").all():
                        component = components[card.get_attribute("id")]
                        result = component.get(f"public_effect_{lang}")
                        if not result or not component.get("public_effect_url"):
                            continue
                        panel = card.locator(":scope > .plugin-public-effect")
                        expect(panel).to_be_visible()
                        disclosure = panel.locator(".effect-report summary")
                        if disclosure.count():
                            expect(panel.locator("p")).to_be_hidden()
                            disclosure.click()
                        expect(panel.locator("p")).to_be_visible()
                        expect(panel.locator("p")).to_have_text(result)
                        assert panel.locator("p").evaluate(
                            "e => e.scrollHeight <= e.clientHeight + 1"
                        )
                        source_link = panel.locator("a:not(.public-evidence-link)")
                        if source_link.get_attribute("data-sign-in-note"):
                            url = source_link.evaluate("a => a.href.split('#')[0]")
                            key = hashlib.sha256(url.encode()).hexdigest()
                            alternate = panel.locator("a.public-evidence-link")
                            expect(alternate).to_be_visible()
                            expect(alternate).to_have_attribute(
                                "href", f"./reproduce.html?ref={key}"
                            )
                            assert alternate.evaluate(CONTRAST) >= 4.5
                        if (
                            source_link.get_attribute("data-repository-access")
                            == "required"
                        ):
                            expect(source_link).to_have_attribute(
                                "data-repository-url", component["public_effect_url"]
                            )
                            expect(source_link).to_have_attribute(
                                "aria-disabled", "true"
                            )
                            assert source_link.get_attribute("href") is None
                            expect(source_link).to_contain_text(
                                "需仓库权限"
                                if lang == "zh"
                                else "Repository access required"
                            )
                        else:
                            expect(source_link).to_have_attribute(
                                "href", component["public_effect_url"]
                            )
                        if disclosure.count():
                            disclosure.click()
                        checked.append(component["id"])
                    assert {
                        "simllm-migration",
                        "pyramidkv-ascend-migration",
                        "vllm-hust-opset",
                        "request-lifecycle-profiler",
                        "kvcompress-ascend",
                        "pegaflow-vllm-connectors",
                        "muxpd",
                    } <= set(checked)
                    simllm = page.locator("#simllm-migration")
                    expect(simllm).to_contain_text("5/12")
                    expect(simllm).to_contain_text("12/12")
                    expect(simllm.locator(".plugin-performance")).to_have_count(0)
                    sim_entry = next(
                        row
                        for row in payloads["plugin-performance.json"]["entries"]
                        if row["id"] == "simllm-migration"
                    )
                    sim_default = next(
                        row
                        for row in sim_entry["observations"]
                        if row["id"] == sim_entry["default_observation_id"]
                    )
                    sim_url = sim_default.get("url", sim_entry["url"])
                    expect(
                        simllm.locator(f".plugin-diagnostic-record a[href='{sim_url}']")
                    ).to_have_count(1)
                    for component_id, value in (
                        ("pegaflow-vllm-connectors", "+6.34%"),
                        ("bidkv", "+13.83%"),
                        ("muxpd", "+23.31%"),
                        ("kvcompress-ascend", "-3.55%"),
                    ):
                        expect(
                            page.locator(f"#{component_id} .plugin-performance")
                        ).to_contain_text(value)
                    assert (
                        "No data"
                        not in page.locator("[data-plugin-catalog]").inner_text()
                    )
                    assert (
                        "缺数据"
                        not in page.locator("[data-plugin-catalog]").inner_text()
                    )
                    assert page.evaluate(
                        "document.documentElement.scrollWidth <= innerWidth + 1"
                    )
                    catalog_updates = check_current_release_and_result_updates(
                        page,
                        components,
                        payloads["engine-release-history-v1.json"],
                        lang,
                    )
                    assert not errors, errors
                    stem = f"{width}-{lang}-{theme}"
                    muxpd = page.locator("#muxpd")
                    expect(muxpd).to_contain_text("+7.40%")
                    expect(muxpd.locator(".plugin-performance")).to_contain_text(
                        "161.68 → 199.37 token/s"
                    )
                    expect(muxpd.locator(".plugin-performance")).to_contain_text(
                        "未评估答案质量" if lang == "zh" else "quality not evaluated"
                    )
                    muxpd.screenshot(path=str(args.output / f"muxpd-{stem}.png"))
                    simllm.screenshot(path=str(args.output / f"simllm-{stem}.png"))
                    page.locator("#pyramidkv-ascend-migration").screenshot(
                        path=str(args.output / f"pyramidkv-{stem}.png")
                    )
                    page.screenshot(
                        path=str(args.output / f"catalog-{stem}.png"), full_page=True
                    )
                    receipts.append(
                        {
                            "width": width,
                            "language": lang,
                            "theme": theme,
                            "cards": checked,
                            "catalog_updates": catalog_updates,
                            "people_cards": people_checked,
                            "manifest_sha256": hashlib.sha256(manifest_raw).hexdigest(),
                            "source_commit": manifest["commit"],
                            "projection": manifest.get("projection"),
                            "errors": errors,
                        }
                    )
                    (args.output / "manifest.json").write_bytes(manifest_raw)
                    page.locator("#langToggle").click()
                    switched = check_people(
                        page,
                        components,
                        payloads["plugin-workshop-metadata.json"]["plugins"],
                        "en" if lang == "zh" else "zh",
                    )
                    assert switched == people_checked
                    search = page.locator("[data-plugin-search]")
                    search.fill("ascend-attention-boundary")
                    op01 = page.locator("#ascend-attention-boundary")
                    expect(op01).to_be_visible()
                    expect(op01.locator(".plugin-public-effect p")).to_have_text(
                        components["ascend-attention-boundary"][
                            "public_effect_en" if lang == "zh" else "public_effect_zh"
                        ]
                    )
                    op01_details = op01.locator(".plugin-technical-details")
                    op01_details.locator("summary").click()
                    expect(
                        op01_details.locator(".plugin-technical-body")
                    ).to_be_visible()
                    search.fill("BetterScale")
                    betterscale = page.locator("#betterscale")
                    expect(betterscale).to_be_visible()
                    expect(betterscale.locator(".plugin-advisors")).to_contain_text(
                        "Shuhao Zhang" if lang == "zh" else "张书豪"
                    )
                    expect(
                        betterscale.locator(".plugin-public-effect")
                    ).to_contain_text("39.63%")
                    expect(
                        betterscale.locator(".plugin-public-effect")
                    ).to_contain_text("35.17%")
                    details = betterscale.locator(".plugin-technical-details")
                    expect(details).not_to_have_attribute("open", "")
                    details.locator("summary").click()
                    expect(details.locator(".plugin-test-review")).to_be_visible()
                    for token in ("268.89", "375.45", "155.13", "209.68", "32/32"):
                        expect(details.locator(".plugin-test-review")).to_contain_text(
                            token
                        )
                    expect(
                        betterscale.locator('a[href*="betterscale.html"]')
                    ).to_have_count(0)
                    assert (
                        context.request.get(f"{args.url}/betterscale.html").status
                        == 404
                    )
                    receipts[-1]["products"] = check_product_views(
                        page, payloads["mod-taxonomy.json"]["components"]
                    )
                    assert not errors, errors
                    context.close()
        page = browser.new_page()
        page.route(
            "**/data/engine-release-history-v1.json",
            lambda route: route.fulfill(body="{}", content_type="application/json"),
        )
        page.goto(args.url.rstrip("/") + "/plugins.html")
        expect(page.locator("#diffspec")).to_be_visible()
        expect(page.locator("#r11-mods")).to_be_hidden()
        expect(
            page.locator('[data-engine-stack="main"] [data-stack-mod]')
        ).to_have_count(0)
        expect(page.locator("[data-pinned-release]")).to_have_count(0)
        page.close()
        browser.close()
    (args.output / "verification.json").write_text(
        json.dumps(receipts, ensure_ascii=False, indent=2) + "\n"
    )
    print(
        f"PASS: {len(receipts)} modes; product views, MOD people, effects and sources"
    )


if __name__ == "__main__":
    main()
