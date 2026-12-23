from __future__ import annotations

import json
import re
from pathlib import Path

from jsonschema import Draft7Validator

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = json.loads((ROOT / "data" / "ecosystem.json").read_text(encoding="utf-8"))
PORTFOLIO = json.loads(
    (ROOT / "data" / "repository-portfolio.json").read_text(encoding="utf-8")
)
PAGE = (ROOT / "plugins.html").read_text(encoding="utf-8")
SCRIPT = (ROOT / "assets" / "plugins-page.js").read_text(encoding="utf-8")
CATALOG_SCRIPT = (ROOT / "assets" / "ecosystem-catalog.js").read_text(encoding="utf-8")
STYLES = (ROOT / "assets" / "plugins.css").read_text(encoding="utf-8")
WORKSHOP_METADATA = json.loads(
    (ROOT / "data" / "plugin-workshop-metadata.json").read_text(encoding="utf-8")
)
WORKLOAD_NAVIGATION = json.loads(
    (ROOT / "data" / "plugin-workload-navigation.json").read_text(encoding="utf-8")
)
MOD_TAXONOMY = json.loads(
    (ROOT / "data" / "mod-taxonomy.json").read_text(encoding="utf-8")
)
PLUGIN_PERFORMANCE = json.loads(
    (ROOT / "data" / "plugin-performance.json").read_text(encoding="utf-8")
)
FRONTIER = json.loads(
    (ROOT / "data" / "leaderboard_frontier.json").read_text(encoding="utf-8")
)
CORE_CONTRIBUTORS = json.loads(
    (ROOT / "data" / "core_contributors.json").read_text(encoding="utf-8")
)
LEGACY_STANDARD = (ROOT / "docs" / "PLUGIN_STANDARD.md").read_text(encoding="utf-8")

REQUIRED_FIELDS = {
    "id",
    "name",
    "artifact_type",
    "system_role",
    "integration_contracts",
    "execution_planes",
    "deployment_topology",
    "delivery_model",
    "ownership",
    "repository_relationship",
    "maturity",
    "summary_en",
    "summary_zh",
    "evidence_level",
}
TOOL_MOD_ROLES = {
    "lifecycle_control_plane",
    "model_artifact_preparation",
    "offline_model_quantization",
    "profiling_analysis",
    "scheduler_policy_research",
    "telemetry_provider",
}


def by_id(component_id: str) -> dict:
    return next(item for item in REGISTRY["components"] if item["id"] == component_id)


def test_state_scheduler_is_absent_from_live_catalog_surfaces() -> None:
    assert "state-scheduler" not in {
        component["id"] for component in REGISTRY["components"]
    }
    assert "state-scheduler" not in MOD_TAXONOMY["components"]
    assert "state-scheduler" not in WORKSHOP_METADATA["plugins"]
    assert "state-scheduler" not in WORKLOAD_NAVIGATION["plugins"]
    assert "state-scheduler" not in SCRIPT


def test_mod_taxonomy_is_complete_typed_and_orthogonal() -> None:
    schema = json.loads(
        (ROOT / "data" / "schemas" / "mod_taxonomy_v2.schema.json").read_text(
            encoding="utf-8"
        )
    )
    Draft7Validator(schema).validate(MOD_TAXONOMY)
    assert MOD_TAXONOMY["schema_version"] == "mod-taxonomy/v2"
    profiles = MOD_TAXONOMY["components"]
    assert set(profiles) <= {item["id"] for item in REGISTRY["components"]}
    assert {profile["kind"] for profile in profiles.values()} == {
        "runtime_mod",
        "connector_mod",
        "tool_mod",
        "control_plane",
        "external_system",
        "retired",
    }
    assert all(
        set(profile) == {"kind", "capability", "phases", "lifecycle", "evidence"}
        and all(profile.values())
        and isinstance(profile["phases"], list)
        and len(profile["phases"]) == len(set(profile["phases"]))
        for profile in profiles.values()
    )
    assert profiles["betterscale"]["kind"] == "runtime_mod"
    assert profiles["mooncake"]["kind"] == "external_system"
    assert profiles["mooncake-vllm-connectors"]["kind"] == "connector_mod"
    assert profiles["traceloom"]["evidence"] == "no_performance_claim"
    assert profiles["vllm-hust-opset"]["evidence"] == "measured_beneficial"
    assert profiles["ascend-attention-boundary"]["kind"] == "runtime_mod"
    assert profiles["ascend-attention-boundary"]["evidence"] == (
        "runtime_effective_no_causal_attribution"
    )
    assert profiles["core-attention-boundary"]["kind"] == "runtime_mod"
    assert profiles["stateaxis-pipelined-weight-loading"]["capability"] == (
        "startup_deployment"
    )
    assert profiles["simllm-migration"] == {
        "kind": "runtime_mod",
        "capability": "kv_management",
        "phases": ["prefill", "state_lifecycle"],
        "lifecycle": "implemented_restricted",
        "evidence": "measured_not_beneficial",
    }


def test_mod_page_excludes_intellistream_repositories() -> None:
    expected_commit_prefixes = {
        "stateaxis-async-kv-transfer": "d8d8dd6cb",
        "stateaxis-automatic-prefix-cache": "9b0962232",
        "stateaxis-pipelined-weight-loading": "f5f4ffc30",
    }
    assert all(
        "github.com/intellistream/" not in (component.get("canonical_repository") or "")
        for component in REGISTRY["components"]
    )
    stateaxis_components = {
        component["id"]: component
        for component in REGISTRY["components"]
        if component["id"].startswith("stateaxis-")
    }
    assert set(stateaxis_components) == {
        *expected_commit_prefixes,
        "stateaxis-prefix-cache-policy",
    }
    policy = stateaxis_components["stateaxis-prefix-cache-policy"]
    assert (
        policy["canonical_repository"]
        == "https://github.com/vLLM-HUST/stateaxis-prefix-cache-policy"
    )
    assert policy["repository_visibility"] == "public"
    assert "vllm.prefix-cache-policy.v1" in policy["integration_contracts"]

    for component_id, commit_prefix in expected_commit_prefixes.items():
        component = stateaxis_components[component_id]
        source_commit = next(
            version.removeprefix("repository main @ ")
            for version in component["compatibility"]["versions"]
            if version.startswith("repository main @ ")
        )
        assert source_commit.startswith(commit_prefix)
        assert component["qualification"]
        assert component["latest_result"]
        assert component["public_effect_en"]
        assert component["public_effect_zh"]
        assert component["public_effect_status"] in {
            "measured",
            "validated",
            "inconclusive",
            "not-beneficial-in-tested-cell",
            "beneficial",
            "preview",
        }
        assert component["latest_result"] in component["public_effect_url"]


def test_simllm_keeps_history_but_surfaces_failed_answer_diagnostic() -> None:
    component = by_id("simllm-migration")
    assert component["public_surface"] is True
    assert component["maturity"] == "experimental"
    assert component["evidence_level"] == "performance_verified"
    assert component["public_effect_status"] == "not-beneficial-in-tested-cell"
    canonical = re.fullmatch(
        r"https://github\.com/vLLM-HUST/vllm-hust-benchmark/blob/[0-9a-f]{40}/"
        r"reports/simllm-issue3-ttft-admission-20261102/README\.md",
        component["public_effect_url"],
    )
    assert canonical
    assert "5/12" in component["public_effect_en"]
    assert "12/12" in component["public_effect_zh"]
    assert component["compatibility"]["status"] == "experimental"
    assert (
        "one-output-token similarity replay" in component["compatibility"]["models"][0]
    )
    performance = next(
        item
        for item in PLUGIN_PERFORMANCE["entries"]
        if item["id"] == "simllm-migration"
    )
    comparisons = performance["observations"][0]["comparisons"]
    assert performance["observations"][0]["diagnostic_only"] is True
    assert [(item["baseline"], item["candidate"]) for item in comparisons] == [
        (5.1964, 6.2558),
        (5.2563, 6.2435),
    ]
    assert WORKLOAD_NAVIGATION["plugins"]["simllm-migration"] == [
        "repeated_prefix_agent",
        "prefill_heavy",
        "memory_kv_pressure",
    ]
    assert "simllm-migration" in WORKSHOP_METADATA["plugins"]
    assert WORKSHOP_METADATA["plugins"]["simllm-migration"]["advisors"] == [
        {
            "name_zh": "罗瑞坤",
            "name_en": "Ruikun Luo",
            "relationship": "internal",
        }
    ]
    assert component["advisors"] == [
        {
            "name_zh": "罗瑞坤",
            "name_en": "Ruikun Luo",
            "relationship": "internal",
        }
    ]
    assert "VLLM_ASCEND_SIMLLM_ENABLED=1" in SCRIPT


def test_request_controller_is_an_external_ecpa_control_plane() -> None:
    component = by_id("request-throttling-controller")
    assert MOD_TAXONOMY["components"][component["id"]] == {
        "kind": "control_plane",
        "capability": "scheduling_routing",
        "phases": ["request_admission"],
        "lifecycle": "implemented_restricted",
        "evidence": "measured_beneficial",
    }
    assert component["artifact_type"] == "bridge"
    assert component["deployment_topology"] == "separate_application"
    assert component["delivery_model"] == "plugin_bundle"
    assert component["compatibility"]["status"] == "external_service"
    assert "external operator" in component["compatibility"]["requirements_en"]
    assert (
        "do not establish runtime effectiveness"
        in component["compatibility"]["requirements_en"]
    )
    assert "one narrow historical cell" in component["public_effect_en"]
    assert component["integration_contracts"] == [
        "vllm_hust.extension_manifest.v0.3",
        "request-throttling-controller.migration-identity.v1",
    ]
    assert WORKLOAD_NAVIGATION["plugins"][component["id"]] == [
        "high_concurrency",
        "latency_slo",
        "lifecycle_control",
    ]
    assert component["maintainers"] == ["yancanmao"]
    assert component["maintainer_profiles"] == [
        {"login": "yancanmao", "name": "毛言粲"}
    ]
    assert (
        WORKSHOP_METADATA["plugins"][component["id"]]["maintainers"][0]["login"]
        == "yancanmao"
    )
    assert (
        '"request-throttling-controller": "org.vllm-hust.request-throttling-controller"'
    ) in SCRIPT
    assert (
        "Operators start and stop the service. Runtime events confirm activation"
        in SCRIPT
    )


def test_reviewed_mods_reach_the_public_catalog() -> None:
    review = json.loads(
        (ROOT / "data" / "mod-implementation-review.json").read_text(encoding="utf-8")
    )
    published = {
        item["id"]: item
        for item in REGISTRY["components"]
        if item.get("public_surface", True)
    }
    for category in ("components", "additional_entry_points"):
        assert review[category]
        for key, record in review[category].items():
            assert key in published, f"{key} missing from the public registry"
            assert MOD_TAXONOMY["components"][key]["kind"] in {
                "runtime_mod",
                "connector_mod",
                "tool_mod",
                "control_plane",
            }
            assert WORKLOAD_NAVIGATION["plugins"][key]
            assert record["entry_points"]
            assert set(record["entry_points"]) <= set(
                published[key]["integration_surfaces"]
            ), key
            assert re.fullmatch(r"[0-9a-f]{40}", record["revision"])
            assert (
                published[key].get("upstream_creators")
                or WORKSHOP_METADATA["plugins"][key]["maintainers"]
            )


def test_registry_is_canonical_and_multidimensional() -> None:
    assert REGISTRY["schema_version"] == "1.0"
    assert REGISTRY["canonical_owner"] == "vLLM-HUST/vllm-hust-benchmark"
    assert len(REGISTRY["components"]) >= 15

    ids = [item["id"] for item in REGISTRY["components"]]
    assert len(ids) == len(set(ids))
    for item in REGISTRY["components"]:
        assert REQUIRED_FIELDS <= item.keys()
        assert "canonical_repository" in item or (
            item.get("repository_visibility") == "private"
            and item.get("public_surface") is False
        )
        assert item["execution_planes"]

    assert by_id("vllm-production-stack")["maturity"] == "supported"


def test_pegaflow_credits_upstream_and_scopes_local_adaptation_maintainers() -> None:
    expected = ["cybber695", "zhangshengxiang682"]
    expected_profiles = [
        {"login": "cybber695", "name": "陈彦博"},
        {"login": "zhangshengxiang682", "name": "张盛翔"},
    ]
    for component_id in ("pegaflow", "pegaflow-vllm-connectors"):
        component = by_id(component_id)
        assert component["maintainers"] == expected
        assert component["maintainer_profiles"] == expected_profiles
        assert component["ownership"] == "hust_maintained_external_integration"
        assert component["repository_relationship"] == "upstream_adaptation"
        assert component["contribution_scope"] == "local_adaptation"
        assert component["upstream_owner_zh"] == "派欧云团队"
        assert component["upstream_repository"] == (
            "https://github.com/novitalabs/pegaflow"
        )

    assert "外部 KV 状态服务" in by_id("pegaflow")["summary_zh"]
    assert (
        "验证配置为 Ascend 910B2、Qwen3.5-35B-A3B BF16、TP2/PP1，服务容量待测"
        in by_id("pegaflow")["summary_zh"]
    )
    connector_summary = by_id("pegaflow-vllm-connectors")["summary_zh"]
    assert "KV save/load" in connector_summary
    assert "fail-closed" in connector_summary
    assert "不负责启动、扩缩或修复" in connector_summary
    assert (
        "仅在 Ascend 910B2、Qwen3.5-35B-A3B BF16 的固定配置上形成性能证据"
        in connector_summary
    )
    assert 'adaptationMaintainers: "国产化适配制作者"' in SCRIPT
    assert 'upstreamOwner: "上游原项目"' in SCRIPT
    assert 'item.contribution_scope === "local_adaptation"' in SCRIPT


def test_catalog_groups_related_components_without_erasing_contracts() -> None:
    expected_groups = {
        "mooncake": {"mooncake", "mooncake-vllm-connectors"},
        "pegaflow": {"pegaflow", "pegaflow-vllm-connectors"},
    }
    for project_id, component_ids in expected_groups.items():
        components = [
            item
            for item in REGISTRY["components"]
            if item.get("catalog_project_id") == project_id
        ]
        assert {item["id"] for item in components} == component_ids
        primary_ids = {item["catalog_primary_component"] for item in components}
        assert len(primary_ids) == 1
        assert primary_ids <= component_ids
        assert all(
            item["catalog_role_en"] and item["catalog_role_zh"] for item in components
        )

    assert "function catalogProjects()" in SCRIPT
    assert "function projectComponentsPanel(items, primaryId)" in SCRIPT
    assert "copy().projectComponents" in SCRIPT
    assert "renderCard(project.primary, project.items, project.releaseItems)" in SCRIPT
    assert "card.dataset.projectComponentCount = String(projectItems.length)" in SCRIPT
    assert ".plugin-project-components" in STYLES
    assert 'entries: "个项目"' in SCRIPT
    assert 'entries: "projects"' in SCRIPT


def test_repeated_project_sources_are_grouped_or_explicitly_independent() -> None:
    public = [
        item
        for item in REGISTRY["components"]
        if item.get("public_surface", True) is not False
        and item["id"] in MOD_TAXONOMY["components"]
    ]

    def github_slug(url: str | None) -> str | None:
        match = re.match(r"https://github\.com/([^/]+/[^/]+)", url or "")
        return match.group(1).casefold() if match else None

    source_groups: dict[tuple[str, str], list[dict]] = {}
    for item in public:
        for source_kind, url in (
            ("canonical", item.get("canonical_repository")),
            ("upstream", item.get("upstream_repository")),
        ):
            slug = github_slug(url)
            if slug:
                source_groups.setdefault((source_kind, slug), []).append(item)

    repeated = [items for items in source_groups.values() if len(items) > 1]
    assert repeated
    for items in repeated:
        project_ids = {item.get("catalog_project_id") for item in items}
        grouped = len(project_ids) == 1 and None not in project_ids
        independent = all(
            item.get("catalog_independent") is True
            and item.get("catalog_independent_reason_en")
            and item.get("catalog_independent_reason_zh")
            for item in items
        )
        assert grouped or independent, [item["id"] for item in items]


def test_legacy_migration_cards_preserve_original_ownership() -> None:
    expected = {
        "prefix-router-migration": ["Amber1qq", "WMASTER123", "Adr1anZheng"],
        "knorm-migration": ["kotoriqaq0", "SuccinctPaul"],
        "pyramidkv-ascend-migration": ["Irisuko"],
        "slicegpt-migration": ["qingfengyuhuoda"],
    }
    for component_id, maintainers in expected.items():
        component = by_id(component_id)
        assert component["ownership"] == "original_contributor_maintained"
        assert component["maintainers"] == maintainers
        assert component["delivery_model"] == "plugin_bundle"
        assert component["maturity"] in {"incubating", "experimental"}
        assert component["canonical_repository"].startswith(
            "https://github.com/vLLM-HUST/"
        )

    assert "Original creators" in SCRIPT
    assert "原制作者" in SCRIPT
    assert "item.maintainers" in SCRIPT


def test_tiering_qualification_preserves_ownership_and_pinned_scope() -> None:
    item = by_id("kv-tiering-migration")
    assert item["maintainers"] == ["JieYang2001"]
    assert item["ownership"] == "original_contributor_maintained"
    assert item["delivery_model"] == "plugin_bundle"
    assert item["maturity"] == "experimental"
    assert item["compatibility"]["status"] == "experimental"
    assert "pinned setting only" in item["compatibility"]["models"][0]
    # These are public source commits.
    for revision in (
        "7ba646a780c3bd0a8906309ea59719f5ccf6187e",  # pragma: allowlist secret
        "cf1ea71e3e2cb81ab06267ef05eddb3e580ea20b",  # pragma: allowlist secret
    ):
        assert revision in SCRIPT
    assert "extension check org.vllm-hust.kv-tiering" in SCRIPT


def test_measured_cards_link_to_their_exact_benchmark_setting() -> None:
    assert "?setting=${encodeURIComponent(result.cohortId)}#settings" in SCRIPT
    assert 'zh ? "设定 ↗" : "Setting ↗"' in SCRIPT
    assert '"Frontier ↗"' not in SCRIPT


def test_mod_authors_can_review_the_full_test_contract_from_the_catalog() -> None:
    assert PAGE.index('id="plugin-catalog"') < PAGE.index("data-plugin-catalog")
    assert PAGE.index("data-plugin-catalog") < PAGE.index('id="mod-test-protocol"')
    assert "性能测试口径" in PAGE
    assert "Output length can be fixed or capped with early stopping" in PAGE
    assert "实际生成 token 吞吐与固定 token 预算吞吐采用不同的分子" in PAGE
    assert (
        "2e5af5cb84b8500dfa00c5799960803db4c1d5b3/reports/"
        "reproductions/native-mtp4-gamma4-20261027"
    ) in PAGE
    assert "function modTestReview(item, result)" in SCRIPT
    assert (
        "source_kind: 'normalized-frontier'"
        in (ROOT / "assets" / "plugin-performance.js").read_text()
    )
    assert "prepared_workload_sha256" in SCRIPT
    assert "tokenizer_fingerprint" in SCRIPT
    assert "runtime_base_commits" in SCRIPT
    assert "launch_command_redacted" in SCRIPT
    assert "历史记录的配置不全" in SCRIPT
    assert 'item.id === "vspec"' in SCRIPT
    assert ".mod-test-protocol-grid" in STYLES
    assert ".plugin-test-review" in STYLES


def test_system_role_is_independent_from_delivery_model() -> None:
    bidkv = by_id("bidkv")
    assert bidkv["system_role"] == "scheduler_policy"
    assert bidkv["delivery_model"] == "plugin_bundle"
    assert bidkv["integration_surfaces"] == [
        "vLLM-HUST preemption-policy API v1 (organization PR #11 merged)",
        "vLLM-HUST Extension Manager bundle",
    ]
    assert bidkv["maturity"] == "experimental"
    assert bidkv["compatibility"]["status"] == "verified"
    assert (
        "Qwen3.8-27B — artifact functional qualified; effectiveness matrix incomplete"
        in bidkv["compatibility"]["models"]
    )
    assert bidkv["functional_compatibility"]["status"] == "passed"
    assert {item["status"] for item in bidkv["effectiveness_qualifications"]} == {
        "beneficial",
        "inconclusive",
        "not-beneficial-in-tested-cell",
    }
    assert bidkv["runtime_state_dimensions"] == [
        "installed",
        "configured",
        "enabled",
        "runtimeEffective",
    ]

    ascend = by_id("vllm-ascend-hust")
    assert ascend["artifact_type"] == "platform_profile"
    assert ascend["delivery_model"] == "platform_distribution"

    assert "artifact_type" in SCRIPT
    assert "system_role" in SCRIPT
    assert "delivery_model" in SCRIPT
    assert "execution_planes" in SCRIPT
    assert 'document.documentElement.lang.toLowerCase().startsWith("zh")' in SCRIPT


def test_upstream_synchronized_hust_forks_are_a_separate_system_class() -> None:
    forks = {
        item["id"]: item
        for item in REGISTRY["components"]
        if item["repository_relationship"] == "upstream_sync_fork"
    }
    assert set(forks) == {
        "vllm-hust-runtime",
        "vllm-production-stack",
        "vllm-ascend-hust",
        "vllm-metal-hust",
        "triton-ascend-hust",
        "sglang-hust",
        "mooncake",
    }
    assert {item["upstream_repository"] for item in forks.values()} == {
        "https://github.com/vllm-project/vllm",
        "https://github.com/vllm-project/production-stack",
        "https://github.com/vllm-project/vllm-ascend",
        "https://github.com/vllm-project/vllm-metal",
        "https://github.com/triton-lang/triton-ascend",
        "https://github.com/sgl-project/sglang",
        "https://github.com/kvcache-ai/Mooncake",
    }
    assert all(item["delivery_model"] != "plugin_bundle" for item in forks.values())
    assert by_id("vllm-ascend-hust")["name"] == "vLLM Ascend HUST"
    assert (
        "Ascend platform distribution paired with vLLM-HUST"
        in by_id("vllm-ascend-hust")["summary_en"]
    )

    assert (
        "One place for upstream forks that carry required base-layer changes." in PAGE
    )
    assert "必须落在基座层的改动，统一由上游 fork 快速承载。" in PAGE
    assert "upstream_sync_fork" in SCRIPT
    assert 'let selectedType = "extensions"' in SCRIPT
    assert 'badge(copy().forkBadge, "upstream-fork")' in SCRIPT
    assert "forksTitle" in SCRIPT


def test_kv_systems_and_connectors_are_not_collapsed_into_plugins() -> None:
    mooncake = by_id("mooncake")
    mooncake_connectors = by_id("mooncake-vllm-connectors")
    pegaflow = by_id("pegaflow")
    pegaflow_connectors = by_id("pegaflow-vllm-connectors")

    assert mooncake["artifact_type"] == "external_system"
    assert mooncake["maturity"] == "supported"
    assert mooncake["integration_contracts"] == []
    assert mooncake["canonical_repository"] == (
        "https://github.com/vLLM-HUST/mooncake-hust"
    )
    assert mooncake["upstream_repository"] == ("https://github.com/kvcache-ai/Mooncake")
    assert mooncake_connectors["artifact_type"] == "bridge"
    assert mooncake_connectors["maturity"] == "supported"
    assert mooncake_connectors["canonical_repository"] == (
        "https://github.com/vllm-project/vllm"
    )
    assert mooncake_connectors["upstream_repository"] == (
        "https://github.com/kvcache-ai/Mooncake"
    )
    assert mooncake_connectors["integration_contracts"] == [
        "vllm.kv_connector.scheduler.v1",
        "vllm.kv_connector.worker.v1",
        "vllm.kv_connector.telemetry.v1",
    ]
    assert "0.3.11.post1 Ascend transport" in mooncake["summary_en"]
    assert "9-key save/load" in mooncake_connectors["summary_en"]
    assert "outage/recovery evidence" in mooncake_connectors["summary_en"]
    assert pegaflow["ownership"] == "hust_maintained_external_integration"
    assert pegaflow["integration_contracts"] == []
    assert pegaflow["canonical_repository"] == (
        "https://github.com/vLLM-HUST/pegaflow-hust"
    )
    assert pegaflow_connectors["integration_contracts"] == [
        "vllm_hust.extension_manifest.v0.3-experimental"
    ]
    assert pegaflow_connectors["integration_surfaces"] == [
        "vllm_hust_ext.providers",
        "vllm.general_plugins",
        "vllm.kv_transfer_config",
    ]
    assert pegaflow_connectors["execution_planes"] == ["api", "scheduler", "worker"]
    assert (
        "does not start, scale, or repair that service"
        in pegaflow_connectors["summary_en"]
    )
    assert "does not own stored-data lifecycle" in pegaflow_connectors["summary_en"]
    assert any(
        "ECPA Bundle 0.3 @ 14ca1d4" in version
        for version in pegaflow_connectors["compatibility"]["versions"]
    )

    assert "KV connector" in PAGE
    assert "state system" in PAGE
    assert "KV 状态系统" in PAGE
    assert "Read the pinned support and rollback matrix" in PAGE
    assert "NO-GO MATRIX" in PAGE


def test_extension_manager_and_production_stack_keep_distinct_ownership() -> None:
    manager = by_id("vllm-hust-extension-manager")
    production_stack = by_id("vllm-production-stack")
    assert production_stack["evidence_level"] == "integration_tested"
    assert production_stack["canonical_repository"] == (
        "https://github.com/vLLM-HUST/production-stack-hust"
    )
    assert production_stack["upstream_repository"] == (
        "https://github.com/vllm-project/production-stack"
    )
    assert "metrics-backed scaling" in production_stack["summary_en"]
    assert "real GLM Router failure/recovery" in production_stack["summary_en"]
    assert "amd64 is not required" in production_stack["summary_en"]
    assert (
        "self-hosted infrastructure is not a dependency"
        in production_stack["summary_en"]
    )

    assert manager["artifact_type"] == "tool"
    assert manager["system_role"] == "extension_management"
    assert manager["integration_surfaces"] == [
        "vllm_hust.extension_bundles",
        "vllm_hust_ext.providers",
    ]
    assert production_stack["artifact_type"] == "external_system"
    assert production_stack["system_role"] == "control_plane"
    assert production_stack["delivery_model"] == "helm_chart"


def test_versioned_contracts_are_separate_from_existing_surfaces() -> None:
    ascend = by_id("vllm-ascend-hust")
    metal = by_id("vllm-metal-hust")
    diffspec = by_id("diffspec")
    vspec = by_id("vspec")
    kvcompress = by_id("kvcompress-ascend")

    assert ascend["integration_contracts"] == [
        "vllm.platform.v1",
        "vllm.operator.v1",
        "vllm.model_runner.v1",
    ]
    assert metal["integration_surfaces"] == [
        "vllm.platform_plugins",
        "vllm.model_loader",
    ]
    assert diffspec["integration_contracts"] == [
        "vllm_hust.extension_manifest.v0.3-experimental"
    ]
    assert diffspec["integration_surfaces"] == [
        "vllm.general_plugins",
        "vllm.speculative_config",
        "vllm-ascend runtime patch surface",
    ]
    assert diffspec["execution_planes"] == ["scheduler", "worker", "native", "device"]
    assert "DiffSpec 48b1828" in diffspec["summary_en"]
    assert "Ascend 4e57439e" in diffspec["summary_en"]
    assert "Specforge Eagle3" in diffspec["summary_en"]
    assert (
        "Qwen/Qwen3.5-35B-A3B@59d61f3c — scoped functional regression passed"
        in diffspec["compatibility"]["models"]
    )
    assert (
        "jiapingW/Qwen3.5-35B-A3B-Eagle3-Specforge@d07a277e — required draft"
        in diffspec["compatibility"]["models"]
    )
    assert diffspec["functional_compatibility"]["status"] == "passed"
    assert diffspec["effectiveness_qualifications"][0]["status"] == "pending"
    assert diffspec["public_effect_status"] == "functional"
    assert diffspec["public_effect_url"].endswith("/diffspec/README.md")
    assert "1294c95" in diffspec["public_effect_en"]
    assert "remain unverified" in diffspec["public_effect_en"]
    assert vspec["integration_contracts"] == [
        "vllm_hust.extension_manifest.v0.3-experimental"
    ]
    assert vspec["integration_surfaces"] == [
        "vllm.general_plugins",
        "vllm_hust.extension_bundles",
        "ModelRegistry.register_model",
        "vspec",
        "vspec_school028_argmax",
        "org.vllm-hust.vspec",
        "org.vllm-hust.vspec-school028-argmax",
        "vspec_eval",
    ]
    assert vspec["execution_planes"] == ["scheduler", "worker", "native", "device"]
    assert vspec["compatibility"]["status"] == "verified"
    assert "1.518x" in vspec["public_effect_en"]
    assert vspec["public_effect_status"] == "measured"
    assert kvcompress["integration_contracts"] == [
        "vllm_hust.extension_manifest.v0.3-experimental"
    ]
    assert kvcompress["integration_surfaces"] == [
        "vllm.general_plugins",
        "vllm.kv_compression.provider",
        "vllm.kv_lifecycle",
    ]
    typed = {
        contract
        for item in REGISTRY["components"]
        for contract in item["integration_contracts"]
    }
    assert "vllm.platform" not in typed
    assert "vllm.operator" not in typed
    assert "vllm.model_runner" not in typed
    assert "integration_surfaces" in SCRIPT


def test_vspec_maintainer_uses_the_canonical_contributor_identity() -> None:
    canonical_names = {
        person["github_login"].casefold(): person["display_name"]
        for people in CORE_CONTRIBUTORS["member_profiles"].values()
        if isinstance(people, list)
        for person in people
        if isinstance(person, dict)
        and person.get("identity_confirmed") is True
        and person.get("github_login")
    }
    vspec = by_id("vspec")
    maintainer = WORKSHOP_METADATA["plugins"]["vspec"]["maintainers"][0]

    assert canonical_names["renty-0"] == "任天宇"
    assert vspec["maintainers"] == ["Renty-0"]
    assert vspec["maintainer_profiles"] == [
        {"login": "Renty-0", "name": canonical_names["renty-0"]}
    ]
    assert maintainer["login"] == "Renty-0"
    assert maintainer["name"] == canonical_names[maintainer["login"].casefold()]


def test_standardized_extensions_expose_honest_accessible_tooltips() -> None:
    assert "const quickStarts = {" in SCRIPT
    assert "bidkv: {" in SCRIPT
    assert "diffspec: {" in SCRIPT
    assert (
        "vllm-hust-ext @ git+https://github.com/vLLM-HUST/extension-manager.git"
        in SCRIPT
    )
    assert "pip install bidkv" in SCRIPT
    assert "extension enable org.vllm-hust.bidkv" in SCRIPT
    assert (
        "vllm-diffspec @ git+https://github.com/vLLM-HUST/vllm-ascend-hust-diffspec.git"
        in SCRIPT
    )
    assert "extension configure org.vllm-hust.diffspec --file diffspec.json" in SCRIPT
    assert "extension enable org.vllm-hust.diffspec" in SCRIPT
    assert "vspec: {" in SCRIPT
    assert "extension enable org.vllm-hust.vspec" in SCRIPT
    assert "vllm-hust-vspec-doctor --method eagle" in SCRIPT
    assert "latchmoe: {" in SCRIPT
    assert "latchmoe check" in SCRIPT
    assert "latchmoe serve /path/to/model" in SCRIPT
    assert '"pegaflow-vllm-connectors": {' in SCRIPT
    assert "extension check org.vllm-hust.pegaflow" in SCRIPT
    assert (
        "Operators manage the PegaFlow service and its data. The Manager checks service health"
        in SCRIPT
    )
    assert '"ascend-adaptive-quantized-kv": {' in SCRIPT
    assert "inspection is supported, enablement is intentionally refused" in SCRIPT
    assert 'action_zh: "检查命令"' in SCRIPT
    assert 'trigger.setAttribute("aria-label", `${item.name} ${action}`)' in SCRIPT
    assert 'element("button", "plugin-launch-icon")' in SCRIPT
    assert 'element("span", "plugin-launch-glyph", ">_")' in SCRIPT
    assert 'trigger.setAttribute("aria-describedby", tooltipId)' in SCRIPT
    assert 'trigger.setAttribute("aria-expanded", "false")' in SCRIPT
    assert 'if (event.key !== "Escape") return' in SCRIPT
    assert ".plugin-launcher:hover .plugin-launch-tooltip" in STYLES
    assert ".plugin-launcher:focus-within .plugin-launch-tooltip" in STYLES
    assert "plugins-page.js?v=" in PAGE


def test_mod_style_catalog_prioritizes_compatibility_and_keeps_details() -> None:
    expected = {
        "bidkv": (
            "verified",
            "vLLM-HUST (setting-specific pinned runtimes)",
            [
                "BidKV 0.2.1 measured @ a0cba97",
                "Manifest 0.3 @ 6f1fc75",
                "Qwen3.5 evidence merged @ edb7f09",
                "Qwen3.8 qualified runtime tree 199e0bd",
            ],
        ),
        "diffspec": (
            "experimental",
            "vLLM Ascend",
            [
                "Core 762f85b3 + Ascend 4e57439e + DiffSpec 48b1828",
                "Manifest 0.3 experimental",
            ],
        ),
        "latchmoe": (
            "verified",
            "vLLM Ascend HUST",
            [
                "Current package 0.3.0 @ 75b922b",
                "Manifest 0.3 @ f2cc19c",
                "Historical TP4 performance artifact 63781f3d · Core 762f85b3 + Ascend 4e57439e/seam-v2",
            ],
        ),
        "ascend-adaptive-quantized-kv": (
            "inspect_only",
            "vLLM Ascend",
            ["Manifest 0.3 @ 9f9844e", "Host contract pending"],
        ),
    }
    for component_id, (status, host, versions) in expected.items():
        profile = by_id(component_id)["compatibility"]
        assert profile["status"] == status
        assert profile["host"] == host
        assert profile["versions"] == versions
        assert profile["platforms"]
        assert profile["requirements_en"]
        assert profile["requirements_zh"]

    assert "function compatibilityPanel(item)" in SCRIPT
    assert "function compatibilityDetails(item)" in SCRIPT
    assert 'element("details", "plugin-technical-details")' in SCRIPT
    assert 'element("summary", "", copy().details)' in SCRIPT
    assert "copy().installRun" in SCRIPT
    assert "推理阶段与使用场景" in PAGE
    assert ".plugin-compatibility-facts" in STYLES


def test_workshop_view_opens_on_a_typed_mod_catalog() -> None:
    assert 'let selectedType = "extensions"' in SCRIPT
    assert "const isWorkshopMod = (item)" in SCRIPT
    assert "taxonomyProfile(item).kind" in SCRIPT
    assert (
        '["extensions", "runtime_mod", "connector_mod", "tool_mod", "control_plane", "external_system", "retired"]'
        in SCRIPT
    )
    assert 'element("div", "plugin-grid workshop-grid")' in SCRIPT
    assert 'element("div", "workshop-cover")' in SCRIPT
    assert "function coverTone(item)" in SCRIPT
    assert ".workshop-tone-lagoon .workshop-cover" in STYLES
    assert '"plugins-title": zh ? "MOD 目录" : "MOD catalog"' in SCRIPT
    assert 'body[data-page="plugins"] .technical-highlights' in STYLES
    assert 'body[data-page="plugins"] .plugin-standard' in STYLES
    assert ".repository-portfolio {" in STYLES
    assert 'body[data-page="plugins"] .repository-portfolio' not in STYLES
    assert 'body[data-page="plugins"] .workshop-grid' in STYLES
    assert (
        "visible.filter(project => productView(project.primary) === product)" in SCRIPT
    )
    assert "remaining.filter(project => project.kind === kind)" in SCRIPT


def test_workshop_supports_phase_first_scenario_discovery() -> None:
    assert WORKLOAD_NAVIGATION["schema_version"] == "plugin-workload-navigation/v1"
    traits = WORKLOAD_NAVIGATION["traits"]
    mappings = WORKLOAD_NAVIGATION["plugins"]
    assert traits["service_cold_start"]["label_zh"] == "服务冷启动"
    assert "stateaxis-pipelined-weight-loading" not in mappings
    organization_mods = {
        item["id"]
        for item in REGISTRY["components"]
        if (
            item["artifact_type"] in {"runtime_component", "bridge"}
            or item["system_role"] in TOOL_MOD_ROLES
        )
        and item["repository_relationship"] == "organization_native"
        and item.get("public_surface", True) is not False
        and item["delivery_model"]
        in {
            "plugin_bundle",
            "python_distribution",
            "migration_scaffold",
            "source_patch",
            "source_toolkit",
        }
        and (item.get("canonical_repository") or "").startswith(
            "https://github.com/vLLM-HUST/"
        )
    }
    verified_bridges = {
        item["id"]
        for item in REGISTRY["components"]
        if item["artifact_type"] == "bridge"
        and item.get("compatibility", {}).get("status") == "verified"
        and item.get("public_surface", True) is not False
        and item["canonical_repository"].startswith("https://github.com/")
    }
    measured_mods = {
        item["id"]
        for item in PLUGIN_PERFORMANCE["entries"]
        if by_id(item["id"]).get("public_surface", True) is not False
    }
    workshop_mods = organization_mods | verified_bridges | measured_mods
    visible_taxonomy = {
        component_id
        for component_id in MOD_TAXONOMY["components"]
        if by_id(component_id).get("public_surface", True) is not False
    }
    assert workshop_mods <= set(mappings)
    assert set(mappings) <= visible_taxonomy
    assert len(traits) >= 8
    for profile in traits.values():
        assert profile["label_en"] and profile["label_zh"]
        assert profile["description_en"] and profile["description_zh"]
    for plugin_traits in mappings.values():
        assert plugin_traits
        assert set(plugin_traits) <= set(traits)

    expected_phases = {
        "offline_preparation",
        "service_startup",
        "request_admission",
        "prefill",
        "decode",
        "state_lifecycle",
        "service_lifecycle",
        "observability",
    }
    visible_profiles = {
        component_id: profile
        for component_id, profile in MOD_TAXONOMY["components"].items()
        if by_id(component_id).get("public_surface", True) is not False
    }
    assert {
        phase for profile in visible_profiles.values() for phase in profile["phases"]
    } == expected_phases
    assert all(profile["phases"] for profile in visible_profiles.values())

    assert "推理阶段与使用场景" in PAGE
    assert "Inference stages and use cases" in PAGE
    assert "Catalog matching is not a performance guarantee." not in PAGE
    assert "data-phase-filters" in PAGE
    assert "data-phase-description" in PAGE
    assert 'data-source="./data/plugin-workload-navigation.json?v=' in PAGE
    assert "function renderDiscoveryNavigation()" in SCRIPT
    assert "function phaseTags(item)" in SCRIPT
    assert "function scenarioTags(item)" in SCRIPT
    assert "function matchesSelectedType(item)" in SCRIPT
    assert "renderDiscoveryNavigation();\n        renderCatalog();" in SCRIPT
    assert 'selectedPhase === "all"' in SCRIPT
    assert 'selectedScenario === "all"' in SCRIPT
    assert "taxonomyProfile(item).phases || []" in SCRIPT
    assert ".workload-filter.active" in STYLES
    assert ".plugin-phase-tag" in STYLES
    assert ".plugin-workload-tag" in STYLES


def test_workshop_uses_taxonomy_while_grouping_related_project_components() -> None:
    assert "registry.components.filter(isWorkshopMod)" in SCRIPT
    assert "matchesSelectedType(item) && matchesPhase && matchesScenario" in SCRIPT
    assert "taxonomyProfile(project.primary).kind" in SCRIPT
    assert '"connector_mod"' in SCRIPT
    assert '"external_system"' in SCRIPT
    assert "Model results cover runtime and connector MODs" in PAGE
    assert 'data-taxonomy="./data/mod-taxonomy.json?v=catalog-b1-r6-20261116"' in PAGE
    assert "async function fetchModTaxonomy(url)" in SCRIPT
    assert 'refreshUrl.searchParams.set("refresh", Date.now().toString())' in SCRIPT
    assert 'taxonomy = await request(refreshUrl, "reload")' in SCRIPT


def test_every_workshop_mod_has_synced_maintainers_and_repository_metrics() -> None:
    assert WORKSHOP_METADATA["schema_version"] == "plugin-workshop-metadata/v1"
    people_cards = {
        item["id"]
        for item in REGISTRY["components"]
        if item.get("public_surface", True) is not False
        and item.get("maintainers")
        and (item.get("canonical_repository") or "").startswith(
            "https://github.com/vLLM-HUST/"
        )
        and item["id"] in MOD_TAXONOMY["components"]
    }
    people_cards |= {"core-attention-boundary", "ascend-attention-boundary"}
    # External RIDE controllers carry their maintainers in the canonical catalog.
    refreshed_external = {"instance-controller", "kv-controller"}
    assert set(WORKSHOP_METADATA["plugins"]) - refreshed_external == people_cards
    public_catalog_ids = {
        item["id"]
        for item in REGISTRY["components"]
        if item.get("public_surface", True) is not False
        and item["id"] in MOD_TAXONOMY["components"]
    }
    without_metrics = public_catalog_ids - set(WORKSHOP_METADATA["plugins"])
    system_boundaries = {
        "mooncake",
        "mooncake-vllm-connectors",
        "ride-control-plane",
        "vllm-local-control-host",
        "ride-runtime-bridge",
    }
    assert all(
        component_id in system_boundaries
        or not by_id(component_id).get("maintainers")
        or not (by_id(component_id).get("canonical_repository") or "").startswith(
            "https://github.com/vLLM-HUST/"
        )
        for component_id in without_metrics
    )
    for plugin_id, plugin in WORKSHOP_METADATA["plugins"].items():
        assert plugin["maintainers"]
        assert all(
            person["login"] and person["name"] for person in plugin["maintainers"]
        )
        assert set(plugin["metrics"]) == {"stars", "forks", "open_pull_requests"}
        assert all(
            (
                value is None
                and by_id(plugin_id).get("repository_visibility") == "private"
            )
            or (isinstance(value, int) and value >= 0)
            for value in plugin["metrics"].values()
        )

    bidkv = WORKSHOP_METADATA["plugins"]["bidkv"]["maintainers"]
    diffspec = WORKSHOP_METADATA["plugins"]["diffspec"]["maintainers"]
    assert [(person["name"], person["login"]) for person in bidkv] == [
        ("王明琪", "MingqiWang-coder"),
        ("陈彦博", "cybber695"),
    ]
    assert [(person["name"], person["login"]) for person in diffspec] == [
        ("杜忠承", "dzcixy")
    ]
    assert WORKSHOP_METADATA["plugins"]["bidkv"]["advisors"] == [
        {
            "name_zh": "张书豪",
            "name_en": "Shuhao Zhang",
            "relationship": "internal",
        }
    ]
    assert WORKSHOP_METADATA["plugins"]["diffspec"]["advisors"] == [
        {"name_zh": "黄禹", "name_en": "Yu Huang", "relationship": "internal"}
    ]
    kvcompress = WORKSHOP_METADATA["plugins"]["kvcompress-ascend"]
    assert [
        (person["name"], person["login"]) for person in kvcompress["maintainers"]
    ] == [("张家万", "Jiawan23"), ("韦若皓", "kotoriqaq0"), ("刘思辰", "Seas0")]
    assert kvcompress["advisors"] == [
        {"name_zh": "万瑶", "name_en": "Yao Wan", "relationship": "internal"}
    ]
    assert "knorm-migration" in WORKSHOP_METADATA["plugins"]
    assert {
        advisor["name_zh"]
        for advisor in WORKSHOP_METADATA["plugins"]["quantized-kv-cache-migration"][
            "advisors"
        ]
    } == {"姚鹏程", "张书豪"}


def test_workshop_renders_synced_metadata_without_hardcoded_counts() -> None:
    assert 'data-metadata="./data/plugin-workshop-metadata.json?v=' in PAGE
    assert 'fetch(catalog.dataset.metadata, { cache: "no-cache" })' in SCRIPT
    assert "function communityPanel(item)" in SCRIPT
    assert "metadata.maintainers.forEach" in SCRIPT
    assert "metadata.metrics?.stars" in SCRIPT
    assert "metadata.metrics?.open_pull_requests" in SCRIPT
    assert "metadata.metrics?.forks" in SCRIPT
    assert "metadata.advisors" in SCRIPT
    assert ".plugin-maintainer" in STYLES
    assert ".plugin-advisors" in STYLES
    assert ".plugin-repo-metrics" in STYLES


def test_every_workshop_mod_publishes_an_evidence_linked_effect() -> None:
    workshop_mods = [
        item
        for item in REGISTRY["components"]
        if item["artifact_type"] in {"runtime_component", "bridge"}
        and item["repository_relationship"] == "organization_native"
        and item.get("public_surface", True) is not False
        and item["delivery_model"]
        in {
            "plugin_bundle",
            "python_distribution",
            "migration_scaffold",
            "source_patch",
        }
        and (item.get("canonical_repository") or "").startswith(
            "https://github.com/vLLM-HUST/"
        )
    ]
    assert workshop_mods
    archived_effects = {"hybrid-spec", "prefill-microflow"}
    assert {
        item["id"] for item in workshop_mods if not item.get("public_effect_en")
    } == archived_effects
    for item in workshop_mods:
        if item["id"] in archived_effects:
            assert not any(key.startswith("public_effect_") for key in item)
            continue
        assert item["public_effect_en"]
        assert item["public_effect_zh"]
        assert item["public_effect_status"] in {
            "measured",
            "validated",
            "functional",
            "preview",
            "pending",
            "inconclusive",
            "not-beneficial-in-tested-cell",
            "beneficial",
        }
        assert item["public_effect_url"].startswith("https://github.com/") or (
            item["public_effect_url"].startswith("./")
            and (ROOT / item["public_effect_url"].split("#")[0]).is_file()
        )
    assert "function publicEffectPanel(item)" in SCRIPT
    assert 'local(item, "public_effect")' in SCRIPT
    assert ".plugin-public-effect" in STYLES


def test_gdn_state_codec_publishes_ecpa_activation_and_negative_result() -> None:
    codec = by_id("gdn-state-codec")
    assert (
        codec["canonical_repository"] == "https://github.com/vLLM-HUST/gdn-state-codec"
    )
    assert codec["delivery_model"] == "plugin_bundle"
    assert codec["integration_contracts"] == [
        "vllm_hust.extension_manifest.v0.3-experimental",
        "vllm.general_plugins",
    ]
    assert codec["public_effect_status"] == "not-beneficial-in-tested-cell"
    assert "TTFT regressed in every cell" in codec["public_effect_en"]
    assert "0/4" in codec["public_effect_en"]
    assert "concurrency-2" in codec["public_effect_en"]
    assert codec["functional_compatibility"]["status"] == "passed"
    assert codec["runtime_state_dimensions"] == [
        "installed",
        "configured",
        "enabled",
        "runtimeEffective",
    ]
    assert codec["evidence_level"] == "performance_verified"


def test_withdrawn_stateaxis_mods_are_retained_only_as_non_public_history() -> None:
    withdrawn_ids = {
        "stateaxis-automatic-prefix-cache",
        "stateaxis-async-kv-transfer",
        "stateaxis-pipelined-weight-loading",
    }
    portfolio_by_name = {item["name"]: item for item in PORTFOLIO["repositories"]}

    for component_id in withdrawn_ids:
        component = by_id(component_id)
        assert component["public_surface"] is False
        assert component["ownership"] == "original_contributor_maintained"
        assert component["repository_relationship"] == "external_reference"
        assert component["advisors"] == []
        assert component_id in MOD_TAXONOMY["components"]
        assert component_id not in WORKSHOP_METADATA["plugins"]
        assert component_id not in WORKLOAD_NAVIGATION["plugins"]
        assert component_id not in portfolio_by_name
        assert component["repository_visibility"] == "private"
        assert not component.get("canonical_repository")
        assert component["maintainers"] == ["ShuhaoZhangTony"]


def test_visible_ecpa_mods_publish_manifest03_and_scoped_effects() -> None:
    manifest03_mods = {
        "bidkv",
        "diffspec",
        "latchmoe",
        "kvcompress-ascend",
        "kv-tiering-migration",
        "knorm-migration",
        "simllm-migration",
        "gdn-state-codec",
        "vllm-hust-opset",
    }
    for component_id in manifest03_mods:
        component = by_id(component_id)
        assert (
            "vllm_hust.extension_manifest.v0.3-experimental"
            in component["integration_contracts"]
        )
        assert all(
            "v0.2" not in contract for contract in component["integration_contracts"]
        )

    kvcompress = by_id("kvcompress-ascend")
    assert kvcompress["public_effect_status"] == "not-beneficial-in-tested-cell"
    assert "-3.55%" in kvcompress["public_effect_en"]

    toolkit = by_id("ascend-quant-toolkit")
    assert toolkit["public_effect_status"] == "preview"
    assert (
        "Online latency, throughput, quality and NPU execution remain untested"
        in toolkit["public_effect_en"]
    )


def test_quantization_entries_preserve_runtime_boundaries() -> None:
    adaptive = by_id("ascend-adaptive-quantized-kv")
    toolkit = by_id("ascend-quant-toolkit")
    latchmoe = by_id("latchmoe")

    assert adaptive["delivery_model"] == "python_distribution"
    assert adaptive["integration_contracts"] == [
        "vllm_hust.extension_manifest.v0.3-experimental"
    ]
    assert "import-only" in adaptive["summary_en"]
    assert "refuses enablement" in adaptive["summary_en"]
    assert toolkit["artifact_type"] == "tool"
    assert toolkit["system_role"] == "offline_model_quantization"
    assert "bundled fail-closed artifact validator" in toolkit["summary_en"]
    assert "内置校验器会拒绝无效产物" in toolkit["summary_zh"]
    assert (
        "Online serving requires typed loader and operator interfaces"
        in toolkit["summary_en"]
    )
    assert latchmoe["integration_surfaces"] == [
        "vllm.general_plugins",
        "vllm-ascend-hust MoE offload seam v2 (organization PR #9 merged)",
        "latchmoe validated launcher",
    ]
    assert "not applicable to dense Qwen3.8-27B" in latchmoe["summary_en"]
    assert "TP4 graph" in latchmoe["summary_en"]
    assert (
        "Qwen3-30B-A3B — current TP1 functional release scope; historical TP4 performance degraded"
        in latchmoe["compatibility"]["models"]
    )
    assert "Qwen3.8-27B — not applicable (dense)" in latchmoe["compatibility"]["models"]
    assert latchmoe["public_effect_status"] == "not-beneficial-in-tested-cell"
    assert latchmoe["repository_visibility"] == "private"
    assert all(
        value is None
        for value in WORKSHOP_METADATA["plugins"]["latchmoe"]["metrics"].values()
    )


def test_people_are_visible_without_expanding_technical_details() -> None:
    assert "if (community) card.append(community);" in SCRIPT
    assert "detailBody.append(community)" not in SCRIPT
    assert SCRIPT.index("if (community) card.append(community);") < SCRIPT.index(
        "const phases = phaseTags(item);"
    )
    assert 'community?.querySelector(".plugin-repo-metrics")' in SCRIPT
    assert "if (repositoryMetrics) detailBody.append(repositoryMetrics);" in SCRIPT
    assert "advisors: item.advisors || []" in SCRIPT
    assert "!metadata.metrics) return null" not in SCRIPT


def test_dark_surfaces_and_dense_metadata_keep_readable_colors() -> None:
    assert "plugins.css?v=mod-directory-20261214" in PAGE
    assert "plugins-page.js?v=tp2-diagnostics-20261213" in PAGE
    assert 'body[data-page="plugins"] .content-panel .highlights-head h2' in STYLES
    assert 'body[data-page="plugins"] .content-panel .highlight-lead h3' in STYLES
    assert 'body[data-page="plugins"] .content-panel .portfolio-head h2' in STYLES
    assert "color: #c7d4d1" in STYLES
    assert ".plugin-interface-label" in STYLES
    assert "font-size: 10px" in STYLES
    assert ".plugin-card:nth-child(3n) .plugin-launch-tooltip" in STYLES


def test_control_plane_remains_external_and_uses_a_bridge_contract() -> None:
    control_plane = by_id("ride-control-plane")
    remote_sidecar = by_id("ride-runtime-bridge")
    local_host = by_id("vllm-local-control-host")
    assert control_plane["artifact_type"] == "external_system"
    assert control_plane["system_role"] == "control_plane"
    assert control_plane["execution_planes"] == ["cluster_control"]
    assert control_plane["integration_contracts"] == []
    assert remote_sidecar["artifact_type"] == "bridge"
    assert remote_sidecar["system_role"] == "control_plane_bridge"
    assert remote_sidecar["deployment_topology"] == "sidecar"
    assert remote_sidecar["delivery_model"] == "python_distribution"
    assert remote_sidecar["maturity"] == "experimental"
    assert remote_sidecar["canonical_repository"] == (
        "https://github.com/vLLM-HUST/vllm-hust"
    )
    assert local_host["artifact_type"] == "bridge"
    assert local_host["system_role"] == "control_plane_bridge"
    assert local_host["execution_planes"] == ["api", "bridge"]
    assert local_host["delivery_model"] == "core_release"
    assert local_host["maturity"] == "experimental"
    assert local_host["canonical_repository"].endswith("/vllm-hust")
    assert local_host["integration_contracts"] == [
        "vllm.control.action.v1",
        "vllm.control.receipt.v1",
    ]
    assert remote_sidecar["evidence_level"] == "integration_tested"
    assert local_host["evidence_level"] == "integration_tested"
    assert "Engine、Control Plane、Continuum" in PAGE
    assert "admission" in PAGE
    assert "local host still owns HMAC, schemas, authorization, replay" in PAGE
    assert "catalog separates three layers" in PAGE
    assert "TLS 1.3 mutual-authentication sidecar" in PAGE
    assert "allowlists client certificate fingerprints" in PAGE
    assert "forwards exact bounded frames" in PAGE
    assert "production certificate issuance, revocation, audit" in PAGE
    assert "mutating action contracts remain release gates" in PAGE


def test_page_consumes_the_benchmark_owned_registry() -> None:
    assert 'data-source="./data/ecosystem.json?v=catalog-b1-r6-20261116"' in PAGE
    assert "data-stateaxis=" not in PAGE
    assert "stateaxis-topic-mods.json" not in SCRIPT
    assert (
        'data-metadata="./data/plugin-workshop-metadata.json?'
        'v=catalog-delist-20261106"' in PAGE
    )
    assert (
        'data-source="./data/plugin-workload-navigation.json?'
        'v=catalog-b1-r6-20261116"' in PAGE
    )
    assert (
        SCRIPT.count('payload.canonical_owner !== "vLLM-HUST/vllm-hust-benchmark"') == 2
    )
    assert 'payload.canonical_owner !== "vLLM-HUST/vllm-hust-docs"' not in SCRIPT


def test_browser_catalog_count_follows_the_canonical_mod_taxonomy() -> None:
    browser_check = (ROOT / "scripts" / "verify_betterscale_browser.py").read_text(
        encoding="utf-8"
    )
    assert "data/mod-taxonomy.json" in browser_check
    assert 'taxonomy[item["id"]]["kind"] == "retired"' in browser_check
    assert "ecosystem registry request failed" in SCRIPT
    assert "EcosystemCatalog.summarize(registry, taxonomy)" in SCRIPT
    assert "EcosystemCatalog.summarize(payload, taxonomy)" not in SCRIPT
    assert "data/plugins.json" not in PAGE


def test_adm_mod_catalog_keeps_the_published_comparator_and_runtime_scope() -> None:
    adm = by_id("adm")
    repo = "https://github.com/vLLM-HUST/ascend-distributed-metadata"
    assert adm["canonical_repository"] == repo
    assert adm["delivery_model"] == "python_distribution"
    assert adm["integration_contracts"] == [
        "vllm_hust.extension_manifest.v0.3-experimental"
    ]
    assert "vllm_hust.extension_bundles" in adm["integration_surfaces"]
    assert adm["maturity"] == "experimental"
    assert adm["compatibility"]["status"] == "verified"
    assert any(
        version.startswith("Core e1248fa")
        for version in adm["compatibility"]["versions"]
    )
    assert "previous published MOD" in adm["public_effect_en"]
    assert (
        "Individual rounds varied. Research recovery acceptance remains pending"
        in adm["public_effect_en"]
    )
    assert any(
        "ECPA 0.3 package 462e0750" in version
        for version in adm["compatibility"]["versions"]
    )
    assert "clean-wheel tested" in adm["compatibility"]["requirements_en"]
    assert WORKLOAD_NAVIGATION["plugins"]["adm"] == ["distributed_pipeline"]
    assert WORKSHOP_METADATA["plugins"]["adm"]["repository_url"] == repo
    assert (
        WORKSHOP_METADATA["plugins"]["adm"]["maintainers"][0]["login"]
        == "sad-and-bad1231"
    )
    assert WORKSHOP_METADATA["plugins"]["adm"]["advisors"] == [
        {
            "name_zh": "张书豪",
            "name_en": "Shuhao Zhang",
            "relationship": "internal",
        }
    ]
    evidence = next(
        item for item in PLUGIN_PERFORMANCE["entries"] if item["id"] == "adm"
    )
    assert evidence["url"] == adm["public_effect_url"]
    observation = next(
        item
        for item in evidence["observations"]
        if item["id"] == evidence["default_observation_id"]
    )
    assert observation["kind"] == "published-comparisons"
    assert len(observation["comparisons"]) == 3
    assert all("previous MOD" in row["scope"] for row in observation["comparisons"])


def test_repository_portfolio_is_separate_and_complete() -> None:
    assert PORTFOLIO["canonical_owner"] == "vLLM-HUST/vllm-hust-benchmark"
    assert PORTFOLIO["scope"] == "active_public_repositories_and_completed_archives"
    assert PORTFOLIO["inventory_as_of"] == "2026-11-13"
    assert len(PORTFOLIO["repositories"]) == 68
    names = {item["name"] for item in PORTFOLIO["repositories"]}
    assert {
        "agentx-bench",
        "extension-manager",
        "extension-template",
        "hust-agentperf",
        "hust-eval-client-frontierscience",
        "hust-eval-client-hle-verified",
        "hust-eval-client-mmlu-pro",
        "LMCache-Ascend",
        "patch-plugin-template",
        "ride",
        "ride-controller-demo",
        "swe-prefix-reuse",
        "vllm-hust",
        "pegaflow-hust",
        "vllm-ascend-mapped-kv-offload-hust",
        "vllm-ascend-MuxPD-hust",
        "vllm-ascend-hust-bidkv",
        "vllm-hust-cuda-mtp",
        "vllm-hust-opset",
        "vllm-hust-prefill-microflow",
        "vllm-hust-gdn-optimizations",
        "vllm-hust-runtime-micro-optimizations",
        "vllm-ascend-attention-optimizations",
        "vllm-hust-vSpec",
    } <= names
    assert "vllm-ascend" not in names
    assert not any("stateaxis" in name.lower() for name in names)
    assert not any("gennova" in name.lower() for name in names)
    assert all(item["public_surface"] is True for item in PORTFOLIO["repositories"])
    assert {
        "vllm-hust-prefix-router",
        "vllm-hust-kv-tiering",
        "vllm-hust-knorm",
        "vllm-ascend-pyramidkv-hust",
        "vllm-hust-slicegpt",
    } <= names
    upstream_forks = {
        item["name"]
        for item in PORTFOLIO["repositories"]
        if item["repository_role"] == "upstream_sync_fork"
    }
    assert upstream_forks == {
        "vllm-hust",
        "vllm-ascend-hust",
        "vllm-metal-hust",
        "triton-ascend-hust",
        "sglang-hust",
        "mooncake-hust",
        "production-stack-hust",
    }
    assert {
        item["portfolio_domain"]
        for item in PORTFOLIO["repositories"]
        if item["repository_role"] == "upstream_sync_fork"
    } == {"foundation_repositories"}
    assert (
        'foundation_repositories: { en: "Foundation repositories", zh: "基座仓库" }'
        in SCRIPT
    )
    assert 'left === "foundation_repositories"' in SCRIPT
    assert "必须落在基座层的改动，统一由上游 fork 快速承载" in PAGE
    assert "无法通过独立 MOD 交付" in PAGE

    pegaflow = next(
        item for item in PORTFOLIO["repositories"] if item["name"] == "pegaflow-hust"
    )
    assert pegaflow["repository_role"] == "upstream_adaptation"
    assert pegaflow["relation_to_runtime"] == "adapts_external_subsystem_for_ascend"
    assert pegaflow["component_ids"] == [
        "pegaflow",
        "pegaflow-vllm-connectors",
    ]
    vspec = next(
        item for item in PORTFOLIO["repositories"] if item["name"] == "vllm-hust-vSpec"
    )
    assert vspec["url"] == "https://github.com/vLLM-HUST/vllm-hust-vSpec"
    assert vspec["component_ids"] == ["vspec"]
    assert vspec["public_surface"] is True
    archived_bidkv = next(
        item
        for item in PORTFOLIO["repositories"]
        if item["name"] == "vllm-ascend-hust-bidkv"
    )
    assert archived_bidkv["repository_role"] == "completed_archive"
    assert archived_bidkv["lifecycle"] == "completed_archived"
    assert archived_bidkv["archive_classification"] == "completed_and_migrated"
    assert archived_bidkv["successor"] == "vLLM-HUST/vllm-hust-bidkv"
    assert archived_bidkv["completion_evidence"]["source_commit_short"] == "5ee80256"
    assert archived_bidkv["completion_evidence"]["release_published"] is False
    assert "Repository directory" in PAGE
    assert "已完成归档的条目附后继维护仓库链接" in PAGE
    assert (
        'data-source="./data/repository-portfolio.json?v=repository-portfolio-v16-foundation-repositories"'
        in PAGE
    )
    assert (
        'completed_archived: { en: "Completed · archived", zh: "已完成 · 已归档" }'
        in SCRIPT
    )
    assert ".plugin-badge.status-completed_archived" in STYLES
    assert '"repository-card completed-archive-card"' in SCRIPT
    assert ".completed-archive-card" in STYLES
    assert 'element("p", "repository-summary"' in SCRIPT
    assert "repository portfolio request failed" in SCRIPT


def test_new_migration_repositories_replace_legacy_page_links() -> None:
    expected = {
        "vllm-ascend-simllm-hust": "simllm-migration",
        "vllm-hust-unified-comm": "unified-communication-migration",
        "vllm-ascend-split-batch-hust": "split-batch-full-graph-migration",
        "vllm-hust-kv-transfer-observability": "kv-transfer-observability-migration",
        "vllm-ascend-layered-prefill-hust": "layered-prefill-migration",
        "vllm-hust-activation-sparsity": "activation-sparsity-migration",
        "vllm-hust-pipeline-microbatch": "pipeline-microbatch-migration",
        "vllm-hust-qos-scheduler": "qos-scheduler-migration",
    }
    repositories = {item["name"]: item for item in PORTFOLIO["repositories"]}
    for repository_name, component_id in expected.items():
        repository = repositories[repository_name]
        assert repository["url"] == f"https://github.com/vLLM-HUST/{repository_name}"
        assert repository["component_ids"] == [component_id]
        component = by_id(component_id)
        assert component["canonical_repository"] == repository["url"]
        promoted_statuses = {
            "quantized-kv-cache-migration": "experimental",
            "simllm-migration": "experimental",
            "unified-communication-migration": "experimental",
            "kv-transfer-observability-migration": "experimental",
            "pipeline-microbatch-migration": "verified",
        }
        expected_status = promoted_statuses.get(component_id, "inspect_only")
        assert component["compatibility"]["status"] == expected_status
        assert component["maturity"] in {"incubating", "experimental"}

    scheduler_lab = repositories["vllm-hust-scheduler-policy-lab"]
    assert scheduler_lab["public_surface"] is True
    assert scheduler_lab["repository_role"] == "research_workspace"
    assert scheduler_lab["component_ids"] == []

    assert "intellistream/vllm-hust-legacy" not in PAGE
    assert "intellistream/vllm-ascend-hust-legacy" not in PAGE
    assert "Host-Control Batching Plugin" not in PAGE
    assert "Runner Extension Transport Plugin" not in PAGE
    assert 'source_scaffold: { en: "Source scaffold", zh: "源码脚手架" }' in SCRIPT


def test_extension_standard_covers_core_and_host_providers() -> None:
    assert "Manifest `0.3`" in LEGACY_STANDARD
    assert "`0.3-experimental` remain readable migration inputs" in LEGACY_STANDARD
    assert "Core + Host Provider" in LEGACY_STANDARD
    assert "vllm_hust_ext.providers" in LEGACY_STANDARD
    assert "former entry-point-based Plugin Standard 1.0" in PAGE
    assert "Domain contracts first; bundles second." in PAGE
    assert "先定义领域契约，再定义 bundle 交付。" in PAGE
    assert (
        'uv pip install "https://github.com/vLLM-HUST/extension-manager/releases/download/'
        'v0.3.0/vllm_hust_ext-0.3.0-py3-none-any.whl"' in PAGE
    )
    assert "Install the pinned ECPA 0.3.0 GitHub Release wheel" in PAGE
    assert "activation_ready=false" in PAGE
    assert "vllm-hust-ext extension enable org.example.kv-adapter" in PAGE
    assert "vllm-hust-ext extension plan org.example.kv-adapter" in PAGE
    assert "vllm-hust-ext extension check org.example.kv-adapter" in PAGE
    assert "vllm-hust-ext run -- vllm serve MODEL" in PAGE
    assert "Only explicit <code>vllm-hust-ext</code> extension commands" in PAGE
    assert "ECPA 0.3 compatibility and component tests" in PAGE
    assert (
        "Each MOD and Provider keeps its own compatibility, rollback, device, and performance qualification"
        in PAGE
    )
    assert "Historical prototype evidence (superseded)" in PAGE
    assert "Normal vLLM import and startup never invoke the manager" in PAGE
    assert "external services and clusters remain operator-owned" in PAGE.lower()
    assert "kv-systems-and-connector-materialization.md" in PAGE
    assert "control-plane-and-runtime-bridge.md" in PAGE
    assert "platform-operator-model-runner-boundaries.md" in PAGE
    assert "plugin-standard-v1.0.pdf" not in PAGE


def test_public_copy_uses_ecosystem_language() -> None:
    assert "MOD catalog" in PAGE
    assert "MOD 目录" in PAGE
    assert "Extensions for inference, scheduling and agent workspaces" in PAGE
    assert "插件、连接器与控制面" in PAGE


def test_candidate_architecture_links_use_the_published_docs_branch() -> None:
    prefix = (
        "https://github.com/vLLM-HUST/vllm-hust-docs/blob/"
        "codex/ecosystem-architecture-reorganization/"
    )
    assert f"{prefix}architecture/ecosystem-architecture.md" in PAGE
    assert "vllm-hust-docs/blob/main/architecture/ecosystem-architecture.md" not in PAGE
    assert "PegaFlow is an external KV state system" in PAGE
    assert "multi-component platform profiles" in PAGE


def test_graduation_followups_and_external_advisors_are_visible() -> None:
    followups = [
        item["compatibility"]["followup_url"]
        for item in REGISTRY["components"]
        if item.get("compatibility", {}).get("followup_url")
    ]
    assert len(followups) == 14
    assert all(url.startswith("https://github.com/vLLM-HUST/") for url in followups)
    assert "profile.followup_url" in SCRIPT
    assert "plugin-compatibility-followup" in SCRIPT
    assert "external_contributor" in SCRIPT
    assert "plugin-external-advisor" in STYLES


def test_plugin_json_sources_match_their_schemas() -> None:
    sources = {
        "ecosystem_v1.schema.json": REGISTRY,
        "plugin_workshop_metadata_v1.schema.json": WORKSHOP_METADATA,
        "plugin_workload_navigation_v1.schema.json": WORKLOAD_NAVIGATION,
    }
    for schema_name, payload in sources.items():
        schema = json.loads(
            (ROOT / "data" / "schemas" / schema_name).read_text(encoding="utf-8")
        )
        Draft7Validator.check_schema(schema)
        Draft7Validator(schema).validate(payload)


def test_public_plugin_evidence_never_exposes_internal_machine_ids() -> None:
    published = "\n".join(
        (
            PAGE,
            LEGACY_STANDARD,
            json.dumps(REGISTRY, ensure_ascii=False),
        )
    )
    forbidden = (
        r"\b(?:server|host)\s*(?:91|112)\b",
        r"\b(?:91|112)\s*(?:server|host)\b",
        r"(?:服务器|宿主)\s*(?:91|112)\b",
        r"\b(?:91|112)\s*(?:服务器|宿主)",
        r"\b(?:91/112|112/91)\b",
        r"\b91\s*(?:and|与)\s*112\b",
        r"\b(?:91|112)/Qwen",
    )
    for pattern in forbidden:
        assert re.search(pattern, published, flags=re.IGNORECASE) is None, pattern


def test_confirmed_people_and_advisor_relationships_are_preserved() -> None:
    expected = {
        "kvcompress-ascend": (
            [("张家万", "Jiawan23"), ("韦若皓", "kotoriqaq0"), ("刘思辰", "Seas0")],
            "万瑶",
        ),
        "split-batch-full-graph-migration": (
            [("吴天宇", "Raing5Days"), ("李上上", "ilnnfover")],
            "郑龙",
        ),
    }
    for component_id, (people, advisor_name) in expected.items():
        metadata = WORKSHOP_METADATA["plugins"][component_id]
        assert [
            (person["name"], person["login"]) for person in metadata["maintainers"]
        ] == people
        assert any(
            advisor["name_zh"] == advisor_name and advisor["relationship"] == "internal"
            for advisor in metadata["advisors"]
        )

    for component_id in ("ascend-attention-boundary", "core-attention-boundary"):
        component = by_id(component_id)
        metadata = WORKSHOP_METADATA["plugins"][component_id]
        assert component["maintainer_profiles"] == [{"login": "xmdhb", "name": "曹哲"}]
        assert component["advisors"] == [
            {
                "name_zh": "张书豪",
                "name_en": "Shuhao Zhang",
                "relationship": "internal",
            }
        ]
        assert [
            (person["name"], person["login"]) for person in metadata["maintainers"]
        ] == [("曹哲", "xmdhb")]
        assert metadata["advisors"] == component["advisors"]

    expected_people = {
        "llm-serving-cost-pricing-model": ([("张书豪", "ShuhaoZhangTony")], []),
        "ascend-quant-toolkit": ([("王鸿坤", "aly16-k")], ["项翔"]),
        "slicegpt-migration": ([("王晨", "qingfengyuhuoda")], ["万瑶"]),
        "prefix-router-migration": (
            [
                ("郑凌峰", "Amber1qq"),
                ("王杰", "WMASTER123"),
                ("郑榆锦", "Adr1anZheng"),
            ],
            ["刘海坤", "张书豪"],
        ),
        "pegaflow": (
            [
                ("陈彦博", "cybber695"),
                ("张盛翔", "zhangshengxiang682"),
            ],
            ["张书豪"],
        ),
        "pegaflow-vllm-connectors": (
            [
                ("陈彦博", "cybber695"),
                ("张盛翔", "zhangshengxiang682"),
            ],
            ["张书豪"],
        ),
    }
    for component_id, (maintainers, advisors) in expected_people.items():
        metadata = WORKSHOP_METADATA["plugins"][component_id]
        assert [
            (person["name"], person["login"]) for person in metadata["maintainers"]
        ] == maintainers
        assert [advisor["name_zh"] for advisor in metadata["advisors"]] == advisors

    cost = by_id("llm-serving-cost-pricing-model")
    assert cost["maintainer_profiles"] == [
        {"login": "ShuhaoZhangTony", "name": "张书豪"}
    ]
    assert cost["advisors"] == []
    quant = by_id("ascend-quant-toolkit")
    assert quant["maintainer_profiles"] == [{"login": "aly16-k", "name": "王鸿坤"}]
    assert quant["advisors"] == [
        {
            "name_zh": "项翔",
            "name_en": "Xiang Xiang",
            "relationship": "internal",
        }
    ]

    pyramid = by_id("pyramidkv-ascend-migration")
    assert pyramid["public_surface"] is True
    assert pyramid["maintainer_profiles"] == [{"login": "Irisuko", "name": "毛瀚云"}]
    assert any(
        advisor["name_zh"] == "罗瑞坤" and advisor["relationship"] == "internal"
        for advisor in pyramid["advisors"]
    )

    pipeline = WORKSHOP_METADATA["plugins"]["pipeline-microbatch-migration"]
    assert [
        (person["name"], person["login"]) for person in pipeline["maintainers"]
    ] == [("徐晨曦", "xsun2001")]
    assert pipeline["advisors"] == [
        {
            "name_zh": "Chen Xinyu",
            "name_en": "Chen Xinyu",
            "relationship": "external_contributor",
            "affiliation_en": "HKUST (Guangzhou)",
            "affiliation_zh": "香港科技大学（广州）",
        }
    ]


def test_unfinished_mods_have_safe_inspection_commands_and_owner_issues() -> None:
    inspectable = {
        "split-batch-full-graph-migration",
        "layered-prefill-migration",
        "activation-sparsity-migration",
        "qos-scheduler-migration",
    }
    for component_id in inspectable:
        compatibility = by_id(component_id)["compatibility"]
        assert compatibility["status"] == "inspect_only"
        assert compatibility["python"] == [">=3.10"]
        assert "Manifest 0.2-experimental" in compatibility["versions"]
        assert compatibility["followup_url"].startswith("https://github.com/vLLM-HUST/")
        assert f'"{component_id}"' in SCRIPT

    assert "Import-only contract package" in SCRIPT
    assert 'pip install "git+${item.canonical_repository}.git"' in SCRIPT
    assert "vllm-hust-ext extension inspect ${extensionId}" in SCRIPT
    assert "vllm-hust-ext extension check ${extensionId}" in SCRIPT
    assert "function installationStatus(item)" in SCRIPT


def test_unified_communication_is_host_integrated_and_hardware_restricted() -> None:
    component = by_id("unified-communication-migration")
    assert component["ownership"] == "original_contributor_maintained"
    assert component["maintainers"] == ["machuanhu"]
    assert component["advisors"][0]["name_zh"] == "王雄"
    assert component["maturity"] == "experimental"
    assert component["compatibility"]["status"] == "experimental"
    assert "vllm-hust merge 8ec6ac0" in component["compatibility"]["versions"]
    assert component["public_effect_url"].endswith("/vllm-hust/pull/74")
    assert "multi-device" in component["compatibility"]["requirements_en"]

    taxonomy = MOD_TAXONOMY["components"]["unified-communication-migration"]
    assert taxonomy == {
        "kind": "runtime_mod",
        "capability": "parallel_communication",
        "phases": ["prefill", "decode"],
        "lifecycle": "implemented_restricted",
        "evidence": "host_integrated_hardware_validation_pending",
    }

    repository = next(
        item
        for item in PORTFOLIO["repositories"]
        if item["name"] == "vllm-hust-unified-comm"
    )
    assert repository["relation_to_runtime"] == "provides_communication_host_provider"
    assert repository["lifecycle"] == "implemented_restricted"
    maintainers = WORKSHOP_METADATA["plugins"]["unified-communication-migration"][
        "maintainers"
    ]
    assert [person["login"] for person in maintainers] == ["machuanhu"]


def test_promoted_runtime_entries_publish_current_hardware_contracts() -> None:
    quantized = by_id("quantized-kv-cache-migration")
    assert quantized["compatibility"]["status"] == "experimental"
    assert quantized["evidence_level"] == "hardware_verified"
    assert quantized["public_effect_status"] == "validated"
    assert "ACL Graph replay" in quantized["public_effect_en"]
    assert "three OpenAI API requests" in quantized["public_effect_en"]
    assert "Paired performance testing is pending" in quantized["public_effect_en"]

    pipeline = by_id("pipeline-microbatch-migration")
    assert pipeline["compatibility"]["status"] == "verified"
    assert pipeline["evidence_level"] == "performance_verified"
    assert "ECPA launched" in pipeline["compatibility"]["requirements_en"]
    assert pipeline["compatibility"]["followup_url"].endswith("/issues/3")


def test_compatibility_gaps_follow_current_repository_contracts() -> None:
    kvcompress = by_id("kvcompress-ascend")["compatibility"]
    assert kvcompress["status"] == "verified"
    assert kvcompress["versions"] == [
        "vLLM-HUST 0.25.1+frontier.unified",
        "vLLM-Ascend-HUST 0.25.1rc1",
        "Measured KVCompress artifact 2ca0f933",
        "Manifest 0.3 @ 784bb0d",
        "Current compatibility head d5507c2 (per-layer MTP graph replay; no performance transfer)",
    ]
    assert kvcompress["python"] == [">=3.10,<3.15"]
    assert kvcompress["platforms"] == ["Ascend 910B2 · TP2 · FULL_AND_PIECEWISE graph"]
    assert kvcompress["models"] == ["Qwen3.5-35B-A3B — unified BF16 setting verified"]
    assert kvcompress["followup_url"].endswith("/issues/2")
    knorm = by_id("knorm-migration")["compatibility"]
    assert knorm["status"] == "inspect_only"
    assert knorm["versions"][0].startswith("ECPA 0.3 package ")
    pyramidkv = by_id("pyramidkv-ascend-migration")["compatibility"]
    assert pyramidkv["status"] == "experimental"
    assert pyramidkv["versions"][0].startswith("PyramidKV merge ")


def test_kvcompress_starter_uses_ecpa_and_frontier_runtime_features() -> None:
    for expected in (
        "vllm-hust-ext extension check org.vllm-hust.ascend-kvcompress",
        "vllm-hust-ext extension enable org.vllm-hust.ascend-kvcompress",
        "vllm-hust-ext run -- python -m vllm.entrypoints.cli.main serve",
        "VLLM_ASCEND_KVCOMPRESS_CONFIG",
        "--tensor-parallel-size 2",
        "--pipeline-parallel-size 1",
        "--dtype bfloat16",
        "--max-model-len 262144",
        "--max-num-seqs 16",
        "--max-num-batched-tokens 4096",
        "--enable-prefix-caching",
        "--mamba-cache-mode align",
        "--async-scheduling",
        '"cudagraph_mode":"FULL_AND_PIECEWISE"',
        '"method":"mtp","num_speculative_tokens":2',
        "--kv-cache-memory-bytes 26038239232",
    ):
        assert expected in SCRIPT
    assert "--no-async-scheduling" not in SCRIPT


def test_betterscale_uses_the_shared_mod_catalog():
    assert WORKLOAD_NAVIGATION["plugins"]["betterscale"] == ["distributed_pipeline"]
    assert WORKLOAD_NAVIGATION["traits"]["distributed_pipeline"]["label_zh"] == "分布式"
    assert by_id("betterscale")["documentation_url"] == "./betterscale.html"
    assert by_id("betterscale")["repository_visibility"] == "private"
    assert 'id="betterscale" class="bs-feature"' not in PAGE


def test_frozen_r6_mods_have_discoverable_cards():
    existing = (
        "betterscale",
        "kv-materialization-arrival-control",
        "prefill-microflow",
    )
    bundled = ("hust-m01-correction", "hust-joint-packed")
    for component_id in (*existing, *bundled):
        assert "B1 r6" in by_id(component_id)["summary_en"]
        assert MOD_TAXONOMY["components"][component_id]["kind"] == "runtime_mod"
    for component_id in bundled:
        item = by_id(component_id)
        assert item["canonical_repository"] is None
        assert item["repository_visibility"] == "private"
        link = item["documentation_url"]
        assert link.startswith("./data/") and (ROOT / link).is_file()
        assert "memory_kv_pressure" in WORKLOAD_NAVIGATION["plugins"][component_id]


def test_non_runnable_descriptors_scaffolds_and_legacy_carriers_are_not_published():
    unpublished = {
        "ascend-adaptive-quantized-kv",
        "dla",
    }
    for component_id in unpublished:
        assert by_id(component_id)["public_surface"] is False
    assert unpublished.isdisjoint(WORKLOAD_NAVIGATION["plugins"])
    assert unpublished.isdisjoint(WORKSHOP_METADATA["plugins"])


def test_performance_evidence_cannot_override_the_publication_gate():
    measured = {
        "adm",
        "betterscale",
        "pipeline-microbatch-migration",
        "kvcompress-ascend",
        "bidkv",
        "dla",
        "kv-tiering-migration",
        "latchmoe",
        "vspec",
    }
    assert "if (performanceResults.has(item.id)) return null" not in SCRIPT
    assert 'item.public_surface !== false || kind === "retired"' in SCRIPT
    assert "isPerformanceCandidate(item)" in SCRIPT
    performance_ids = {item["id"] for item in PLUGIN_PERFORMANCE["entries"]}
    assert measured <= performance_ids
    hidden_measured = {"dla"}
    assert all(
        by_id(component_id)["public_surface"] is False
        for component_id in hidden_measured
    )
    assert hidden_measured.isdisjoint(WORKLOAD_NAVIGATION["plugins"])
    assert hidden_measured.isdisjoint(WORKSHOP_METADATA["plugins"])
    assert measured - hidden_measured <= set(WORKLOAD_NAVIGATION["plugins"])


def test_performance_defaults_match_catalog_models_and_evidence_sources() -> None:
    assert PLUGIN_PERFORMANCE["schema_version"] == "plugin-performance/v8"
    cohorts = {item["id"]: item for item in FRONTIER["cohorts"]}
    for entry in PLUGIN_PERFORMANCE["entries"]:
        observation = next(
            item
            for item in entry["observations"]
            if item["id"] == entry["default_observation_id"]
        )
        if observation["kind"] == "published-comparisons":
            model = observation["comparisons"][0]["model_label"]
        else:
            point = next(
                item
                for item in FRONTIER["points"]
                if item["load"].get("concurrency_series") == observation["series_id"]
            )
            model = cohorts[point["cohort_id"]]["model"]["label"]
        compatibility = by_id(entry["id"]).get("compatibility", {})
        assert model in " | ".join(compatibility.get("models", [])), entry["id"]
        evidence_url = observation.get("url", entry.get("url", ""))
        assert evidence_url.startswith("https://"), entry["id"]

    assert all(
        entry["id"] != "mooncake-vllm-connectors"
        for entry in PLUGIN_PERFORMANCE["entries"]
    )
    mooncake = by_id("mooncake-vllm-connectors")
    assert (
        "Performance measurements for AscendStoreConnector + Mooncake are recorded separately"
        in mooncake["public_effect_en"]
    )
    assert (
        "AscendStoreConnector + Mooncake 的性能测试单独记录"
        in mooncake["public_effect_zh"]
    )

    observation_ids = {
        observation["id"]
        for entry in PLUGIN_PERFORMANCE["entries"]
        for observation in entry["observations"]
    }
    assert (
        "kv-materialization-arrival-control:qwen25-7b-m2-controller" in observation_ids
    )
    assert "kvcompress-ascend:qwen25-coder-14b-long-context-910b2" in observation_ids
    assert not any(
        observation_id.endswith("-historical") for observation_id in observation_ids
    )


def test_plugin_measurements_revalidate_instead_of_reusing_a_stale_cache_key() -> None:
    assert "plugin-performance.js?v=mod-review-20261110" in PAGE
    assert "plugin-performance.json?v=effects-20261030" in SCRIPT
    assert "leaderboard_frontier.json?v=ecpa-final-20261009" in SCRIPT
    assert '{ cache: "no-cache" }' in SCRIPT
    assert "benchmark-settings-20260929" not in SCRIPT
    assert "tool-mods-20260929" not in PAGE
    assert "workshop-metadata-v17-clm" not in PAGE
    assert (
        'data-metadata="./data/plugin-workshop-metadata.json?v=catalog-delist-20261106"'
        in PAGE
    )
    assert "catalog-b1-r6-20261116" in PAGE


def test_bidkv_copy_reports_the_new_cell_without_erasing_old_boundaries() -> None:
    assert "+13.83% geometric mean" in PAGE
    assert "几何平均为 +13.83%" in PAGE
    assert "10 and 7 active selections" in PAGE
    assert "10 与 7 次有效选择" in PAGE
    assert "older Qwen3.8 FULL_DECODE_ONLY matrix" in PAGE
    assert "旧 Qwen3.8 FULL_DECODE_ONLY 矩阵" in PAGE


def test_compact_greedy_incubator_is_not_in_public_catalog():
    assert "ascend-compact-greedy" not in {
        item["id"] for item in REGISTRY["components"]
    }
    assert "ascend-compact-greedy" not in WORKSHOP_METADATA["plugins"]
    assert "ascend-compact-greedy" not in WORKLOAD_NAVIGATION["plugins"]


def test_traceloom_is_a_peer_runtime_mod_with_an_offline_python_interface():
    item = by_id("traceloom")
    assert item["artifact_type"] == "runtime_component"
    assert item["system_role"] == "profiling_analysis"
    assert MOD_TAXONOMY["components"]["traceloom"] == {
        "kind": "tool_mod",
        "capability": "observability_evaluation",
        "phases": ["observability"],
        "lifecycle": "implemented",
        "evidence": "no_performance_claim",
    }
    assert item["delivery_model"] == "python_distribution"
    assert item["documentation_url"] == "./traceloom.html"
    assert item["compatibility"]["status"] == "experimental"
    assert WORKLOAD_NAVIGATION["plugins"]["traceloom"] == ["profiling_analysis"]
    project = (ROOT / "traceloom.html").read_text()
    assert "pip install traceloom==0.1.4" in project
    assert "traceloom.vllm.TracingAsyncScheduler" in project
    assert "traceloom.analyze" in project
    assert "result.query" in project
    assert "result.export_perfetto" in project
    assert "transport-worker.patch" in project
    assert "not device busy time" in project
    snapshot = json.loads((ROOT / "data/traceloom-capture.json").read_text())
    assert len(snapshot["lanes"][0]["intervals"]) == 4
    assert len(snapshot["lanes"][1]["intervals"]) == 4
    assert all(
        0 <= interval["start_us"] < snapshot["span_us"] and interval["duration_us"] > 0
        for lane in snapshot["lanes"]
        for interval in lane["intervals"]
    )


def test_tool_mods_are_grouped_without_performance_placeholders():
    profiler = by_id("request-lifecycle-profiler")
    assert profiler["system_role"] == "telemetry_provider"
    assert MOD_TAXONOMY["components"]["ascend-quant-toolkit"]["kind"] == "tool_mod"
    assert MOD_TAXONOMY["components"]["slicegpt-migration"]["kind"] == "tool_mod"
    assert MOD_TAXONOMY["components"]["clm-lifecycle"]["kind"] == "control_plane"
    assert (
        "isPerformanceCandidate(item) && Number.isFinite(performance?.gain)" in SCRIPT
    )
    assert '["tool_mod", copy().toolMods]' in SCRIPT
    assert "!isPerformanceCandidate(item)" in SCRIPT

    visible_tools = {
        "ascend-quant-toolkit",
        "slicegpt-migration",
        "request-lifecycle-profiler",
        "kv-transfer-observability-migration",
        "traceloom",
        "clm-lifecycle",
        "tricard-clm-lifecycle",
        "quality-bounded-inference",
        "llm-serving-cost-pricing-model",
    }
    assert all(
        by_id(component_id).get("public_surface", True)
        for component_id in visible_tools
    )
    assert visible_tools <= set(WORKLOAD_NAVIGATION["plugins"])
    assert MOD_TAXONOMY["components"]["scheduler-policy-lab"]["kind"] == "tool_mod"
    assert MOD_TAXONOMY["components"]["scheduler-policy-lab"]["evidence"] == (
        "host_integration_pending"
    )


def test_new_ecpa_descriptors_are_listed_with_truthful_activation_boundaries():
    profiler = by_id("request-lifecycle-profiler")
    assert profiler["compatibility"]["status"] == "experimental"
    assert "7c6155b7" in profiler["compatibility"]["versions"][1]
    assert "actual finish, preemption, or KV-reclaim callback" in profiler["summary_en"]

    kv_observer = by_id("kv-transfer-observability-migration")
    assert kv_observer["public_surface"] is True
    assert kv_observer["compatibility"]["status"] == "experimental"
    assert "05fcf5cd" in kv_observer["compatibility"]["versions"][0]
    assert "5a820400" in kv_observer["compatibility"]["versions"][1]
    assert "vllm.kv-transfer.observer.v2" in kv_observer["integration_contracts"]
    assert "v2-correlated recovery chains" in kv_observer["summary_en"]
    assert (
        "Release-level NPU qualification and performance tests are pending"
        in kv_observer["public_effect_en"]
    )

    runtime = by_id("vllm-hust-runtime")
    assert "vllm.kv-transfer.observer.v2" in runtime["integration_contracts"]
    assert "default-off" in runtime["summary_en"]

    tricard = by_id("tricard-clm-lifecycle")
    assert tricard["compatibility"]["status"] == "experimental"
    assert "1d141da1" in tricard["compatibility"]["versions"][1]
    assert "external controller remains operator-owned" in tricard["summary_en"]

    quality = by_id("quality-bounded-inference")
    assert quality["compatibility"]["status"] == "inspect_only"
    assert "b2ed0136" in quality["compatibility"]["versions"][1]
    assert "remain fail closed" in quality["summary_en"]
    assert (
        "before a mechanism may be treated as activated"
        in quality["compatibility"]["requirements_en"]
    )
    assert quality["maturity"] == "incubating"
    assert quality["compatibility"]["status"] not in {
        "ready",
        "verified",
        "experimental",
    }

    cost = by_id("llm-serving-cost-pricing-model")
    assert cost["compatibility"]["status"] == "inspect_only"
    assert "1559df80" in cost["compatibility"]["versions"][1]
    assert "removes the misleading in-process load marker" in cost["summary_en"]

    assert (
        WORKSHOP_METADATA["plugins"]["tricard-clm-lifecycle"]["repository_url"]
        == tricard["canonical_repository"]
    )
    assert (
        '"request-lifecycle-profiler": "org.vllm-hust.request-lifecycle-profiler"'
        in SCRIPT
    )
    assert (
        '"quality-bounded-inference": "org.intellistream.quality-bounded-inference"'
        in SCRIPT
    )
    assert (
        '"llm-serving-cost-pricing-model": '
        '"org.vllm-hust.llm-serving-cost-pricing-model"'
    ) in SCRIPT
    assert "extension enable org.vllm-hust.tricard-clm" in SCRIPT
    assert "extension plan org.vllm-hust.tricard-clm" in SCRIPT
    assert "external controller remains operator-owned" in SCRIPT
    assert "extension enable org.vllm-hust.ascend-distributed-metadata" in SCRIPT
    assert "Runtime events confirm activation. The published test used DP4" in SCRIPT
    for component_id in (
        "tricard-clm-lifecycle",
        "quality-bounded-inference",
        "llm-serving-cost-pricing-model",
    ):
        assert component_id in WORKLOAD_NAVIGATION["plugins"]


def test_clm_is_cataloged_as_a_tool_control_plane_without_a_speedup_claim():
    clm = by_id("clm-lifecycle")
    assert clm["artifact_type"] == "runtime_component"
    assert clm["system_role"] == "lifecycle_control_plane"
    assert clm["compatibility"]["versions"] == [
        "vllm-hust-clm-lifecycle 0.1.1",
        "ECPA manifest 0.3",
    ]
    assert clm["repository_visibility"] == "private"
    assert "Tests cover reporting and lifecycle management" in clm["public_effect_en"]
    assert WORKLOAD_NAVIGATION["plugins"]["clm-lifecycle"] == [
        "lifecycle_control",
        "repeated_prefix_agent",
    ]
    assert (
        WORKSHOP_METADATA["plugins"]["clm-lifecycle"]["maintainers"][0]["login"]
        == "xiehanlong834-gif"
    )
    assert set(WORKSHOP_METADATA["plugins"]["clm-lifecycle"]["metrics"].values()) == {
        None
    }
    assert '"clm-lifecycle": "org.vllm-hust.clm-lifecycle"' in SCRIPT
    assert "python -m pip install vllm-hust-clm-lifecycle==0.1.1" in SCRIPT


def test_instance_controller_uses_the_control_plane_catalog_grid() -> None:
    assert '<section id="instance-controller"' not in PAGE
    assert by_id("instance-controller")["system_role"] == "lifecycle_control_plane"
    assert MOD_TAXONOMY["components"]["instance-controller"]["kind"] == "control_plane"
    assert "lifecycle_control" in WORKLOAD_NAVIGATION["plugins"]["instance-controller"]


def test_kv_controller_reports_the_two_experiments_in_the_control_plane_catalog() -> (
    None
):
    item = by_id("kv-controller")
    taxonomy = MOD_TAXONOMY["components"]["kv-controller"]
    assert item["maturity"] == "experimental"
    assert item["compatibility"]["status"] == "external_service"
    assert taxonomy["kind"] == "control_plane"
    assert taxonomy["evidence"] == "measured_mixed"
    assert "1.51%" in item["public_effect_zh"]
    assert "2.07%" in item["public_effect_zh"]
    assert any("16.37%" in detail for detail in item["public_effect_detail_zh"])
    assert item["public_effect_url"].endswith(
        "/reports/kv-controller-swe-smith-20261114"
    )
