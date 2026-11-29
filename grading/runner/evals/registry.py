from collections.abc import Awaitable, Callable

from pydantic import BaseModel

from runner.evals.models import EvalIds, EvalImplInput, EvalType
from runner.helpers.models import HelperIds
from runner.models import (
    CustomViewFilter,
    FilterComparison,
    TaskFieldOptionGroup,
    TaskFieldSchema,
    TaskFieldType,
    VerifierResult,
)

from .ace_criterion_verifier import ace_criterion_verifier_eval
from .adp import (
    adp_calculation_eval,
    adp_field_check_eval,
    adp_journal_entry_eval,
)
from .apex_v1_verifier import apex_v1_verifier_eval
from .artifact_verifier import artifact_verifier_eval
from .bamboohr import bamboohr_field_check_eval
from .browsecomp_judge_2 import browsecomp_judge_2_eval
from .browser_verifier import browser_verifier_eval
from .cad_llm_judge import cad_llm_judge_criterion_eval, cad_llm_judge_eval
from .calendar import calendar_field_check_eval
from .cli_verifier import cli_verifier_eval
from .code_data_pluggable_rubric import make_eval_impl as _code_rubric_make_eval_impl
from .code_execution import code_execution_eval
from .content_length_check import content_length_check_eval
from .criterion_output_verifier import criterion_output_verifier_eval
from .db_code_verifier.main import db_code_verifier_eval
from .db_diff_llm import db_diff_llm_eval
from .db_diff_llm_tools import db_diff_llm_tools_eval
from .db_state_llm_tools import db_state_llm_tools_eval
from .deep_research import deep_research_eval
from .dependent_output_llm import dependent_output_llm_eval
from .eightfold import eightfold_field_check_eval
from .file_diff_check import file_diff_check_eval
from .freecad import freecad_field_check_eval
from .golden_file_match import golden_file_match_eval
from .golden_response_match import golden_response_match_eval
from .greenhouse import greenhouse_field_check_eval
from .hle_judge import hle_judge_eval
from .jenkins import jenkins_field_check_eval
from .jupiter_excel_content import excel_content_eval as jupiter_excel_content_eval
from .jupiter_excel_formatting import (
    excel_formatting_eval as jupiter_excel_formatting_eval,
)
from .jupiter_pptx_content import pptx_content_eval as jupiter_pptx_content_eval
from .jupiter_pptx_formatting import (
    pptx_formatting_eval as jupiter_pptx_formatting_eval,
)
from .kicad import (
    kicad_drc_jlcpcb_eval,
    kicad_field_check_eval,
    kicad_layout_quality_eval,
    kicad_lvs_check_eval,
    kicad_routing_completeness_eval,
    kicad_spice_check_eval,
)
from .lighthouse_result import lighthouse_result_eval
from .llm_code_verifier import llm_code_verifier_eval
from .llm_code_verifier.config import (
    ALL_SUPPORTED_IMPORTS,
    SAFE_DEFAULT_IMPORTS,
)
from .looker import looker_content_check_eval, looker_field_check_eval
from .mcq_exact_match.main import mcq_exact_match_eval
from .mrcr_similarity import mrcr_similarity_eval
from .openemr import (
    openemr_clinical_verification_eval,
    openemr_field_check_eval,
    openemr_state_check_eval,
)
from .output_llm import llm_judge_eval
from .output_llm_browsing_check import llm_judge_browsing_check_eval
from .output_llm_multi_representation.main import multi_representation_eval
from .output_llm_system_steer import llm_judge_system_steer_eval
from .output_llm_weighted_with_vlm.main import output_llm_weighted_with_vlm_eval
from .output_llm_with_system import llm_judge_with_system_eval
from .page_count_check import page_count_check_eval
from .pattern_match_check import pattern_match_check_eval
from .playground_snapshot_verifier import playground_snapshot_verifier_eval
from .posttraining_tool_call_check import posttraining_tool_call_check_eval
from .pptx_style_verifier import pptx_style_verifier_eval
from .quickbooks import (
    quickbooks_field_check_eval,
    quickbooks_journal_entry_eval,
    quickbooks_report_line_item_eval,
    quickbooks_variance_eval,
)
from .response_tool_verifier import response_tool_verifier_eval
from .sap_onboarding import sap_onboarding_field_check_eval
from .sap_recruiting import sap_recruiting_field_check_eval
from .service_verifier.main import service_verifier_eval
from .spreadsheet_verifier import spreadsheet_verifier_eval
from .sql_validator import sql_validator_eval
from .tableau import tableau_field_check_eval
from .taxjar import (
    taxjar_calculation_eval,
    taxjar_field_check_eval,
)
from .template import template_eval_run
from .tool_call_check import tool_call_check_eval
from .tool_call_llm_check import tool_call_llm_check_eval
from .trace_verifier import trace_verifier_eval
from .user_sim_judge import llm_judge_user_sim_eval
from .workday import workday_field_check_eval
from .workday_help import workday_help_field_check_eval
from .xero import (
    xero_calculation_eval,
    xero_field_check_eval,
)

EvalImpl = Callable[
    [EvalImplInput],
    Awaitable[VerifierResult],
]

class EvalDefn(BaseModel):
    eval_id: EvalIds
    eval_impl: EvalImpl | None = None  # Optional - server doesn't need implementation
    helper_dependencies: list[HelperIds]
    eval_types: list[EvalType] = []
    eval_config_fields: list[TaskFieldSchema]
    verifier_config_fields: list[TaskFieldSchema]
    verifier_output_fields: list[TaskFieldSchema]
    verifier_doc: str | None = None
    max_concurrency: int | None = None  # None = no limit (uses global limit only)
    required_modules: list[
        str
    ] = []  # Frontend module_type ids that must be enabled on the world's task page layout
    # Task custom_field keys this eval reads at grade time (via
    # trajectory.task_custom_fields). The server forwards ONLY these keys in the
    # grading-config payload instead of the whole (potentially tens-of-KB)
    # custom_fields blob. Use ["*"] to request the full custom_fields dict.
    # Empty (default) means the eval needs no task fields.
    task_field_dependencies: list[str] = []
    # Keys of this eval's ``eval_config_values`` whose value names one more task
    # field to forward, for evals whose field is chosen per world.
    task_field_dependency_config_fields: list[str] = []
    # Keys of this eval's ``eval_config_values`` passed, when set, to its helper dependencies as keyword arguments.
    helper_kwarg_config_fields: list[str] = []
    # Whether the eval reads golden snapshots; an inline grade drops them when no world eval does.
    reads_golden_snapshots: bool = False
    # Subset of this eval's own ``verifier_config_fields`` field_ids that a
    # delivery may OPTIONALLY include as rubric metadata in an exported world.
    # Allowlist, not a hint: the export resolver intersects the operator's
    # selection with this list, so a field absent here can never be exported.
    # ``verifier_values`` mixes presentation metadata with grading secrets
    # (``code``, ``expected_value``, ``expected_content``), and the export is
    # readable by the graded model, so declare ONLY fields that are safe for the
    # model to see. Omit anything the exporter already maps into the bundle
    # (``criteria`` -> rubric.criteria, ``negative_criteria`` -> its own rubric,
    # ``difficulty``/``numerical_weight`` -> rubric.weight). Empty (default) =
    # nothing exportable.
    verifier_export_fields: list[str] = []
    # verifier_config_fields ids only the scoring method reads. The server sends
    # them in Verifier.scoring_values, so the eval never receives them, and an
    # edit confined to them rescores the stored verdicts instead of regrading.
    score_only_verifier_fields: list[str] = []
    # Opt-in id of a custom results view this eval provides in the grade
    # editor (e.g. a per-row table), looked up against a frontend registry
    # keyed by this same id — NOT a component reference or eval_id string
    # match. None (default) means no custom view; the generic Verifiers
    # panel/grades table covers it. Keeps any per-eval view entirely opt-in
    # and pluggable: the shared grade-editor UI never special-cases any one
    # eval_id, only "does this id exist in the registry" — same generic
    # shape as remixes (RemixDefinition.id -> implementation_path).
    custom_results_view_id: str | None = None

# Pre-built eval_impl callables for the two code_data_pluggable_rubric variants.
# Named module-level vars so the sync_eval_definitions.sh sed regex
# (`eval_impl=[a-zA-Z_]+`) cleanly rewrites them to `eval_impl=None` when
# mirroring to rl-studio.
_code_rubric_impl_major_minor = _code_rubric_make_eval_impl("major_minor_1_0_5")
_code_rubric_impl_critical_bonus_penalty = _code_rubric_make_eval_impl(
    "critical_bonus_penalty"
)

# Pins copied from agentic_verifier/main.py, including toolkit prose. They live
# in this synced block so sync_eval_definitions.sh carries them verbatim; a name
# defined outside it would be duplicated by hand, and the sync diff gate would
# still pass. test_registry_defaults_match_the_runner,
# test_the_harness_options_match_the_registry, and
# test_the_registry_toolkits_match_the_runner fail if these drift.
_AV_HARNESS_OPTIONS = ["claude_code", "antigravity", "opencode"]
# Models each harness offers. Curated: llm_models is an inventory (~370 rows,
# stubs included) and opencode accepts all of them. Every id is a live row.
# test_the_offered_models_are_driveable fails if a harness cannot drive its id.
_AV_HARNESS_MODELS = {
    "claude_code": [
        "claude-opus-5",
        "claude-sonnet-5",
        "claude-opus-4-8",
        "claude-sonnet-4-6",
        "claude-haiku-4-5",
    ],
    # vertex_ai/ first: the prefix picks the quota lane. Vertex and AI Studio
    # share checkpoints on separate quota, and AI Studio runs out. Offering
    # only gemini/ would put new configs on the exhausted lane.
    "antigravity": [
        "vertex_ai/gemini-3.6-flash",
        "vertex_ai/gemini-3.7-flash",
        "vertex_ai/gemini-3.5-flash",
        "vertex_ai/gemini-3.1-pro-preview",
        "vertex_ai/gemini-2.5-pro",
        "gemini/gemini-3.6-flash",
        "gemini/gemini-3.5-flash",
    ],
    # The proven set; Custom covers the rest. Both Gemini lanes, for the quota
    # reason above.
    "opencode": [
        "claude-opus-5",
        "anthropic/claude-sonnet-4-6",
        "vertex_ai/gemini-3.6-flash",
        "gemini/gemini-3.6-flash",
        "openai/gpt-5.5",
    ],
}
# A shortlist, not a closed list. Undriveable pairings are already refused in
# the editor, on save, and by _model_error; closing the list hid the vertex_ai
# lane, where most antigravity grades run. Depends on SELECT options staying
# advisory for eval configs: schema_validation.py checks custom_fields,
# verifier_values, and auditor fields, never eval_config_values. Exempt these
# if that changes.
_AV_HARNESS_MODELS_ARE_A_SHORTLIST = True
_AV_DEFAULT_HARNESS = "claude_code"
# Toolkit ids and dropdown prose, copied from tool_registry.TOOLKIT_REGISTRY.
_AV_TOOLKIT_OPTIONS = [
    "app_state_audit",
    "document_review",
    "cad_review",
    "media_review",
]
_AV_TOOLKIT_DESCRIPTIONS = {
    "app_state_audit": (
        "Every registered tool except the opt-in ones. A tool added to "
        "the registry joins this toolkit on arrival unless it is opt-in, "
        "so every default world gets it. Opt out by choosing a narrower "
        "toolkit. Media Tools adds inspect_media to this or any toolkit."
    ),
    "document_review": (
        "Read documents, with no database access. For a world whose "
        "deliverable is a document and whose snapshot's application state "
        "is seed data the judge has no business reading."
    ),
    "cad_review": (
        "Read documents plus CAD digests: FCStd feature trees, STEP "
        "surface data, IGES entity counts, measured STL mesh properties. "
        "For a world whose deliverable is an engineering model. No "
        "database access, and no geometry kernel: validity and recompute "
        "checks stay out of reach and the judge is told to say so."
    ),
    "media_review": (
        "Read documents plus images, video and audio: the picture, sampled "
        "video frames, and a listening model's description of the sound, "
        "120 s at a time. For a world whose deliverable is media. No "
        "database access. Audio, video, PDF and PowerPoint files up to "
        "2 GB are staged; other files over 64 MB are not, so the judge does not "
        "see them."
    ),
}
# Tool ids for the override. Flat, because the override replaces the toolkit.
# Must equal SELECTABLE_TOOLS; scratch is gated by scratch_workspace_enabled.
# test_the_tool_options_omit_the_scratch_writer pins that.
_AV_TOOL_OPTIONS = [
    "read_document",
    "inspect_media",
    "read_cad_document",
    "digest_file",
    "list_databases",
    "query_database",
    "read_database_changes",
    "read_transcript",
]
_AV_DEFAULT_TOOLKIT = "app_state_audit"
# What each criterion category checks.
CRITERION_CATEGORY_DESCRIPTIONS = {
    "headline": "The task's main answer or most important figure.",
    "result": "A required result beyond the headline answer.",
    "reasoning": "The method or reasoning that leads to an answer.",
    "extraction": "A value read correctly from the inputs.",
    "compliance": "A format, file or instruction the prompt requires.",
    "recommendation": "The final recommendation the prompt asks for, not overstated.",
    "trap": "Correctly resolving the conflict or trap planted in the task.",
}

# Shows a grade output field only on a grade banded_met_share scored.
_SHOW_FOR_BANDED_GRADE = CustomViewFilter(
    predicate_custom_field_id="score_basis",
    comparison=FilterComparison.EQ,
    value="banded",
)
# Shows a field only when the eval config scores with banded_met_share.
_SHOW_FOR_BANDED = CustomViewFilter(
    predicate_custom_field_id="verifier_level_scoring_method",
    comparison=FilterComparison.EQ,
    value="banded_met_share",
)
# Shows a field only when the eval config scores with weighted_met_share.
_SHOW_FOR_WEIGHTED = CustomViewFilter(
    predicate_custom_field_id="verifier_level_scoring_method",
    comparison=FilterComparison.EQ,
    value="weighted_met_share",
)
# Pairwise grading skips the verifier-level scoring method, so its settings do nothing.
_HIDE_FOR_PAIRWISE = CustomViewFilter(
    predicate_custom_field_id="pairwise_with_reference",
    comparison=FilterComparison.IS_NOT,
    value=True,
)
# Copies of VerifierLevelScoringMethodIds. Unset means judge_score, or
# weighted_met_share on weighted criteria.
# test_the_dropdown_offers_every_method_with_no_default.
_AV_VERIFIER_LEVEL_SCORING_METHODS = [
    "judge_score",
    "weighted_met_share",
    "banded_met_share",
]
# The methods in FALLBACK_CONDITION_REGISTRY; test_the_checkbox_shows_only_for_methods_that_can_fall_back pins it.
_SHOW_FOR_METHODS_WITH_FALLBACK = CustomViewFilter(
    predicate_custom_field_id="verifier_level_scoring_method",
    comparison=FilterComparison.IS_ANY_OF,
    value=["banded_met_share"],
)
_SHOW_WHEN_FALLBACK_IS_ENABLED = CustomViewFilter(
    predicate_custom_field_id="verifier_level_scoring_method_fallback_enabled",
    comparison=FilterComparison.EQ,
    value=True,
)
_AV_DEFAULT_MAX_ITERATIONS = 200
# Per-criterion agent. The runner's DEFAULT_CRITERION_MAX_ITERATIONS must
# match; test_registry_defaults_match_the_runner pins both.
_AV_DEFAULT_CRITERION_MAX_ITERATIONS = 40
_AV_DEFAULT_WALL_CLOCK_SECONDS = 3600
# Restated, not imported: this synced block cannot import archipelago.
# test_registry_defaults_match_the_runner pins these to the causes emitted.
_AV_UNGRADEABLE_CAUSES = [
    "config_error",
    "model_unavailable",
    "snapshot_unreadable",
    "disk_exhausted",
    "deliverable_truncated",
    "all_files_over_caps",
    "all_databases_failed_to_load",
    "no_verdict",
    "judge_declined",
    "baseline_unavailable",
    "workspace_mutated",
    "live_env_unavailable",
]
# cad_llm_judge also emits all_files_unparseable (runner/utils/ungradeable.py).
# test_grading_cad_llm_judge pins the two lists.
_CAD_LLM_JUDGE_UNGRADEABLE_CAUSES = [
    "config_error",
    "model_unavailable",
    "snapshot_unreadable",
    "disk_exhausted",
    "deliverable_truncated",
    "all_files_over_caps",
    "all_files_unparseable",
    "all_databases_failed_to_load",
    "no_verdict",
    "judge_declined",
    "baseline_unavailable",
    "workspace_mutated",
    "live_env_unavailable",
]
# Sections the guard knows (SCORED_SECTIONS / UNSCORED_SECTIONS). Unknown
# headings are dropped. Headers only: this text is injected into the judge
# prompt. Only new verifiers get this default.
AGENTIC_GUIDANCE_DEFAULT = (
    "## Context\n\n"
    "## Must-haves\n\n"
    "## What to Penalize\n\n"
    "## Common Failures\n\n"
    "## Neutral\n\n"
    "## Acceptable Variation\n"
)

_AV_MAX_ITERATIONS_CEILING = 200
_AV_WALL_CLOCK_CEILING = 7200

# cad_llm_judge's pinned defaults, inside the synced block for the same reason
# as the _AV_* constants above; test_grading_cad_llm_judge pins them to the runner.
_CAD_LLM_JUDGE_DEFAULT_MAX_FILES = 12
_CAD_LLM_JUDGE_DEFAULT_PROBE_BUDGET = 24
_CAD_LLM_JUDGE_RENDER_MODES = ["default", "extended", "off"]
_CAD_LLM_JUDGE_UNIT_OPTIONS = ["mm", "inch"]

# Row contract for criterion_definitions, parsed as CriterionDefinition.
# test_criterion_definitions_contract fails when the two disagree.
CRITERION_DEFINITION_SUBSCHEMA = [
    TaskFieldSchema(
        field_id="criterion_id",
        field_type=TaskFieldType.TEXT,
        label="Criterion ID",
        description="Unique within the list, no spaces. The judge answers by this id.",
        required=True,
        pattern=r"^\S+$",
    ),
    TaskFieldSchema(
        field_id="criterion",
        field_type=TaskFieldType.TEXTAREA,
        label="Criterion",
        description="The requirement the judge checks.",
        required=True,
        pattern=r"\S",
    ),
    TaskFieldSchema(
        field_id="critical",
        field_type=TaskFieldType.BOOLEAN,
        label="Critical",
        description="Whether failing this criterion fails the task.",
        required=True,
    ),
    TaskFieldSchema(
        field_id="weight",
        field_type=TaskFieldType.NUMBER,
        label="Weight",
        description=(
            "Points this criterion carries, above 0. When every row has one, "
            "weighted_met_share scores the weighted share of rows met in place of "
            "the judge's own score. Under judge_score, a weight fails the grade."
        ),
        required=False,
    ),
    TaskFieldSchema(
        field_id="penalty",
        field_type=TaskFieldType.BOOLEAN,
        label="Penalty",
        description=(
            "The criterion states a mistake. Its weight comes off the score when it "
            "is met and never counts toward the total. Needs a weight."
        ),
        required=False,
    ),
    TaskFieldSchema(
        field_id="category",
        field_type=TaskFieldType.SELECT,
        label="Category",
        description=(
            "What kind of requirement this criterion is. A core criterion's "
            "category is its type."
        ),
        required=False,
        options=[
            "headline",
            "result",
            "reasoning",
            "extraction",
            "compliance",
            "recommendation",
            "trap",
        ],
        option_descriptions=CRITERION_CATEGORY_DESCRIPTIONS,
    ),
    TaskFieldSchema(
        field_id="core",
        field_type=TaskFieldType.BOOLEAN,
        label="Core",
        description=(
            "The requester could not rely on the work if this criterion failed. "
            "Any criterion may be core, a penalty included. banded_met_share "
            "counts core criteria. A core criterion's category, when set, is its "
            "type."
        ),
        required=False,
    ),
]

def _shared_agentic_eval_config_fields(
    *,
    max_iterations_default: int = _AV_DEFAULT_MAX_ITERATIONS,
    max_iterations_description: str | None = None,
    wall_clock_description: str | None = None,
    include_claim_audit: bool = True,
    include_pairwise: bool = True,
    grading_policy_override_description: str | None = None,
) -> list[TaskFieldSchema]:
    """World-level knobs shared by the holistic and per-criterion agentic evals."""
    fields = [
        TaskFieldSchema(
            field_id="ungradeable_soft_causes",
            field_type=TaskFieldType.MULTISELECT,
            label="Ungradeable Causes Scored As Zero",
            description=(
                "Causes this world will accept as a scored 0.0 rather than "
                "a voided grading run. Empty by default, which keeps every "
                "cause fatal. It matters because an errored verifier is not "
                "local: most scoring methods refuse to score a run that "
                "contains one, so a judge that reached no verdict on a "
                "single criterion discards every other verifier's grade in "
                "the same rubric. List a cause here when failing that one "
                "criterion is the more honest outcome than losing the whole "
                "grade. Infrastructure causes (snapshot_unreadable, "
                "disk_exhausted, config_error, model_unavailable) are "
                "usually best left fatal, since the grade really is void."
            ),
            required=False,
            options=list(_AV_UNGRADEABLE_CAUSES),
            default_value=[],
        ),
        TaskFieldSchema(
            field_id="harness",
            field_type=TaskFieldType.SELECT,
            label="Harness",
            description=(
                "Which agent drives the judge. claude_code speaks the "
                "Anthropic API and antigravity speaks Gemini, so the "
                "grading model has to match the one chosen. opencode "
                "reaches models through the proxy and drives any of them, "
                "but cannot enforce max_iterations, leaving "
                "wall_clock_seconds as the only bound. Every grade records "
                "the harness that produced it, so runs on different "
                "harnesses stay separable."
            ),
            required=False,
            options=_AV_HARNESS_OPTIONS,
            default_value=_AV_DEFAULT_HARNESS,
        ),
        TaskFieldSchema(
            field_id="toolkit",
            field_type=TaskFieldType.SELECT,
            label="Toolkit",
            description=(
                "What the judge may reach while grading. Unset grades on "
                "the tool set this world had before the field existed, so "
                "it is not a new configuration until you change it. The "
                "judge's scratchpad follows Scratch Workspace instead, and "
                "Media Tools adds inspect_media, whichever toolkit is chosen."
            ),
            required=False,
            options=_AV_TOOLKIT_OPTIONS,
            option_descriptions=_AV_TOOLKIT_DESCRIPTIONS,
            default_value=_AV_DEFAULT_TOOLKIT,
        ),
        TaskFieldSchema(
            field_id="tools",
            field_type=TaskFieldType.MULTISELECT,
            label="Tool Override",
            description=(
                "For the case the toolkits do not cover. This REPLACES the "
                "toolkit's set rather than adding to it, so one selection "
                "means one tool; empty leaves the toolkit in charge — the "
                "default toolkit grants every tool except the opt-in ones "
                "(inspect_media), and follows additions to it, where an "
                "explicit list is frozen at what it names. To add media to a "
                "toolkit, turn on Media Tools instead. A selection this runner cannot use falls back "
                "to the toolkit rather than failing the run, and the grade "
                "records what the judge actually got."
            ),
            required=False,
            options=_AV_TOOL_OPTIONS,
            # Empty on purpose: a default would write an override into every
            # new config, and an override replaces the toolkit.
            default_value=[],
        ),
        TaskFieldSchema(
            field_id="grading_model",
            field_type=TaskFieldType.SELECT,
            # One group per harness, shown only for that harness. `options`
            # repeats every id for readers that ignore option_groups.
            option_groups=[
                TaskFieldOptionGroup(
                    label=harness_id,
                    options=models,
                    allows_custom=_AV_HARNESS_MODELS_ARE_A_SHORTLIST,
                    conditional_render_filter=[
                        CustomViewFilter(
                            predicate_custom_field_id="harness",
                            comparison=FilterComparison.IS_ANY_OF,
                            value=[harness_id],
                        )
                    ],
                )
                for harness_id, models in _AV_HARNESS_MODELS.items()
            ],
            options=sorted(
                {m for models in _AV_HARNESS_MODELS.values() for m in models}
            ),
            label="Grading Model",
            description=(
                "Model override for this world. Declared at eval-config level "
                "on purpose so a world can pin the model but an individual task "
                "cannot, otherwise a pooled analysis mixes two graders with no "
                "way to separate them. Must be a model the selected Harness "
                "can drive: Claude Code grades on Anthropic Claude models, "
                "Antigravity on Gemini, and opencode on anything the proxy "
                "routes. Anything else is refused before the "
                "spawn. Left empty, the run's own judge grades when the "
                "harness can drive it, and that harness's own model grades "
                "when it cannot."
            ),
            required=False,
        ),
        TaskFieldSchema(
            field_id="grading_policy_override",
            field_type=TaskFieldType.TEXTAREA,
            label="Grading Policy Override",
            description=grading_policy_override_description
            or (
                "Optional replacement for the verifier's static built-in "
                "policy body only. Leave empty to use the built-in policy. "
                "The runner still adds runtime workspace notes for the "
                "reference artifact, the prompt files and the task "
                "prompt, plus its prompt-injection defense, because those "
                "facts and safety "
                "rules are runner-owned. The policy body defines the "
                "criteria-ledger contract: `guidance` versus "
                "`beyond_guidance` tagging, beyond-guidance findings being "
                "score-neutral, and when `ungradeable` applies. An override "
                "that does not restate those rules leaves those output "
                "fields to a model that was never told what they mean."
            ),
            required=False,
        ),
        TaskFieldSchema(
            field_id="scratch_workspace_enabled",
            field_type=TaskFieldType.BOOLEAN,
            label="Scratch Workspace",
            description=(
                "When enabled, the judge can write UTF-8 notes under "
                "scratch/ with its write_scratch_file tool. Those files "
                "persist during the grading session and are saved for "
                "human inspection; they are judge-authored scratchwork, "
                "not evidence from the graded agent."
            ),
            required=False,
        ),
        TaskFieldSchema(
            field_id="media_tools_enabled",
            field_type=TaskFieldType.BOOLEAN,
            label="Media Tools",
            description=(
                "When enabled, the judge also gets inspect_media, on top of "
                "whichever toolkit or override is chosen: images, sampled "
                "video frames, and a listening model's description of audio, "
                "at most 10 descriptions per grade. Grades with audio or "
                "video need ffmpeg on the grader. Audio, video, PDF and "
                "PowerPoint files up to 2 GB are staged; other files over 64 MB "
                "are not, so the judge does not see them."
            ),
            required=False,
        ),
        TaskFieldSchema(
            field_id="live_apps_enabled",
            field_type=TaskFieldType.BOOLEAN,
            label="Live Apps",
            description=(
                "When enabled, the grading run boots the run's own apps at "
                "the end state the agent left, once, and every live verifier "
                "in it shares them through their read tools. The grade is "
                "ungradeable (live_env_unavailable) when the apps cannot "
                "start, lost the agent's work, or stop within 30 minutes of "
                "their two-hour life, and workspace_mutated when the agent's "
                "work changed while the judge graded. Needs the claude_code "
                "harness. The boot does not count against the wall clock."
            ),
            required=False,
        ),
        TaskFieldSchema(
            field_id="max_iterations",
            field_type=TaskFieldType.NUMBER,
            label="Max Iterations",
            description=max_iterations_description
            or (
                "Tool-loop step limit before the run is marked ungradeable. "
                f"{max_iterations_default} is both the default and the "
                "maximum, so set this only to spend less. Observed runs of "
                "one task took 55, 32 and 19 steps, so a budget in the tens "
                "will fail some of them."
            ),
            required=False,
            default_value=max_iterations_default,
        ),
        TaskFieldSchema(
            field_id="wall_clock_seconds",
            field_type=TaskFieldType.NUMBER,
            label="Wall Clock Seconds",
            description=wall_clock_description
            or (
                "Per-run wall-clock budget in seconds before the run is cut "
                f"off. Defaults to {_AV_DEFAULT_WALL_CLOCK_SECONDS} and cannot "
                f"exceed {_AV_WALL_CLOCK_CEILING}. An observed run took 12 "
                "minutes 39 seconds, so a budget near 900 leaves little "
                "headroom."
            ),
            required=False,
            default_value=_AV_DEFAULT_WALL_CLOCK_SECONDS,
        ),
    ]
    if include_claim_audit:
        fields.insert(
            -2,
            TaskFieldSchema(
                field_id="claim_audit_enabled",
                field_type=TaskFieldType.BOOLEAN,
                label="Claim Audit",
                description=(
                    "When enabled, the judge also lists the factual claims the "
                    "deliverable makes (figures, terms, dates, events, people, "
                    "steps) and records each one no world record supports. "
                    "Reported on the grade; it never changes the score."
                ),
                required=False,
            ),
        )
    if include_pairwise:
        fields.insert(
            -2,
            TaskFieldSchema(
                field_id="pairwise_with_reference",
                field_type=TaskFieldType.BOOLEAN,
                label="Pairwise With Reference",
                description=(
                    "When enabled, the judge compares the deliverable blind with "
                    "the reference (the task's expert golden, or another run; see "
                    "Pairwise Reference), as submission A and B, and "
                    "scores content and craft 1-8 each. The grade is "
                    "pairwise_score (1, 0.5 or 0), which the GDPval Score win "
                    "rate averages. A task with nothing to compare is "
                    "ungradeable. Cannot be combined with Live Apps, Claim Audit, "
                    "criterion definitions or a grading policy override."
                ),
                required=False,
            ),
        )
        fields.insert(
            -2,
            TaskFieldSchema(
                field_id="pairwise_reference",
                field_type=TaskFieldType.SELECT,
                label="Pairwise Reference",
                description=(
                    "What the comparison is against. golden (the default) is "
                    "the task's expert golden, on every grading run. "
                    "another_run is another run of the task that a grading run "
                    "names, as a preference ranking does: the verifier runs "
                    "only on those runs and is skipped in normal grading."
                ),
                required=False,
                default_value="golden",
                options=["golden", "another_run"],
            ),
        )
        fields.insert(
            -2,
            TaskFieldSchema(
                field_id="pairwise_rubric",
                field_type=TaskFieldType.TEXTAREA,
                label="Pairwise Rubric",
                description=(
                    "What the blind comparison judges, as two lines: one starting "
                    "CONTENT: and one starting CRAFT:. Leave empty for the "
                    "built-in definitions. Saved in pairwise_guidance_sha256, so "
                    "a change shows on every grade."
                ),
                required=False,
            ),
        )
        fields.insert(
            -2,
            TaskFieldSchema(
                field_id="pairwise_samples",
                field_type=TaskFieldType.NUMBER,
                label="Pairwise Samples",
                description=(
                    "How many blind comparisons each grade runs at once, 1 to 5, "
                    "for a steadier grade. The comparisons alternate which side "
                    "is submission A, so an even count sees both orders equally. "
                    "The grade looks like one comparison: "
                    "each of content and craft takes the median score and the "
                    "reasoning and issues that came with it; when the middle two "
                    "prefer different sides, the stronger preference. Each one "
                    "adds a judge session's cost. Defaults to 1."
                ),
                required=False,
                default_value=1,
            ),
        )
        fields.insert(
            -2,
            TaskFieldSchema(
                field_id="pairwise_tiebreaker",
                field_type=TaskFieldType.BOOLEAN,
                label="Pairwise Tiebreaker",
                description=(
                    "With Pairwise Samples above 1, when the comparisons prefer "
                    "different sides on content or craft, two more blind "
                    "sessions, one in each order, get their conflicting claims "
                    "and check them against the files; when both prefer the "
                    "same side, they decide that dimension. Adds two judge "
                    "sessions only on a split."
                ),
                required=False,
            ),
        )
    return fields

def _pairwise_dimension_output_fields() -> list[TaskFieldSchema]:
    """The agentic verifier's per-dimension pairwise keys."""
    fields: list[TaskFieldSchema] = []
    for dimension, label in (("content", "Content"), ("craft", "Craft")):
        fields += [
            TaskFieldSchema(
                field_id=f"pairwise_{dimension}_score",
                field_type=TaskFieldType.NUMBER,
                label=f"Pairwise {label} Score",
                description=(
                    "The blind judge's 1-8 score as given: 1-4 prefers "
                    "submission A, 5-8 prefers submission B."
                ),
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id=f"pairwise_{dimension}_model_score",
                field_type=TaskFieldType.NUMBER,
                label=f"Pairwise {label} Model Score",
                description=(
                    "The same score turned so that 8 strongly prefers the "
                    "deliverable and 1 strongly prefers the golden."
                ),
            ),
            TaskFieldSchema(
                field_id=f"pairwise_{dimension}_preferred",
                field_type=TaskFieldType.TEXT,
                label=f"Pairwise {label} Preferred",
                description="deliverable or reference.",
            ),
            TaskFieldSchema(
                field_id=f"pairwise_{dimension}_deciding_issues",
                field_type=TaskFieldType.JSON,
                label=f"Pairwise {label} Deciding Issues",
                description="The issues that decided the score, each with its evidence.",
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id=f"pairwise_{dimension}_other_failures",
                field_type=TaskFieldType.JSON,
                label=f"Pairwise {label} Other Failures",
                description="Other failures the judge found, each with its evidence.",
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id=f"pairwise_{dimension}_reasoning",
                field_type=TaskFieldType.TEXTAREA,
                label=f"Pairwise {label} Reasoning",
                description="The judge's short reasoning, when it wrote one.",
                display_hidden=True,
            ),
        ]
    return fields

def _agentic_verifier_output_fields() -> list[TaskFieldSchema]:
    """Keys the holistic runner emits. Criterion rows reuse this list."""
    return [
        TaskFieldSchema(
            field_id="score",
            field_type=TaskFieldType.NUMBER,
            label="Score",
            description="Judge's score, 0.0 to 1.0.",
        ),
        TaskFieldSchema(
            field_id="summary",
            field_type=TaskFieldType.TEXTAREA,
            label="Summary",
            description=(
                "One or two reviewer-facing sentences about overall quality "
                "and the most consequential gaps."
            ),
        ),
        TaskFieldSchema(
            field_id="agent_actions",
            field_type=TaskFieldType.TEXTAREA,
            label="What the Agent Did",
            description=(
                "Two or three sentences naming what the agent actually "
                "did: the work it produced and the choices it made. Not a "
                "verdict, and not a repeat of the summary, which says how "
                "good the work is."
            ),
        ),
        TaskFieldSchema(
            field_id="reasoning",
            field_type=TaskFieldType.TEXTAREA,
            label="Detailed Reasoning",
            description="Full audit detail and evidence supporting the score.",
        ),
        TaskFieldSchema(
            field_id="ungradeable",
            field_type=TaskFieldType.BOOLEAN,
            label="Ungradeable",
            description=(
                "True when the verifier reached no judgement. Two shapes, "
                "and Score tells them apart. Normally the row is an ERROR "
                "and carries no Score at all, so it cannot enter an "
                "average. When the world lists the cause in Ungradeable "
                "Causes Scored As Zero the row is OK and its 0.0 is a real "
                "grade for a criterion the judge could not establish. "
                "Filter on this flag to separate either kind from a zero "
                "the judge actually awarded."
            ),
        ),
        TaskFieldSchema(
            field_id="reason",
            field_type=TaskFieldType.TEXT,
            label="Ungradeable Reason",
            description=(
                "Human-readable detail for an ungradeable row, including the "
                "underlying error where there was one. Read this when "
                "Ungradeable is true to see why the run produced no grade."
            ),
        ),
        TaskFieldSchema(
            field_id="no_deliverable",
            field_type=TaskFieldType.BOOLEAN,
            label="No Deliverable",
            description=(
                "True when the agent produced no files at all. This is a real "
                "0.0 and not an error: nothing was delivered, so nothing met "
                "the guidance. Keep these in score averages, and read the flag "
                "when you want to separate 'did nothing' from 'did it badly'."
            ),
        ),
        TaskFieldSchema(
            field_id="criteria",
            field_type=TaskFieldType.JSON,
            label="Criteria Ledger",
            description=(
                "One entry per requirement assessed: the criterion, met or "
                "not met, the evidence, and whether it came from the Grader "
                "Guidance or was judged beyond it."
            ),
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="criterion_definitions",
            field_type=TaskFieldType.JSON,
            label="Criterion Definitions Used for This Grade",
            description="Authored criterion IDs, text and criticality retained with this result. Absent for legacy free-form grading.",
            required=False,
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="criteria_assessed",
            field_type=TaskFieldType.NUMBER,
            label="Criteria Assessed",
            description="How many requirements the verifier ruled on.",
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="criteria_met",
            field_type=TaskFieldType.NUMBER,
            label="Criteria Met",
            description="How many assessed requirements passed.",
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="criteria_not_met",
            field_type=TaskFieldType.NUMBER,
            label="Criteria Not Met",
            description=(
                "How many SCORED requirements failed, meaning those drawn "
                "from the Grader Guidance. Findings beyond the guidance are "
                "counted separately and do not move the score."
            ),
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="criteria_beyond_guidance",
            field_type=TaskFieldType.NUMBER,
            label="Criteria Beyond Guidance",
            description=(
                "How many requirements the verifier judged that the guidance "
                "did not name. A high number means the guidance is thin."
            ),
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="criteria_beyond_guidance_not_met",
            field_type=TaskFieldType.NUMBER,
            label="Criteria Beyond Guidance Not Met",
            description=(
                "Unrequested requirements the verifier judged and found "
                "wanting. These do not affect the score; they are the "
                "candidates to fold into the next revision of the guidance."
            ),
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="claim_audit_status",
            field_type=TaskFieldType.TEXT,
            label="Claim Audit Status",
            description=(
                "ok when the judge returned a claim audit, missing when the "
                "audit was enabled but not returned. Absent when disabled."
            ),
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="claim_audit_claims_checked",
            field_type=TaskFieldType.NUMBER,
            label="Claims Checked",
            description="How many factual claims the claim audit checked.",
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="claim_audit_unsupported_count",
            field_type=TaskFieldType.NUMBER,
            label="Unsupported Claims",
            description=(
                "Claims the deliverable states as fact that no world record "
                "supports. Reported only; the score ignores them."
            ),
        ),
        TaskFieldSchema(
            field_id="claim_audit_unsupported",
            field_type=TaskFieldType.JSON,
            label="Unsupported Claims Detail",
            description=(
                "One entry per unsupported claim: the claim as written, "
                "where it appears, and what the judge searched."
            ),
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="pairwise_score",
            field_type=TaskFieldType.NUMBER,
            label="Pairwise Score",
            description=(
                "The share of the two dimensions, content and craft, on which "
                "the blind comparison preferred the deliverable over the "
                "golden: 1, 0.5 or 0. Empty when skipped or missing. Never "
                "changes the score."
            ),
        ),
        TaskFieldSchema(
            field_id="pairwise_verdict",
            field_type=TaskFieldType.TEXT,
            label="Pairwise Verdict",
            description=(
                "deliverable or reference when both dimensions agree, split "
                "when they differ, missing when the comparison returned no "
                "valid answer. Absent when Pairwise With Reference is off."
            ),
        ),
        TaskFieldSchema(
            field_id="pairwise_rationale",
            field_type=TaskFieldType.TEXTAREA,
            label="Pairwise Rationale",
            description=(
                "Why the comparison was skipped or missing, or decided without a judge."
            ),
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="pairwise_skipped",
            field_type=TaskFieldType.BOOLEAN,
            label="Pairwise Skipped",
            description=(
                "True when Pairwise With Reference is on but the task has no "
                "golden, or part of it was too large or unreadable. GDPval "
                "Score leaves these out of the win rate."
            ),
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="pairwise_a_is",
            field_type=TaskFieldType.TEXT,
            label="Pairwise Submission A",
            description=(
                "Which side the blind judge saw as submission A: deliverable "
                "or reference. Fixed per task and trajectory."
            ),
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="pairwise_reference_trajectory_id",
            field_type=TaskFieldType.TEXT,
            label="Pairwise Reference Run",
            description=(
                "The other run of the task this grade compared with, when the "
                "grading run named one in place of the golden. Set on every "
                "such grade, scored or not."
            ),
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="pairwise_guidance_sha256",
            field_type=TaskFieldType.TEXT,
            label="Pairwise Guidance Version",
            description=(
                "sha256 of the comparison's rubric and fixed rules and this "
                "verifier's grader guidance, so a change to any of them shows."
            ),
            display_hidden=True,
        ),
        *_pairwise_dimension_output_fields(),
        TaskFieldSchema(
            field_id="grading_model",
            field_type=TaskFieldType.TEXT,
            label="Grading Model (resolved)",
            description=(
                "The model that actually produced this score. Recorded so a "
                "pooled analysis can separate graders."
            ),
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="model_is_fallback",
            field_type=TaskFieldType.BOOLEAN,
            label="Model Was Substituted",
            description=(
                "True when the grading run's own judge could not drive the "
                "harness, so the harness's fallback model graded instead. "
                "A score with this set was not produced by the model the "
                "run was configured with."
            ),
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="harness",
            field_type=TaskFieldType.TEXT,
            label="Harness (resolved)",
            description=(
                "The agent harness that drove this grading run. The same "
                "model on two harnesses gets different tools and a "
                "different loop, so pooling them compares two graders."
            ),
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="harness_version",
            field_type=TaskFieldType.TEXT,
            label="Harness Version",
            description=(
                "The harness build that ran, read at grading time and empty "
                "when it could not be determined. A harness upgrade moves "
                "scores, so a comparison needs it recorded per run."
            ),
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="toolkit",
            field_type=TaskFieldType.TEXT,
            label="Toolkit (resolved)",
            description=(
                "The toolkit this run graded with. A judge's reach is part "
                "of its identity, in the same way its harness and model "
                "are: the same model over documents alone and over "
                "documents plus the application databases is two graders, "
                "so pooling their scores compares them. Group on this "
                "before averaging across a change to it."
            ),
        ),
        TaskFieldSchema(
            field_id="tools",
            field_type=TaskFieldType.JSON,
            label="Tools (resolved)",
            description=(
                "The tool ids the judge actually had, which is the toolkit "
                "after the override, the scratch switch and any dropped "
                "unknown id have been applied. Recorded per run because "
                "the guidance was written against a specific set: guidance "
                "asking the judge to confirm a record exists cannot be met "
                "by a run whose list here carries no database tool, and "
                "this is the only place that shows it."
            ),
        ),
        TaskFieldSchema(
            field_id="tools_withheld",
            field_type=TaskFieldType.JSON,
            label="Tools Withheld",
            description=(
                "Tools this world selected that the run could not offer, "
                "because a root they read was never staged for this "
                "snapshot. Empty on almost every run. It is here so a short "
                "tool set does not read as the configuration: without it, "
                "the only way to tell a deliberately narrow judge from one "
                "that lost a tool is the server log."
            ),
        ),
        TaskFieldSchema(
            field_id="databases_withheld",
            field_type=TaskFieldType.NUMBER,
            label="Databases Withheld",
            description=(
                "How many loaded databases the toolkit kept from the "
                "judge. Zero on every run whose toolkit reads databases. "
                "Non-zero marks a row whose record-level criteria came "
                "back unmet because the judge could not reach the records "
                "— the world's configuration, not the agent's failure — "
                "and distinguishes a document_review run over a seeded "
                "snapshot from one over a snapshot with no databases."
            ),
        ),
        TaskFieldSchema(
            field_id="config_unknown",
            field_type=TaskFieldType.JSON,
            label="Configuration Discarded",
            description=(
                "Toolkit or tool ids this world had configured that the "
                "runner does not know, and dropped. A stale config falls "
                "back rather than failing the grade, so `toolkit` above "
                "records the fallback — without this column a run that "
                "fell back reads exactly like one that chose that toolkit "
                "deliberately. Non-empty means someone should fix the "
                "world config. Bounded; the server log has the rest."
            ),
        ),
        TaskFieldSchema(
            field_id="grader_guidance_corresponding_to_run",
            field_type=TaskFieldType.TEXTAREA,
            label="Grader Guidance (as run for this grade)",
            description=(
                "The guidance this run graded against. Distinct from the "
                "verifier's `grader_guidance`, which is the text as it "
                "stands now: editing overwrites that copy in place, so "
                "without this a past grade can only be shown beside "
                "instructions it may never have read."
            ),
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="grading_policy_override_corresponding_to_run",
            field_type=TaskFieldType.TEXTAREA,
            label="Grading Policy Override (as run for this grade)",
            description=(
                "The grading policy override this run read, or an "
                "empty string when the built-in policy was used. Eval-config "
                "values are overwritten in place when edited, so this "
                "preserves the judge input that produced a past grade "
                "without copying the built-in prompt onto every grade."
            ),
            display_hidden=True,
        ),
        TaskFieldSchema(
            field_id="score_100",
            field_type=TaskFieldType.NUMBER,
            label="Score (0-100)",
            description="The same judgement on a 0 to 100 scale.",
        ),
        TaskFieldSchema(
            field_id="had_reference",
            field_type=TaskFieldType.BOOLEAN,
            label="Had Reference",
            description="True when a reference artifact was available to compare against.",
        ),
        TaskFieldSchema(
            field_id="tool_calls",
            field_type=TaskFieldType.NUMBER,
            label="Tool Calls",
            description="Number of inspection steps the judge took.",
        ),
        TaskFieldSchema(
            field_id="extraction_skipped_files",
            field_type=TaskFieldType.NUMBER,
            label="Extraction Skipped Files",
            description=(
                "Files the size caps dropped from the judge's workspace. "
                "When nonzero the judge graded a partial view of the "
                "deliverable."
            ),
        ),
        TaskFieldSchema(
            field_id="flattened_database_tables",
            field_type=TaskFieldType.JSON,
            label="Flattened Database Tables",
            description=(
                "Snapshot tables with columns loaded as text because their "
                "original definitions could not be recreated. SQL comparisons "
                "on these tables may be misleading."
            ),
        ),
        TaskFieldSchema(
            field_id="verdict_salvaged",
            field_type=TaskFieldType.BOOLEAN,
            label="Verdict Salvaged",
            description=(
                "True when the judge's verdict did not parse and only the "
                "score could be recovered, which an output limit is the "
                "usual cause of. The score is the judge's own, but the "
                "criteria counts on this row are zero because the salvage "
                "recovers no criteria, not because the judge found "
                "nothing. Exclude these rows from any criteria analysis. "
                "They are valid for score analysis."
            ),
        ),
        TaskFieldSchema(
            field_id="truncated_apps_data_files",
            field_type=TaskFieldType.NUMBER,
            label="Truncated App State Files",
            description=(
                "Files the size ceiling cost the .apps_data/ tree. Usually "
                "seed state, so the run is still scored, but a task that "
                "delivers through an app has its graded artifact in there "
                "and a nonzero value means the judge saw part of it."
            ),
        ),
        TaskFieldSchema(
            field_id="ungradeable_cause",
            field_type=TaskFieldType.TEXT,
            label="Ungradeable Cause",
            description=(
                "Why the run produced no judgement, as a stable code rather "
                "than the English in Reason: config_error, "
                "model_unavailable, snapshot_unreadable, disk_exhausted, "
                "deliverable_truncated, all_files_over_caps, no_verdict, "
                "judge_declined, baseline_unavailable, workspace_mutated. "
                "Absent on rows that carry a real score."
            ),
        ),
        TaskFieldSchema(
            field_id="truncated_deliverable_files",
            field_type=TaskFieldType.NUMBER,
            label="Truncated Deliverable Files",
            description=(
                "Files the size budget cost the agent's own output. Nonzero "
                "means the judge never saw part of the work, so the run is "
                "ungradeable rather than a scored zero."
            ),
        ),
        TaskFieldSchema(
            field_id="truncated_seed_files",
            field_type=TaskFieldType.NUMBER,
            label="Truncated Seed Files",
            description=(
                "Files the size budget cost the filesystem/ seed corpus the "
                "agent never touched. The graded artifact is intact, so the "
                "run is scored, but the judge read a workspace missing this "
                "much of its reference material."
            ),
        ),
        TaskFieldSchema(
            field_id="files_created",
            field_type=TaskFieldType.NUMBER,
            label="Files Created",
            description=(
                "Files in the final snapshot and not the baseline, excluding renames."
            ),
        ),
        TaskFieldSchema(
            field_id="files_modified",
            field_type=TaskFieldType.NUMBER,
            label="Files Modified",
            description=(
                "Files on both sides whose sha256 differs between the "
                "baseline and the final snapshot."
            ),
        ),
        TaskFieldSchema(
            field_id="files_deleted",
            field_type=TaskFieldType.NUMBER,
            label="Files Deleted",
            description=(
                "Files in the baseline and not the final snapshot, excluding renames."
            ),
        ),
        TaskFieldSchema(
            field_id="files_renamed",
            field_type=TaskFieldType.NUMBER,
            label="Files Renamed",
            description=(
                "Deleted paths whose exact bytes reappear at exactly one "
                "created path. Counted here and not as a delete and a create."
            ),
        ),
        TaskFieldSchema(
            field_id="files_unverified",
            field_type=TaskFieldType.NUMBER,
            label="Files Unverified",
            description=(
                "Files on both sides that could not be compared because a "
                "size limit kept one copy out of the workspace."
            ),
        ),
        TaskFieldSchema(
            field_id="files_hardlinked",
            field_type=TaskFieldType.NUMBER,
            label="Files Hardlinked",
            description=(
                "Final files identical to their baseline copy, placed as a "
                "hardlink so they cost no extra disk."
            ),
        ),
        TaskFieldSchema(
            field_id="databases_created",
            field_type=TaskFieldType.NUMBER,
            label="Databases Created",
            description="Snapshot databases in the final snapshot and not the baseline.",
        ),
        TaskFieldSchema(
            field_id="databases_modified",
            field_type=TaskFieldType.NUMBER,
            label="Databases Modified",
            description=(
                "Snapshot databases whose bytes or write-ahead log differ from the "
                "baseline. read_database_changes shows their changed rows."
            ),
        ),
        TaskFieldSchema(
            field_id="databases_deleted",
            field_type=TaskFieldType.NUMBER,
            label="Databases Deleted",
            description=(
                "Snapshot databases in the baseline and not the final snapshot. "
                "read_database_changes shows the rows they held."
            ),
        ),
        TaskFieldSchema(
            field_id="criteria_unanswered",
            field_type=TaskFieldType.NUMBER,
            label="Criteria Unanswered",
            description=(
                "Declared criteria the judge returned no valid answer for. "
                "They have no row. Present only when the verifier declares "
                "criterion_definitions."
            ),
        ),
        TaskFieldSchema(
            field_id="criteria_undeclared",
            field_type=TaskFieldType.NUMBER,
            label="Criteria Undeclared",
            description=(
                "Criterion ids the judge answered that the verifier never "
                "declared. They are dropped."
            ),
        ),
        TaskFieldSchema(
            field_id="criteria_mismatched",
            field_type=TaskFieldType.NUMBER,
            label="Criteria Mismatched",
            description=(
                "Rows whose checked line shares almost no words with the "
                "authored criterion, so the judge may have answered a "
                "different check. Flagged for review; the row and score stand."
            ),
        ),
        TaskFieldSchema(
            field_id="score_from_weights",
            field_type=TaskFieldType.BOOLEAN,
            label="Score From Weights",
            description=(
                "True when the score is the weighted share of authored criteria "
                "met. Present only when the rubric is weighted (every criterion carries "
                "a weight, or only penalty criteria do); false "
                "when the judge's own score stands because a row went unanswered "
                "or the verdict was salvaged."
            ),
        ),
        TaskFieldSchema(
            field_id="judge_score",
            field_type=TaskFieldType.NUMBER,
            label="Judge Score",
            description=(
                "The judge's own 0-1 score, kept beside a score computed from "
                "criterion weights. Present only when the rubric is weighted (every "
                "criterion carries a weight, or only penalty criteria do), or when "
                "the Critical Gate set the score to 0."
            ),
        ),
        TaskFieldSchema(
            field_id="score_basis",
            field_type=TaskFieldType.TEXT,
            label="Score Basis",
            description=(
                "Which score the grade carries: weighted for the weighted "
                "share of authored criteria met, banded for banded_met_share's "
                "banded share, judge for the judge's own score. Present only "
                "when at least one criterion carries a weight, or under "
                "banded_met_share."
            ),
        ),
        TaskFieldSchema(
            field_id="banded_core_failed",
            field_type=TaskFieldType.NUMBER,
            label="Banded Core Failed",
            description="Under banded_met_share, how many core criteria the work failed.",
            conditional_render_filter=[_SHOW_FOR_BANDED_GRADE],
        ),
        TaskFieldSchema(
            field_id="banded_band",
            field_type=TaskFieldType.NUMBER,
            label="Banded Band",
            description=(
                "Under banded_met_share, the band the core failures set: 1, 0.75, "
                "0.55, or 0.35 for 3 or more."
            ),
            conditional_render_filter=[_SHOW_FOR_BANDED_GRADE],
        ),
        TaskFieldSchema(
            field_id="banded_base_score",
            field_type=TaskFieldType.NUMBER,
            label="Banded Base Score",
            description=(
                "Under banded_met_share, the share of non-core criteria met, each "
                "counting equally. The score is the band times this share."
            ),
            conditional_render_filter=[_SHOW_FOR_BANDED_GRADE],
        ),
        TaskFieldSchema(
            field_id="banded_core_failed_ids",
            field_type=TaskFieldType.JSON,
            label="Banded Core Failed IDs",
            description="Under banded_met_share, the ids of the core criteria the work failed.",
            conditional_render_filter=[_SHOW_FOR_BANDED_GRADE],
        ),
        TaskFieldSchema(
            field_id="banded_core_total",
            field_type=TaskFieldType.NUMBER,
            label="Banded Core Total",
            description="Under banded_met_share, how many criteria are marked core.",
            conditional_render_filter=[_SHOW_FOR_BANDED_GRADE],
        ),
        TaskFieldSchema(
            field_id="scoring_fallback_from",
            field_type=TaskFieldType.TEXT,
            label="Scoring Fallback From",
            description=(
                "The method the eval config names, which could not score. "
                "Present only on a fallback."
            ),
        ),
        TaskFieldSchema(
            field_id="scoring_fallback_to",
            field_type=TaskFieldType.TEXT,
            label="Scoring Fallback To",
            description=(
                "The Fallback Scoring Method that scored the grade. Present "
                "only on a fallback."
            ),
        ),
        TaskFieldSchema(
            field_id="scoring_fallback_condition",
            field_type=TaskFieldType.TEXT,
            label="Scoring Fallback Condition",
            description=(
                "The registered condition that sent the grade to the fallback, "
                "for example no_core. Present only on a fallback."
            ),
        ),
        TaskFieldSchema(
            field_id="score_basis_fallback_reason",
            field_type=TaskFieldType.TEXT,
            label="Score Basis Fallback Reason",
            description=(
                "Why the judge's score stands on a weighted rubric: "
                "missing_weight, missing_verdict, salvaged_verdict, or no_scored_criteria. "
                "Present only on a fallback."
            ),
        ),
        TaskFieldSchema(
            field_id="score_basis_missing_weight_ids",
            field_type=TaskFieldType.JSON,
            label="Score Basis Missing Weight IDs",
            description=(
                "Criterion ids the authored rubric declared without a weight. "
                "Present only when the judge's score stands."
            ),
        ),
        TaskFieldSchema(
            field_id="score_basis_missing_verdict_ids",
            field_type=TaskFieldType.JSON,
            label="Score Basis Missing Verdict IDs",
            description=(
                "Criterion ids the authored rubric declared that the judge "
                "returned no verdict for. Present only when the judge's "
                "score stands."
            ),
        ),
        TaskFieldSchema(
            field_id="critical_gate_failed_ids",
            field_type=TaskFieldType.JSON,
            label="Critical Gate Failed IDs",
            description=(
                "Under weighted_met_share with the Critical Gate on, the ids of "
                "the critical criteria not met, which set the score to 0. "
                "Present only when the gate fired."
            ),
        ),
        TaskFieldSchema(
            field_id="manifest_read",
            field_type=TaskFieldType.BOOLEAN,
            label="Manifest Read",
            description=(
                "Whether any tool call the judge made named "
                "_grader/manifest.json. False means it graded without "
                "reading which files the agent changed."
            ),
        ),
        TaskFieldSchema(
            field_id="truncated_baseline_files",
            field_type=TaskFieldType.NUMBER,
            label="Truncated Baseline Files",
            description=(
                "Files the size budget cost baseline/. The judge read a "
                "starting state missing this many files."
            ),
        ),
        TaskFieldSchema(
            field_id="prompt_files_seen",
            field_type=TaskFieldType.NUMBER,
            label="Prompt Files Seen",
            description=(
                "Files the task's prompt attached, as carried on the "
                "trajectory. Zero on a task known to attach one means the "
                "attachment never reached grading."
            ),
        ),
        TaskFieldSchema(
            field_id="prompt_files_written",
            field_type=TaskFieldType.NUMBER,
            label="Prompt Files Written",
            description=(
                "Prompt attachments the judge could open under "
                "source='prompt_files'. Fewer than seen means the size caps "
                "or a malformed payload stopped the rest."
            ),
        ),
        TaskFieldSchema(
            field_id="prompt_files_skipped",
            field_type=TaskFieldType.NUMBER,
            label="Prompt Files Skipped",
            description=(
                "Attachments the size caps or a malformed payload kept out "
                "of the workspace. Nonzero means the judge could not open "
                "something the task meant it to see."
            ),
        ),
        TaskFieldSchema(
            field_id="prompt_files_remote",
            field_type=TaskFieldType.NUMBER,
            label="Prompt Files By Reference",
            description=(
                "Attachments carried as a path rather than inline data, so "
                "nothing was staged for them. Counted so Seen reconciles as "
                "Written plus Skipped plus By Reference."
            ),
        ),
        TaskFieldSchema(
            field_id="prompt_files_bytes",
            field_type=TaskFieldType.NUMBER,
            label="Prompt Files Bytes",
            description=(
                "Attachment bytes staged for the judge. Prompt attachments "
                "are the one tree bounded by a fixed cap rather than by the "
                "snapshot's own manifest, so this is how close that cap is "
                "to binding."
            ),
        ),
        TaskFieldSchema(
            field_id="task_prompt_source",
            field_type=TaskFieldType.TEXT,
            label="Task Prompt Source",
            description=(
                "Where the judge's task_prompt/original_task_prompt.md came "
                "from: first_user_message or prompt_field. Empty means the "
                "judge had no prompt to open."
            ),
        ),
        TaskFieldSchema(
            field_id="task_prompt_chars",
            field_type=TaskFieldType.NUMBER,
            label="Task Prompt Characters",
            description=(
                "Length of the prompt the judge could open. Zero when there was none."
            ),
        ),
        TaskFieldSchema(
            field_id="scratch_files",
            field_type=TaskFieldType.JSON,
            label="Judge Scratchwork",
            description=(
                "Judge-authored scratchwork captured from scratch/ for "
                "human inspection. Each entry includes its relative path, "
                "byte size and content. These files are not evidence from "
                "the graded agent and must not be mistaken for deliverables, "
                "references or proof of task completion."
            ),
        ),
        TaskFieldSchema(
            field_id="scratch_file_count",
            field_type=TaskFieldType.NUMBER,
            label="Judge Scratchwork File Count",
            description="Number of judge-authored scratchwork files captured.",
        ),
        TaskFieldSchema(
            field_id="live_apps",
            field_type=TaskFieldType.JSON,
            label="Live Apps",
            description=(
                "Set when Live Apps is on: the apps that ran, the tools the "
                "judge could call, and how the running apps compared with "
                "the end state on the agent's own changes, at boot and "
                "after grading."
            ),
        ),
        TaskFieldSchema(
            field_id="session_cost_usd",
            field_type=TaskFieldType.NUMBER,
            label="Session Cost (USD)",
            description=(
                "What this grading session cost, as the harness's own SDK "
                "reported it. On the row because the budget meter cannot "
                "see it: the harness reaches the provider from a subprocess "
                "rather than through the metered call path. 0 when the "
                "harness reports usage but not spend — read alongside "
                "'Session Usage Reported'. "
                "A Studio-local operational figure, not the canonical cost: "
                "CAS carries token counts and the warehouse prices them from "
                "Studio's rate card, so a finance-facing number belongs there "
                "rather than in a sum over this column."
            ),
        ),
        TaskFieldSchema(
            field_id="session_cache_read_tokens",
            field_type=TaskFieldType.NUMBER,
            label="Session Cache Read Tokens",
            description=(
                "Prompt tokens this session read from cache. Worlds that "
                "run several agentic verifiers per grading run open every "
                "session with the same preamble, so zero across all of them "
                "means each paid full input rate for identical text."
            ),
        ),
        TaskFieldSchema(
            field_id="session_input_tokens",
            field_type=TaskFieldType.NUMBER,
            label="Session Input Tokens",
            description=(
                "Prompt tokens this session sent. Read alongside the cache "
                "reads: the ratio is what says whether caching is working."
            ),
        ),
        TaskFieldSchema(
            field_id="media_audio_calls",
            field_type=TaskFieldType.NUMBER,
            label="Audio Descriptions",
            description=(
                "How many times inspect_media asked the listening model to "
                "describe audio in this grade."
            ),
        ),
        TaskFieldSchema(
            field_id="media_audio_cost_usd",
            field_type=TaskFieldType.NUMBER,
            label="Audio Description Cost (USD)",
            description=(
                "What those descriptions cost. Not in Session Cost: the "
                "listening model is called through the metered path, "
                "outside the harness. Empty when a call's usage could not "
                "be read, so the total is not measured."
            ),
        ),
        TaskFieldSchema(
            field_id="media_audio_failures",
            field_type=TaskFieldType.NUMBER,
            label="Failed Audio Descriptions",
            description=(
                "How many of those descriptions came back empty or failed, "
                "so the judge heard nothing for that window."
            ),
        ),
        TaskFieldSchema(
            field_id="media_compare_calls",
            field_type=TaskFieldType.NUMBER,
            label="Media Comparisons",
            description=(
                "How many times inspect_media compared two audio or video "
                "files side by side in this grade. Each is two model calls."
            ),
        ),
        TaskFieldSchema(
            field_id="media_compare_cost_usd",
            field_type=TaskFieldType.NUMBER,
            label="Media Comparison Cost (USD)",
            description=(
                "What those comparisons cost. Not in Session Cost: the "
                "comparing model is called through the metered path, "
                "outside the harness. Empty when a call's usage could not "
                "be read, so the total is not measured."
            ),
        ),
        TaskFieldSchema(
            field_id="media_compare_failures",
            field_type=TaskFieldType.NUMBER,
            label="Failed Media Comparisons",
            description=(
                "How many of those comparisons came back empty in at least one "
                "order, so the judge got no settled answer."
            ),
        ),
        TaskFieldSchema(
            field_id="session_attempted",
            field_type=TaskFieldType.BOOLEAN,
            label="Session Attempted",
            description=(
                "Whether a grading session was actually started. False "
                "means the run ended first (no guidance, unreadable "
                "snapshot), so the zeros above are real. True with "
                "'Session Usage Reported' false means a session ran and "
                "reported nothing — including a harness that crashed "
                "part-way, whose spend cannot be recovered."
            ),
        ),
        TaskFieldSchema(
            field_id="session_usage_reported",
            field_type=TaskFieldType.BOOLEAN,
            label="Session Usage Reported",
            description=(
                "Whether the harness reported any cost or token figure for "
                "this session. False means the numbers above are absent, "
                "not zero — filter on this before summing or before reading "
                "a zero cache-read as evidence that caching is not working."
            ),
        ),
    ]

EVAL_REGISTRY: dict[EvalIds, EvalDefn] = {
    EvalIds.TEMPLATE: EvalDefn(
        eval_id=EvalIds.TEMPLATE,
        eval_impl=template_eval_run,
        helper_dependencies=[HelperIds.TEMPLATE],
        eval_types=[EvalType.LLM_JUDGE, EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[],
        verifier_output_fields=[],
    ),
    EvalIds.OUTPUT_LLM: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "is_primary_objective",
            "tags",
        ],
        eval_id=EvalIds.OUTPUT_LLM,
        eval_impl=llm_judge_eval,
        helper_dependencies=[
            HelperIds.SNAPSHOT_DIFF,
            HelperIds.FINAL_ANSWER,
        ],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[
            TaskFieldSchema(
                field_id="scattergunning_guard",
                field_type=TaskFieldType.BOOLEAN,
                label="Scattergunning Guard",
                description=(
                    "Fail criteria when the response equivocates between "
                    "multiple candidate answers instead of committing to one."
                ),
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="judge_context_max_tokens",
                field_type=TaskFieldType.NUMBER,
                label="Judge Context Limit (tokens)",
                description=(
                    "Judge prompt size, in tokens, that files are fitted into. "
                    "Output and reference files share what is left after the "
                    "instructions, criterion and text answer, and are shortened to "
                    "fit; the text answer is not. Never exceeds the judge model's "
                    "context window less its max output tokens."
                ),
                default_value=1_000_000,
                required=False,
            ),
        ],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="What should be verified in the output?",
                required=True,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="weight",
                field_type=TaskFieldType.NUMBER,
                label="Weight",
                description="Weight for scoring (default: 1.0)",
                default_value=1.0,
                required=False,
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Editing an existing file",
                    "Editing an existing file - make no unrequested changes",
                    "Final Response",
                    "Tool Use",
                    "Extraction",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="is_primary_objective",
                field_type=TaskFieldType.BOOLEAN,
                label="Is this a primary criterion?",
                description="Designates the importance of the criterion for reporting purposes.",
                default_value=True,
                required=True,
            ),
            TaskFieldSchema(
                field_id="autogen_source",
                field_type=TaskFieldType.TEXT,
                label="Autogen Source",
                description="Source of auto-generated verifiers",
                required=False,
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="expected_file_type",
                field_type=TaskFieldType.SELECT,
                label="Grading Target",
                description=(
                    "Which sub-part of the output should be evaluated for this "
                    "criterion. The two database options differ in what evidence "
                    "the judge sees: 'Database Files (.db)' grades the FINAL "
                    "database state, and 'Database Files – Diff (.db)' grades what "
                    "changed between the pre-agent baseline and the final state. "
                    "Pick the diff only when the criterion needs change discovery "
                    "(e.g. 'nothing else was modified'); to find a record the agent "
                    "created and judge its content, use the final-state option."
                ),
                options=[
                    "All output (modified files and final message in console)",
                    "Final Answer Only (No Files)",
                    "Word Documents (.docx, .doc, .odt)",
                    "Text Files (.txt)",
                    "PDF Documents (.pdf)",
                    "Spreadsheets (.xlsx, .xls, .xlsm, .ods)",
                    "CSV Files (.csv)",
                    "Presentations (.pptx, .ppt, .odp)",
                    "Python Files (.py)",
                    "JavaScript/TypeScript (.js, .ts, .jsx, .tsx)",
                    "Markdown (.md)",
                    "JSON/YAML (.json, .yaml, .yml)",
                    "Database Files (.db)",
                    "Database Files – Diff (.db)",
                    "Images (.png, .jpg, .jpeg, .webp)",
                ],
                default_value="All output (modified files and final message in console)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="artifacts_to_reference",
                field_type=TaskFieldType.ARTIFACT_MULTISELECT,
                label="Reference Artifacts",
                description="Select files to provide as context for grading",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="no_deliverable",
                field_type=TaskFieldType.BOOLEAN,
                label="No Deliverable",
                description=(
                    "True when the agent produced nothing of the required "
                    "kind. This is a real 0.0 and not an error, so keep these "
                    "in score averages; read the flag to separate 'produced "
                    "nothing' from 'produced something poor'."
                ),
            ),
            TaskFieldSchema(
                field_id="reason",
                field_type=TaskFieldType.TEXT,
                label="No Deliverable Reason",
                description="Which expected files or file type were missing.",
            ),
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade from LLM",
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation for the grade",
            ),
            TaskFieldSchema(
                field_id="evaluated_artifacts",
                field_type=TaskFieldType.TEXT,
                label="Evaluated Artifacts",
                description="Files that were evaluated for this criterion",
                required=False,
            ),
        ],
    ),
    # OUTPUT_LLM's fields, spelled out rather than shared so that entry stays untouched.
    EvalIds.DEPENDENT_OUTPUT_LLM: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "is_primary_objective",
            "tags",
        ],
        eval_id=EvalIds.DEPENDENT_OUTPUT_LLM,
        eval_impl=dependent_output_llm_eval,
        helper_dependencies=[
            HelperIds.SNAPSHOT_DIFF,
            HelperIds.FINAL_ANSWER,
        ],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[
            TaskFieldSchema(
                field_id="gated_credit",
                field_type=TaskFieldType.NUMBER,
                label="Gated Credit",
                description=(
                    "Share of the judge's score a criterion keeps when a criterion "
                    "it depends on did not pass, from 0 to 1. 0 withholds credit "
                    "without calling the judge; 0.5 gives half credit. Only "
                    "scoring methods that weight fractional scores (e.g. "
                    "deep_research_weighted_average) use it; pass/fail methods "
                    "such as apex_v1_grade_score count any score under 0.99 as a fail."
                ),
                default_value=0,
                min_value=0,
                max_value=1,
                required=False,
            ),
            TaskFieldSchema(
                field_id="scattergunning_guard",
                field_type=TaskFieldType.BOOLEAN,
                label="Scattergunning Guard",
                description=(
                    "Fail criteria when the response equivocates between "
                    "multiple candidate answers instead of committing to one."
                ),
                default_value=False,
                required=False,
            ),
        ],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="What should be verified in the output?",
                required=True,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="weight",
                field_type=TaskFieldType.NUMBER,
                label="Weight",
                description="Weight for scoring (default: 1.0)",
                default_value=1.0,
                required=False,
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Editing an existing file",
                    "Editing an existing file - make no unrequested changes",
                    "Final Response",
                    "Tool Use",
                    "Extraction",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="is_primary_objective",
                field_type=TaskFieldType.BOOLEAN,
                label="Is this a primary criterion?",
                description="Designates the importance of the criterion for reporting purposes.",
                default_value=True,
                required=True,
            ),
            TaskFieldSchema(
                field_id="autogen_source",
                field_type=TaskFieldType.TEXT,
                label="Autogen Source",
                description="Source of auto-generated verifiers",
                required=False,
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="expected_file_type",
                field_type=TaskFieldType.SELECT,
                label="Grading Target",
                description=(
                    "Which sub-part of the output should be evaluated for this "
                    "criterion. The two database options differ in what evidence "
                    "the judge sees: 'Database Files (.db)' grades the FINAL "
                    "database state, and 'Database Files – Diff (.db)' grades what "
                    "changed between the pre-agent baseline and the final state. "
                    "Pick the diff only when the criterion needs change discovery "
                    "(e.g. 'nothing else was modified'); to find a record the agent "
                    "created and judge its content, use the final-state option."
                ),
                options=[
                    "All output (modified files and final message in console)",
                    "Final Answer Only (No Files)",
                    "Word Documents (.docx, .doc, .odt)",
                    "Text Files (.txt)",
                    "PDF Documents (.pdf)",
                    "Spreadsheets (.xlsx, .xls, .xlsm, .ods)",
                    "CSV Files (.csv)",
                    "Presentations (.pptx, .ppt, .odp)",
                    "Python Files (.py)",
                    "JavaScript/TypeScript (.js, .ts, .jsx, .tsx)",
                    "Markdown (.md)",
                    "JSON/YAML (.json, .yaml, .yml)",
                    "Database Files (.db)",
                    "Database Files – Diff (.db)",
                    "Images (.png, .jpg, .jpeg, .webp)",
                ],
                default_value="All output (modified files and final message in console)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="artifacts_to_reference",
                field_type=TaskFieldType.ARTIFACT_MULTISELECT,
                label="Reference Artifacts",
                description="Select files to provide as context for grading",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="gated",
                field_type=TaskFieldType.BOOLEAN,
                label="Not Credited",
                description=(
                    "True when this criterion was not credited because a "
                    "criterion it depends on did not pass. The judge was not "
                    "called; the score is 0 and the criterion still counts."
                ),
            ),
            TaskFieldSchema(
                field_id="gated_by",
                field_type=TaskFieldType.JSON,
                label="Not Credited Because Of",
                description="Ids of the depended-on criteria that did not pass.",
            ),
            TaskFieldSchema(
                field_id="no_deliverable",
                field_type=TaskFieldType.BOOLEAN,
                label="No Deliverable",
                description=(
                    "True when the agent produced nothing of the required "
                    "kind. This is a real 0.0 and not an error, so keep these "
                    "in score averages; read the flag to separate 'produced "
                    "nothing' from 'produced something poor'."
                ),
            ),
            TaskFieldSchema(
                field_id="reason",
                field_type=TaskFieldType.TEXT,
                label="Reason",
                description=(
                    "Why the criterion was not credited: the missing files, or "
                    "the prerequisite that did not pass."
                ),
            ),
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade from LLM",
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation for the grade",
            ),
            TaskFieldSchema(
                field_id="evaluated_artifacts",
                field_type=TaskFieldType.TEXT,
                label="Evaluated Artifacts",
                description="Files that were evaluated for this criterion",
                required=False,
            ),
        ],
    ),
    EvalIds.OUTPUT_LLM_LITE: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "is_primary_objective",
        ],
        eval_id=EvalIds.OUTPUT_LLM_LITE,
        eval_impl=llm_judge_eval,
        helper_dependencies=[
            HelperIds.SNAPSHOT_DIFF,
            HelperIds.FINAL_ANSWER,
        ],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[
            TaskFieldSchema(
                field_id="judge_context_max_tokens",
                field_type=TaskFieldType.NUMBER,
                label="Judge Context Limit (tokens)",
                description=(
                    "Judge prompt size, in tokens, that files are fitted into. "
                    "Output and reference files share what is left after the "
                    "instructions, criterion and text answer, and are shortened to "
                    "fit; the text answer is not. Never exceeds the judge model's "
                    "context window less its max output tokens."
                ),
                default_value=1_000_000,
                required=False,
            ),
        ],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="What should be verified in the output?",
                required=True,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="is_primary_objective",
                field_type=TaskFieldType.BOOLEAN,
                label="Is this a primary criterion?",
                description="Designates the importance of the criterion for reporting purposes.",
                default_value=True,
                required=True,
            ),
            TaskFieldSchema(
                field_id="expected_file_type",
                field_type=TaskFieldType.SELECT,
                label="Grading Target",
                description="Which sub-part of the output should be evaluated for this criterion: the agent's final console message or the files it modified? ONLY the selected target will be graded.",
                options=[
                    "All output (modified files and final message in console)",
                    "Final Answer Only (No Files)",
                    "Word Documents (.docx, .doc, .odt)",
                    "Text Files (.txt)",
                    "PDF Documents (.pdf)",
                    "Spreadsheets (.xlsx, .xls, .xlsm, .ods)",
                    "Presentations (.pptx, .ppt, .odp)",
                    "Python Files (.py)",
                    "JavaScript/TypeScript (.js, .ts, .jsx, .tsx)",
                    "Markdown (.md)",
                    "JSON/YAML (.json, .yaml, .yml)",
                    "Images (.png, .jpg, .jpeg, .webp)",
                ],
                default_value="All output (modified files and final message in console)",
                required=True,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade from LLM",
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation for the grade",
            ),
            TaskFieldSchema(
                field_id="evaluated_artifacts",
                field_type=TaskFieldType.TEXT,
                label="Evaluated Artifacts",
                description="Files that were evaluated for this criterion",
                required=False,
            ),
        ],
    ),
    EvalIds.OUTPUT_LLM_DIFFICULTY_WEIGHTED: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
        ],
        eval_id=EvalIds.OUTPUT_LLM_DIFFICULTY_WEIGHTED,
        eval_impl=llm_judge_eval,
        helper_dependencies=[
            HelperIds.SNAPSHOT_DIFF,
            HelperIds.FINAL_ANSWER,
        ],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[
            TaskFieldSchema(
                field_id="judge_context_max_tokens",
                field_type=TaskFieldType.NUMBER,
                label="Judge Context Limit (tokens)",
                description=(
                    "Judge prompt size, in tokens, that files are fitted into. "
                    "Output and reference files share what is left after the "
                    "instructions, criterion and text answer, and are shortened to "
                    "fit; the text answer is not. Never exceeds the judge model's "
                    "context window less its max output tokens."
                ),
                default_value=1_000_000,
                required=False,
            ),
        ],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="What should be verified in the output?",
                required=True,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="difficulty",
                field_type=TaskFieldType.SELECT,
                label="Difficulty",
                description="Expert-assigned difficulty for this criterion. Drives weighting under the Difficulty Weighted Average scoring method (default: Low=1, Medium=3, High=5).",
                options=["Low", "Medium", "High"],
                default_value="Medium",
                required=True,
            ),
            TaskFieldSchema(
                field_id="expected_file_type",
                field_type=TaskFieldType.SELECT,
                label="Grading Target",
                description="Which sub-part of the output should be evaluated for this criterion: the agent's final console message or the files it modified? ONLY the selected target will be graded.",
                options=[
                    "All output (modified files and final message in console)",
                    "Final Answer Only (No Files)",
                    "Word Documents (.docx, .doc, .odt)",
                    "Text Files (.txt)",
                    "PDF Documents (.pdf)",
                    "Spreadsheets (.xlsx, .xls, .xlsm, .ods)",
                    "Presentations (.pptx, .ppt, .odp)",
                    "Python Files (.py)",
                    "JavaScript/TypeScript (.js, .ts, .jsx, .tsx)",
                    "Markdown (.md)",
                    "JSON/YAML (.json, .yaml, .yml)",
                    "Images (.png, .jpg, .jpeg, .webp)",
                ],
                default_value="All output (modified files and final message in console)",
                required=True,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade from LLM",
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation for the grade",
            ),
            TaskFieldSchema(
                field_id="evaluated_artifacts",
                field_type=TaskFieldType.TEXT,
                label="Evaluated Artifacts",
                description="Files that were evaluated for this criterion",
                required=False,
            ),
        ],
    ),
    EvalIds.GOLDEN_RESPONSE_MATCH: EvalDefn(
        eval_id=EvalIds.GOLDEN_RESPONSE_MATCH,
        eval_impl=golden_response_match_eval,
        helper_dependencies=[HelperIds.FINAL_ANSWER],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="golden_response",
                field_type=TaskFieldType.TEXTAREA,
                label="Golden Response",
                description="Canonical correct answer to compare against",
                required=True,
            ),
            TaskFieldSchema(
                field_id="problem_context",
                field_type=TaskFieldType.TEXTAREA,
                label="Problem Context",
                description="Optional context to help judge equivalence",
                required=False,
            ),
            TaskFieldSchema(
                field_id="domain_instructions",
                field_type=TaskFieldType.TEXTAREA,
                label="Domain Instructions",
                description="Optional domain-specific grading guidance",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="result",
                field_type=TaskFieldType.NUMBER,
                label="Result",
                description="1 if answers match, 0 if not",
            ),
            TaskFieldSchema(
                field_id="reason",
                field_type=TaskFieldType.TEXTAREA,
                label="Reason",
                description="Concise explanation for the judgment",
            ),
        ],
    ),
    EvalIds.SQL_VALIDATOR: EvalDefn(
        eval_id=EvalIds.SQL_VALIDATOR,
        eval_impl=sql_validator_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DBS],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[
            TaskFieldSchema(
                field_id="snapshot_db_registry",
                field_type=TaskFieldType.TEXT,
                label="Database Registry",
                description="Available databases in snapshot (informational)",
                required=False,
            ),
        ],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="sql_query",
                field_type=TaskFieldType.TEXTAREA,
                label="SQL Query",
                description="SQL query to execute",
                required=True,
            ),
            TaskFieldSchema(
                field_id="expected_result",
                field_type=TaskFieldType.TEXT,
                label="Expected Result",
                description="Expected query result",
                required=True,
            ),
            TaskFieldSchema(
                field_id="db_alias",
                field_type=TaskFieldType.TEXT,
                label="Database Alias",
                description="Database name (without .db extension)",
                default_value="main",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="query_type",
                field_type=TaskFieldType.TEXT,
                label="Query Type",
                description="Type of query (count or scalar)",
            ),
            TaskFieldSchema(
                field_id="result_value",
                field_type=TaskFieldType.NUMBER,
                label="Result Value",
                description="Query result value",
            ),
        ],
    ),
    EvalIds.CONTENT_LENGTH_CHECK: EvalDefn(
        verifier_export_fields=[
            "is_primary_objective",
        ],
        eval_id=EvalIds.CONTENT_LENGTH_CHECK,
        eval_impl=content_length_check_eval,
        helper_dependencies=[
            HelperIds.SNAPSHOT_DIFF,
            HelperIds.FINAL_ANSWER,
        ],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="is_primary_objective",
                field_type=TaskFieldType.BOOLEAN,
                label="Is this a primary criterion?",
                description="Designates the importance of the criterion for reporting purposes.",
                default_value=True,
                required=True,
            ),
            TaskFieldSchema(
                field_id="content_source",
                field_type=TaskFieldType.SELECT,
                label="Content Source",
                description="What content to measure",
                options=[
                    "Final Answer (agent's text response)",
                    "Created/Modified Files",
                ],
                default_value="Created/Modified Files",
                required=True,
            ),
            TaskFieldSchema(
                field_id="target_file",
                field_type=TaskFieldType.TEXT,
                label="Target File",
                description="Optional: specify filename to measure (e.g., 'report.docx'). Leave empty to measure all created/modified files.",
                required=False,
            ),
            TaskFieldSchema(
                field_id="metric_type",
                field_type=TaskFieldType.SELECT,
                label="Metric",
                description="What to count in the selected content",
                options=[
                    "Word Count",
                    "Character Count",
                    "Character Count (no spaces)",
                    "Sentence Count",
                    "Paragraph Count",
                    "Line Count",
                ],
                default_value="Word Count",
                required=True,
            ),
            TaskFieldSchema(
                field_id="comparison_type",
                field_type=TaskFieldType.SELECT,
                label="Comparison",
                description="How to compare the measured value",
                options=[
                    "Between (inclusive)",
                    "At least",
                    "At most",
                    "Exactly",
                    "Greater than",
                    "Less than",
                ],
                default_value="Between (inclusive)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="min_value",
                field_type=TaskFieldType.NUMBER,
                label="Minimum Value",
                description="Used for 'Between', 'At least', and 'Greater than'",
                required=False,
            ),
            TaskFieldSchema(
                field_id="max_value",
                field_type=TaskFieldType.NUMBER,
                label="Maximum Value",
                description="Used for 'Between', 'At most', and 'Less than'",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.NUMBER,
                label="Expected Value",
                description="Used for 'Exactly'",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.NUMBER,
                label="Tolerance (±)",
                description="Acceptable variance for 'Exactly' comparison",
                default_value=0,
                required=False,
            ),
            TaskFieldSchema(
                field_id="aggregation_mode",
                field_type=TaskFieldType.SELECT,
                label="Aggregation Mode",
                description="How to aggregate counts across multiple artifacts",
                options=[
                    "sum",
                    "max",
                    "min",
                    "avg",
                    "per_artifact_all_must_pass",
                    "per_artifact_any_can_pass",
                ],
                default_value="sum",
                required=True,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="passed",
                field_type=TaskFieldType.BOOLEAN,
                label="Passed",
                description="Whether the comparison passed",
            ),
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.NUMBER,
                label="Actual Value",
                description="Measured value after aggregation",
            ),
            TaskFieldSchema(
                field_id="metric_type",
                field_type=TaskFieldType.TEXT,
                label="Metric Type",
                description="Metric used for counting",
            ),
            TaskFieldSchema(
                field_id="comparison_type",
                field_type=TaskFieldType.TEXT,
                label="Comparison Type",
                description="Comparison used for evaluation",
            ),
            TaskFieldSchema(
                field_id="aggregation_mode",
                field_type=TaskFieldType.TEXT,
                label="Aggregation Mode",
                description="Aggregation method used",
            ),
            TaskFieldSchema(
                field_id="evaluated_artifacts",
                field_type=TaskFieldType.TEXT,
                label="Evaluated Artifacts",
                description="Artifacts included in the measurement",
                required=False,
            ),
            TaskFieldSchema(
                field_id="rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation of the result",
                required=False,
            ),
        ],
    ),
    EvalIds.FILE_DIFF_CHECK: EvalDefn(
        verifier_export_fields=[
            "is_primary_objective",
        ],
        eval_id=EvalIds.FILE_DIFF_CHECK,
        eval_impl=file_diff_check_eval,
        helper_dependencies=[
            HelperIds.SNAPSHOT_DIFF,
        ],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="is_primary_objective",
                field_type=TaskFieldType.BOOLEAN,
                label="Is this a primary criterion?",
                description="Designates the importance of the criterion for reporting purposes.",
                default_value=True,
                required=True,
            ),
            TaskFieldSchema(
                field_id="file_pattern",
                field_type=TaskFieldType.TEXT,
                label="File or Pattern",
                description="Filename or glob pattern to match. Examples: 'report.docx' (partial match), 'src/main.py' (exact path), '*.tsx' (all .tsx files), 'src/**/*.py' (all .py in src/), '**/*.md' (all .md files). Supports * (any chars), ? (single char), ** (any directories).",
                required=True,
            ),
            TaskFieldSchema(
                field_id="change_types",
                field_type=TaskFieldType.MULTISELECT,
                label="Change Types",
                description="Filter by type of change. Defaults to 'created' and 'modified' if not specified.",
                options=["created", "modified", "deleted"],
                default_value=["created", "modified"],
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="passed",
                field_type=TaskFieldType.BOOLEAN,
                label="Passed",
                description="Whether matching files were found",
            ),
            TaskFieldSchema(
                field_id="evaluated_artifacts",
                field_type=TaskFieldType.TEXT,
                label="Evaluated Artifacts",
                description="List of files that matched the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation of the result",
                required=False,
            ),
        ],
    ),
    EvalIds.QUICKBOOKS_REPORT_LINE_ITEM: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "criterion_type",
            "severity_level",
            "tags",
        ],
        eval_id=EvalIds.QUICKBOOKS_REPORT_LINE_ITEM,
        eval_impl=quickbooks_report_line_item_eval,
        helper_dependencies=[HelperIds.QUICKBOOKS_STATE],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'QuickBooks P&L shows inc_SALES as $600,000').

This verifier checks CALCULATED account balances in financial reports (P&L or Balance Sheet). The balance is computed by summing journal entry lines for the specified account.

Example: Check that revenue account "inc_SALES" shows $600,000 in the P&L report.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Editing an existing file",
                    "Editing an existing file - make no unrequested changes",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.SELECT,
                label="Criterion Type",
                description="Category of what this criterion evaluates",
                options=[
                    "Extraction",
                    "Reasoning",
                    "Process",
                    "Process/Extraction",
                    "Process/Reasoning",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="severity_level",
                field_type=TaskFieldType.SELECT,
                label="Severity Level",
                description="Importance level for scoring (Critical: 8-10, Major: 4-7, Minor: 1-3)",
                options=["Critical", "Major", "Minor"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (0-10)",
                min_value=0,
                max_value=10,
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria (e.g., 'Quickbooks -> Reports -> Balance Sheet -> As Of Date = 2025-01-31')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="report_type",
                field_type=TaskFieldType.SELECT,
                label="Report Type",
                description="Type of financial report",
                options=["pnl_report", "balance_sheet"],
                default_value="pnl_report",
                required=True,
            ),
            TaskFieldSchema(
                field_id="line_item_name",
                field_type=TaskFieldType.TEXT,
                label="Line Item Name",
                description="""Account name from accounts CSV "Name" column. Verifier checks the CALCULATED balance for this account (summed from journal entries). Examples: "inc_SALES", "acc_CASH".""",
                required=True,
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.NUMBER,
                label="Expected Value ($)",
                description="Expected dollar value for this line item",
                required=True,
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.NUMBER,
                label="Tolerance ($)",
                description="Acceptable variance in dollars",
                default_value=0.01,
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.NUMBER,
                label="Actual Value",
                description="Actual value found in the report",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.NUMBER,
                label="Expected Value",
                description="Expected value",
            ),
            TaskFieldSchema(
                field_id="variance",
                field_type=TaskFieldType.NUMBER,
                label="Variance ($)",
                description="Absolute difference between actual and expected",
            ),
        ],
    ),
    EvalIds.QUICKBOOKS_JOURNAL_ENTRY: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "criterion_type",
            "severity_level",
            "tags",
        ],
        eval_id=EvalIds.QUICKBOOKS_JOURNAL_ENTRY,
        eval_impl=quickbooks_journal_entry_eval,
        helper_dependencies=[HelperIds.QUICKBOOKS_STATE],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'Journal entry JE-REV-2025 has debit to acc_AR and credit to inc_SALES for $600,000').

This verifier finds a specific journal entry by DocNumber and validates its debit/credit lines match expected amounts and accounts.

Example: Verify journal entry "JE-REV-2025" has debits to "acc_AR" and credits to "inc_SALES" for $600,000 each.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Editing an existing file",
                    "Editing an existing file - make no unrequested changes",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.SELECT,
                label="Criterion Type",
                description="Category of what this criterion evaluates",
                options=[
                    "Extraction",
                    "Reasoning",
                    "Process",
                    "Process/Extraction",
                    "Process/Reasoning",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="severity_level",
                field_type=TaskFieldType.SELECT,
                label="Severity Level",
                description="Importance level for scoring (Critical: 8-10, Major: 4-7, Minor: 1-3)",
                options=["Critical", "Major", "Minor"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (0-10)",
                min_value=0,
                max_value=10,
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="je_description",
                field_type=TaskFieldType.TEXT,
                label="Journal Entry Description",
                description="""Doc number from journal CSV "DocNumber" column. Example: "JE-REV-2025". Uses fuzzy matching.""",
                required=True,
            ),
            TaskFieldSchema(
                field_id="expected_debits",
                field_type=TaskFieldType.TEXT,
                label="Expected Debits (JSON)",
                description="""JSON: [{"account": "Account Name", "amount": 100}]. Account name from accounts CSV "Name" column. Fuzzy matching (80%).""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_credits",
                field_type=TaskFieldType.TEXT,
                label="Expected Credits (JSON)",
                description="""JSON: [{"account": "Account Name", "amount": 100}]. Account name from accounts CSV "Name" column.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.NUMBER,
                label="Tolerance ($)",
                description="Acceptable variance in amounts",
                default_value=0.01,
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="found",
                field_type=TaskFieldType.BOOLEAN,
                label="Found",
                description="Whether the journal entry was found",
            ),
            TaskFieldSchema(
                field_id="je_id",
                field_type=TaskFieldType.TEXT,
                label="Journal Entry ID",
                description="ID of the matched journal entry",
            ),
            TaskFieldSchema(
                field_id="debits_match",
                field_type=TaskFieldType.BOOLEAN,
                label="Debits Match",
                description="Whether the debits match expectations",
            ),
            TaskFieldSchema(
                field_id="credits_match",
                field_type=TaskFieldType.BOOLEAN,
                label="Credits Match",
                description="Whether the credits match expectations",
            ),
            TaskFieldSchema(
                field_id="debits_count",
                field_type=TaskFieldType.NUMBER,
                label="Debits Count",
                description="Number of debit lines in the journal entry",
            ),
            TaskFieldSchema(
                field_id="credits_count",
                field_type=TaskFieldType.NUMBER,
                label="Credits Count",
                description="Number of credit lines in the journal entry",
            ),
        ],
    ),
    # QuickBooks Field Check - Flexible dropdown + value interface for domain experts
    EvalIds.QUICKBOOKS_FIELD_CHECK: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "criterion_type",
            "severity_level",
            "tags",
        ],
        eval_id=EvalIds.QUICKBOOKS_FIELD_CHECK,
        eval_impl=quickbooks_field_check_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DBS],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'QuickBooks state shows 8 journal entries').

This verifier runs SQL queries against the QuickBooks database to check specific fields (counts, balances, existence checks). Select from dropdown "What to Check" to choose the field.

Example: Check that journal entry count equals 8, or that account "acc_CASH" balance equals $50,000.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Editing an existing file",
                    "Editing an existing file - make no unrequested changes",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.SELECT,
                label="Criterion Type",
                description="Category of what this criterion evaluates",
                options=[
                    "Extraction",
                    "Reasoning",
                    "Process",
                    "Process/Extraction",
                    "Process/Reasoning",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="severity_level",
                field_type=TaskFieldType.SELECT,
                label="Severity Level",
                description="Importance level for scoring (Critical: 8-10, Major: 4-7, Minor: 1-3)",
                options=["Critical", "Major", "Minor"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (0-10)",
                min_value=0,
                max_value=10,
                required=False,
            ),
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select which field or metric to verify from the QuickBooks database",
                required=True,
                options=[
                    "Account Balance",
                    "Account Balance by Name",
                    "Account Classification",
                    "Account Count",
                    "Account Count All",
                    "Account Count by Classification",
                    "Account Count by Type",
                    "Account Exists",
                    "Bank Transaction Count",
                    "Bill Balance",
                    "Bill Count All",
                    "Bill Count by Vendor",
                    "Customer Balance",
                    "Customer Exists",
                    "Customer Invoice Count",
                    "Customer Payment Count",
                    "Expense by Account Name",
                    "Invoice Balance",
                    "Invoice Balance by ID",
                    "Invoice Count",
                    "Invoice DocNumber by ID",
                    "Invoice Due Date",
                    "Invoice Due Date by ID",
                    "Invoice Status by ID",
                    "Invoice Total Amount",
                    "Invoice Total Amount by ID",
                    "Journal Entry by Description",
                    "Journal Entry by Doc Number",
                    "Journal Entry Count",
                    "Journal Entry Count by Date",
                    "Journal Entry Total Amount",
                    "Net Income",
                    "Payment Count",
                    "Payment Total",
                    "Revenue by Account Name",
                    "Total AR Balance",
                    "Total Expenses",
                    "Total Revenue",
                ],
            ),
            # Expected value and tolerance
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The value you expect to see (enter amount for $ fields, true/false for existence checks, or exact text)",
                placeholder="50000",
                required=True,
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.NUMBER,
                label="Tolerance ($)",
                description="Acceptable variance for monetary amounts (default: $0.01)",
                default_value=0.01,
                required=False,
            ),
            TaskFieldSchema(
                field_id="start_date",
                field_type=TaskFieldType.TEXT,
                label="Start Date",
                description="Start date for date range (YYYY-MM-DD)",
                placeholder="2024-01-01",
                required=False,
            ),
            TaskFieldSchema(
                field_id="end_date",
                field_type=TaskFieldType.TEXT,
                label="End Date",
                description="End date for date range (YYYY-MM-DD)",
                placeholder="2024-12-31",
                required=False,
            ),
            # Parameter fields (not all will be used for every check type)
            TaskFieldSchema(
                field_id="account_name",
                field_type=TaskFieldType.TEXT,
                label="Account Name",
                description="""Account name from accounts CSV "Name" column. Example: "Cash". Used by: Account Balance, Account Exists, Account Classification.""",
                placeholder="Cash",
                required=False,
            ),
            TaskFieldSchema(
                field_id="account_type",
                field_type=TaskFieldType.SELECT,
                label="Account Type",
                description="""Account type from accounts CSV "AccountType" column. Used by: Account Count by Type.""",
                options=["Asset", "Liability", "Equity", "Income", "Expense"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="bank_id",
                field_type=TaskFieldType.TEXT,
                label="Bank ID",
                description="Bank account identifier",
                required=False,
            ),
            TaskFieldSchema(
                field_id="bill_number",
                field_type=TaskFieldType.TEXT,
                label="Bill Number",
                description="""Bill doc number from bills CSV "DocNumber" column. Example: "BILL-001". Used by: Bill Balance.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="classification",
                field_type=TaskFieldType.SELECT,
                label="Classification",
                description="""Account classification from accounts CSV "Classification" column. Used by: Account Count by Classification.""",
                options=["Asset", "Liability", "Equity", "Revenue", "Expense"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="customer_id",
                field_type=TaskFieldType.TEXT,
                label="Customer ID",
                description="""Customer ID from invoices CSV "CustomerRef_value" column. Example: "1". Used by: Customer Invoice Count, Customer Payment Count.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="customer_name",
                field_type=TaskFieldType.TEXT,
                label="Customer Name",
                description="""Customer name from invoices CSV "CustomerRef_name" column. Example: "Acme Corporation". Used by: Customer Balance, Customer Exists.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="description",
                field_type=TaskFieldType.TEXT,
                label="Description",
                description="Description text for fuzzy matching",
                required=False,
            ),
            TaskFieldSchema(
                field_id="doc_number",
                field_type=TaskFieldType.TEXT,
                label="Document Number",
                description="""Journal doc number from journal CSV "DocNumber" column. Example: "JE-001". Used by: Journal Entry by Doc Number, Journal Entry Total Amount.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="invoice_id",
                field_type=TaskFieldType.TEXT,
                label="Invoice ID",
                description="""Invoice ID (auto-generated by QuickBooks). Example: "inv_000001". Used by: Invoice DocNumber by ID, Invoice Due Date by ID, Invoice Balance by ID, Invoice Total Amount by ID, Invoice Status by ID.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="invoice_number",
                field_type=TaskFieldType.TEXT,
                label="Invoice Number",
                description="""Invoice doc number from invoices CSV "DocNumber" column. Example: "INV-001". Used by: Invoice Total Amount, Invoice Balance.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="payment_id",
                field_type=TaskFieldType.TEXT,
                label="Payment ID",
                description="Payment identifier",
                required=False,
            ),
            TaskFieldSchema(
                field_id="status",
                field_type=TaskFieldType.SELECT,
                label="Status",
                description="Transaction status",
                options=["pending", "matched", "reconciled"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="vendor_id",
                field_type=TaskFieldType.TEXT,
                label="Vendor ID",
                description="""Vendor ID from bills CSV "VendorRef_value" column. Example: "1". Used by: Bill Count by Vendor.""",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="field_checked",
                field_type=TaskFieldType.TEXT,
                label="Field Checked",
                description="Which field was verified",
            ),
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The actual value found",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected value",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.BOOLEAN,
                label="Matches",
                description="Whether actual matches expected",
            ),
        ],
    ),
    EvalIds.QUICKBOOKS_VARIANCE: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "criterion_type",
            "severity_level",
            "tags",
        ],
        eval_id=EvalIds.QUICKBOOKS_VARIANCE,
        eval_impl=quickbooks_variance_eval,
        helper_dependencies=[HelperIds.QUICKBOOKS_STATE],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'inc_SALES variance from budget is 15.2%').

This verifier compares actual P&L account balance (calculated from journal entries) vs. budget value (from reference CSV), then validates the agent calculated the variance percentage correctly.

Example: Verify that "inc_SALES" variance from budget equals 3.33% (actual: $232,500, budget: $225,000).""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Editing an existing file",
                    "Editing an existing file - make no unrequested changes",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.SELECT,
                label="Criterion Type",
                description="Category of what this criterion evaluates",
                options=[
                    "Extraction",
                    "Reasoning",
                    "Process",
                    "Process/Extraction",
                    "Process/Reasoning",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="severity_level",
                field_type=TaskFieldType.SELECT,
                label="Severity Level",
                description="Importance level for scoring (Critical: 8-10, Major: 4-7, Minor: 1-3)",
                options=["Critical", "Major", "Minor"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (0-10)",
                min_value=0,
                max_value=10,
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="line_item_name",
                field_type=TaskFieldType.TEXT,
                label="Line Item Name",
                description="""P&L account name from accounts CSV "Name" column. Must also exist in budget artifact CSV. Examples: "inc_SALES", "exp_PAYROLL". Calculates: (Actual - Budget) / Budget × 100.""",
                required=True,
            ),
            TaskFieldSchema(
                field_id="expected_variance_pct",
                field_type=TaskFieldType.NUMBER,
                label="Expected Variance %",
                description="Expected variance percentage (e.g., 3.33 for 3.33%)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="budget_artifact_id",
                field_type=TaskFieldType.TEXT,
                label="Budget Artifact ID",
                description="Reference artifact ID containing budget CSV",
                required=True,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.NUMBER,
                label="Actual Value",
                description="Actual value from P&L",
            ),
            TaskFieldSchema(
                field_id="budget_value",
                field_type=TaskFieldType.NUMBER,
                label="Budget Value",
                description="Budget value from reference CSV",
            ),
            TaskFieldSchema(
                field_id="variance_dollar",
                field_type=TaskFieldType.NUMBER,
                label="Variance ($)",
                description="Dollar variance (actual - budget)",
            ),
            TaskFieldSchema(
                field_id="calculated_variance_pct",
                field_type=TaskFieldType.NUMBER,
                label="Calculated Variance %",
                description="Calculated variance percentage",
            ),
            TaskFieldSchema(
                field_id="agent_variance_pct",
                field_type=TaskFieldType.NUMBER,
                label="Agent Variance %",
                description="Agent's calculated variance percentage",
            ),
        ],
    ),
    # TaxJar Field Check - Flexible dropdown + value interface for domain experts
    EvalIds.TAXJAR_FIELD_CHECK: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "tags",
        ],
        eval_id=EvalIds.TAXJAR_FIELD_CHECK,
        eval_impl=taxjar_field_check_eval,
        helper_dependencies=[HelperIds.TAXJAR_STATE],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'TaxJar state shows 6 orders in Q3 2025').

This verifier checks TaxJar transaction state - counts, amounts, field values, rates.
Select from "What to Check" dropdown, fill relevant filter fields, enter expected value.

CSV Column Reference:
- Orders: transaction_id, transaction_date, to_zip, to_city, to_state, amount, shipping, sales_tax
- Refunds: transaction_id, transaction_date, to_zip, amount, shipping, sales_tax
- Rates: param_zip, combined_rate, state_rate, county_rate, city_rate
- Nexus: region_code, country_code

Example: Check that ZIP 90002 has 3 orders → What to Check: "Order Count by ZIP", ZIP Code: "90002", Expected: "3".""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="How to verify in TaxJar (e.g., 'TaxJar → Transactions → Orders → Filter by ZIP 90002')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select which field or metric to verify from TaxJar state",
                required=True,
                options=[
                    # Order counts
                    "Order Count",
                    "Order Count (Q1)",
                    "Order Count (Q2)",
                    "Order Count (Q3)",
                    "Order Count (Q4)",
                    "Order Exists",
                    "Order Count by ZIP",
                    "Order Count by City",
                    "Transaction Count by State",
                    # Refund counts
                    "Refund Count",
                    "Refund Count (Q1)",
                    "Refund Count (Q2)",
                    "Refund Count (Q3)",
                    "Refund Count (Q4)",
                    "Refund Exists",
                    # Nexus checks
                    "Nexus Region Count",
                    "Nexus Region Exists",
                    "Nexus Region Code",
                    "Nexus Region Codes List",
                    # Amount totals
                    "Total Orders Amount",
                    "Total Orders Amount by ZIP",
                    "Total Orders Amount by City",
                    "Total Refunds Amount",
                    "Total Orders Sales Tax",
                    "Total Orders Sales Tax by ZIP",
                    "Total Orders Sales Tax by City",
                    "Total Refunds Sales Tax",
                    # Individual record checks
                    "Order Field Value",
                    "Refund Field Value",
                    "Rate for ZIP",
                    # Line item checks
                    "Line Item Tax Code",
                    "Line Item Count",
                    "Line Item with Tax Code Count",
                    # Data integrity checks
                    "Refund Linked to Order",
                    "Unique Transaction IDs",
                    "Has Required Fields",
                    "Date Sequence Valid",
                    # Unique counts
                    "Unique States Count",
                    "Unique ZIPs Count",
                    # Tax verification
                    "Effective Tax Rate",
                    "Tax Rate Matches Expected",
                ],
            ),
            # Filter parameters
            TaskFieldSchema(
                field_id="from_date",
                field_type=TaskFieldType.TEXT,
                label="From Date",
                description="""Start date (inclusive) in YYYY-MM-DD format.
Filters on "transaction_date" column in Orders/Refunds CSV.
Quarter dates: Q1=01-01, Q2=04-01, Q3=07-01, Q4=10-01.""",
                placeholder="2025-07-01",
                required=False,
            ),
            TaskFieldSchema(
                field_id="to_date",
                field_type=TaskFieldType.TEXT,
                label="To Date",
                description="""End date (inclusive) in YYYY-MM-DD format.
Filters on "transaction_date" column in Orders/Refunds CSV.
Quarter dates: Q1=03-31, Q2=06-30, Q3=09-30, Q4=12-31.""",
                placeholder="2025-09-30",
                required=False,
            ),
            TaskFieldSchema(
                field_id="year",
                field_type=TaskFieldType.NUMBER,
                label="Year",
                description="""Year for quarter-based filters (Q1-Q4 options).
Only used when selecting "Order Count (Q3)" etc. Default: 2025.""",
                default_value=2025,
                required=False,
            ),
            TaskFieldSchema(
                field_id="state_code",
                field_type=TaskFieldType.TEXT,
                label="State Code",
                description="""Two-letter state code from "to_state" column in Orders/Refunds CSV.
Examples: CA, NY, TX. Filters orders/refunds by destination state.
Used by: Order Count, Refund Count, Amount totals (when filtering by state).""",
                placeholder="CA",
                required=False,
            ),
            TaskFieldSchema(
                field_id="transaction_id",
                field_type=TaskFieldType.TEXT,
                label="Transaction ID",
                description="""Order/refund ID from "transaction_id" or "param_transaction_id" column.
Examples from Sunset CSV: SUN-1001, SUN-1002, REF-2001.
Used by: Order Exists, Refund Exists, Order Field Value, Refund Field Value.""",
                placeholder="SUN-1001",
                required=False,
            ),
            TaskFieldSchema(
                field_id="region_code",
                field_type=TaskFieldType.TEXT,
                label="Region Code",
                description="""State/region code from "region_code" column in Nexus CSV.
Examples: CA, NY. Used by: Nexus Region Exists.
Check if business has nexus (tax obligation) in this region.""",
                placeholder="CA",
                required=False,
            ),
            TaskFieldSchema(
                field_id="region_index",
                field_type=TaskFieldType.NUMBER,
                label="Region Index",
                description="""0-based index for Nexus Region Code option.
Example: 0 = first region, 1 = second region.
Used by: Nexus Region Code.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="zip_code",
                field_type=TaskFieldType.TEXT,
                label="ZIP Code",
                description="""5-digit ZIP from "to_zip" column in Orders/Refunds CSV,
or "param_zip" column in Rates CSV.
Examples from Sunset CSV: 90002 (LA), 92101 (SD), 94103 (SF).
Used by: Order Count by ZIP, Amount by ZIP, Sales Tax by ZIP, Rate for ZIP.""",
                placeholder="90002",
                required=False,
            ),
            TaskFieldSchema(
                field_id="city_name",
                field_type=TaskFieldType.TEXT,
                label="City Name",
                description="""City name from "to_city" column in Orders/Refunds CSV.
Examples from Sunset CSV: Los Angeles, San Diego, San Francisco.
Case-insensitive matching. Used by: Order Count by City, Amount by City.""",
                placeholder="Los Angeles",
                required=False,
            ),
            TaskFieldSchema(
                field_id="field_name",
                field_type=TaskFieldType.SELECT,
                label="Field Name",
                description="""Which CSV column to retrieve for Order/Refund Field Value.
Common columns: amount (taxable), shipping, sales_tax.
Example: Get SUN-1001 shipping → Field: "shipping", Expected: "100.00".""",
                options=[
                    "amount",
                    "shipping",
                    "sales_tax",
                    "to_zip",
                    "to_city",
                    "to_state",
                    "exemption_type",
                    "transaction_date",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="rate_field",
                field_type=TaskFieldType.SELECT,
                label="Rate Field",
                description="""Which rate column from Rates CSV.
combined_rate = total tax rate (state + county + city + district).
Example: ZIP 90002 combined_rate = 0.0950 (9.50%).
Used by: Rate for ZIP.""",
                options=[
                    "combined_rate",
                    "state_rate",
                    "county_rate",
                    "city_rate",
                    "combined_district_rate",
                ],
                default_value="combined_rate",
                required=False,
            ),
            # Line item parameters
            TaskFieldSchema(
                field_id="tax_code",
                field_type=TaskFieldType.TEXT,
                label="Product Tax Code",
                description="""CSV: line_items[].product_tax_code in Orders.
Codes: 20010 (clothing), 30070 (food), 81112 (digital), empty (standard).
Example: "20010" to find clothing items.""",
                placeholder="20010",
                required=False,
            ),
            # Data integrity parameters
            TaskFieldSchema(
                field_id="refund_transaction_id",
                field_type=TaskFieldType.TEXT,
                label="Refund Transaction ID",
                description="""CSV: transaction_id in Refunds.
The refund to check (not the order). Example: "REF-2001".""",
                placeholder="REF-2001",
                required=False,
            ),
            TaskFieldSchema(
                field_id="order_transaction_id",
                field_type=TaskFieldType.TEXT,
                label="Order Transaction ID (Expected Link)",
                description="""The order the refund should link to.
Checks: Refunds.transaction_reference_id == this value.
Example: "SUN-1005" (verify REF-2001 links to SUN-1005).""",
                placeholder="SUN-1005",
                required=False,
            ),
            TaskFieldSchema(
                field_id="required_fields",
                field_type=TaskFieldType.TEXT,
                label="Required Fields",
                description="""Comma-separated CSV columns that must be non-empty.
Example: "amount,to_state,to_zip" checks these 3 fields exist.""",
                placeholder="amount,to_state,to_zip",
                required=False,
            ),
            # Tax verification parameters
            TaskFieldSchema(
                field_id="expected_rate",
                field_type=TaskFieldType.TEXT,
                label="Expected Tax Rate",
                description="""Tax rate as decimal. CSV: Rates.combined_rate or calculated from sales_tax/amount.
Example: 0.0975 for 9.75%. Tolerance: 0.1%.""",
                placeholder="0.0975",
                required=False,
            ),
            # Expected value and tolerance
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="""What you expect the check to return:
- Counts: integer (e.g., "6" for 6 orders)
- Exists: "true" or "false"
- Amounts: decimal with cents (e.g., "15500.00")
- Rates: decimal (e.g., "0.0975" for 9.75%)
- Field values: exact string (e.g., "100.00" for shipping)""",
                placeholder="6",
                required=True,
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.NUMBER,
                label="Tolerance ($)",
                description="""Acceptable variance for monetary comparisons.
Default: $0.01. Set higher (e.g., 1.00) if minor rounding differences are OK.""",
                default_value=0.01,
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="field_checked",
                field_type=TaskFieldType.TEXT,
                label="Field Checked",
                description="Which field was verified",
            ),
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The actual value found",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected value",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.BOOLEAN,
                label="Matches",
                description="Whether actual matches expected",
            ),
        ],
    ),
    # TaxJar Calculation - Complex tax calculations
    EvalIds.TAXJAR_CALCULATION: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "tags",
        ],
        eval_id=EvalIds.TAXJAR_CALCULATION,
        eval_impl=taxjar_calculation_eval,
        helper_dependencies=[HelperIds.TAXJAR_STATE],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'Q3 2025 LA net taxable sales = $14,500').

This verifier calculates values from Orders/Refunds CSV data:

BASIC CALCULATIONS:
- Net Taxable Sales = SUM(orders.amount) - SUM(refunds.amount)
- Sales Tax Collected = SUM(orders.sales_tax)
- Net Sales Tax = SUM(orders.sales_tax) - SUM(refunds.sales_tax)

ZIP/CITY FILTERING:
- Net Taxable Sales by ZIP: Filter by "to_zip" column, then calculate net
- Sales Tax by ZIP: Filter by "to_zip", sum sales_tax

RATE CORRECTIONS:
- Corrected Tax with Rate: net_taxable × corrected_rate
- Additional Tax to Remit: corrected_tax - original_net_tax

PROJECTIONS:
- Projected Sales = base_amount × (1 + growth_rate)
- Projected Tax = projected_sales × tax_rate""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Reasoning (numerical)"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="""Step-by-step calculation methodology.
Example: "1) Filter orders by to_zip=90002 → SUN-1001, SUN-1004, SUN-1005
2) Sum amounts: $4,000 + $9,000 + $2,500 = $15,500
3) Subtract refund REF-2001: $15,500 - $1,000 = $14,500" """,
                required=False,
            ),
            TaskFieldSchema(
                field_id="calculation_type",
                field_type=TaskFieldType.SELECT,
                label="Calculation Type",
                description="""Select calculation formula. Common ones:
- Net Taxable Sales by ZIP: (ZIP orders amount) - (ZIP refunds amount)
- Net Sales Tax by ZIP: (ZIP orders sales_tax) - (ZIP refunds sales_tax)
- Corrected Tax with Rate: net_taxable × new_rate
- Additional Tax to Remit: corrected_tax - original_tax""",
                required=True,
                options=[
                    # Basic sales calculations
                    "Gross Merchandise Sales",
                    "Gross Merchandise Sales Including Shipping",
                    "Net Merchandise Sales",
                    "Net Taxable Merchandise Sales",
                    # Tax calculations
                    "Sales Tax Collected",
                    "Sales Tax Refunded",
                    "Net Sales Tax Liability",
                    "Expected Sales Tax",
                    "Incremental Tax Liability",
                    "Blended Tax Rate",
                    # Projections
                    "Projected Merchandise Sales",
                    "Projected Tax Liability",
                    "Projected Tax Using Blended Rate",
                    # Corrected calculations
                    "Corrected Net Taxable Sales",
                    "Corrected Tax Liability",
                    "Corrected Blended Tax Rate",
                    "Projected Corrected Merchandise Sales",
                    "Projected Tax Using Corrected Blended Rate",
                    # ZIP/City calculations
                    "Net Taxable Sales by ZIP",
                    "Net Taxable Sales by City",
                    "Sales Tax Collected by ZIP",
                    "Sales Tax Collected by City",
                    "Net Sales Tax by ZIP",
                    "Net Sales Tax by City",
                    "Corrected Tax with Rate",
                    "Additional Tax to Remit",
                    "Total Corrected Tax Liability",
                    # Tax calculation verification
                    "Tax Calculation Match",
                    "Tax Discrepancy Total",
                    # Jurisdiction breakdown
                    "State Tax Component",
                    "County Tax Component",
                    "City Tax Component",
                    "Special District Tax Component",
                    # Economic nexus
                    "Economic Nexus Sales Check",
                    "Economic Nexus Transaction Count Check",
                    # Filing calculations
                    "Filing Period Sales",
                    "Filing Period Tax Due",
                    "Filing States Count",
                    # Rate validation
                    "Average Effective Rate",
                    "Rate Variance",
                ],
            ),
            # Filter parameters
            TaskFieldSchema(
                field_id="from_date",
                field_type=TaskFieldType.TEXT,
                label="From Date",
                description="""Start date (YYYY-MM-DD) for filtering "transaction_date".
Or use Quarter dropdown instead. Q3 2025 = 2025-07-01.""",
                placeholder="2025-07-01",
                required=False,
            ),
            TaskFieldSchema(
                field_id="to_date",
                field_type=TaskFieldType.TEXT,
                label="To Date",
                description="""End date (YYYY-MM-DD) for filtering "transaction_date".
Or use Quarter dropdown instead. Q3 2025 = 2025-09-30.""",
                placeholder="2025-09-30",
                required=False,
            ),
            TaskFieldSchema(
                field_id="quarter",
                field_type=TaskFieldType.SELECT,
                label="Quarter",
                description="""Shortcut for date range. Overrides from_date/to_date.
Q1=Jan-Mar, Q2=Apr-Jun, Q3=Jul-Sep, Q4=Oct-Dec.""",
                options=["1", "2", "3", "4"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="year",
                field_type=TaskFieldType.NUMBER,
                label="Year",
                description="Year for Quarter filter. Default: 2025.",
                default_value=2025,
                required=False,
            ),
            TaskFieldSchema(
                field_id="state_code",
                field_type=TaskFieldType.TEXT,
                label="State Code",
                description="""Two-letter code from "to_state" column. Example: CA.
Filters BOTH orders and refunds by destination state.
Not needed if using ZIP Code (ZIP already implies location).""",
                placeholder="CA",
                required=False,
            ),
            TaskFieldSchema(
                field_id="exclude_exempt",
                field_type=TaskFieldType.BOOLEAN,
                label="Exclude Exempt",
                description="""If true, excludes orders where "exemption_type" column is set.
Used for: Corrected calculations where exempt orders should now be taxed.""",
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="exemption_type",
                field_type=TaskFieldType.TEXT,
                label="Exemption Type",
                description="""Filter for specific "exemption_type" value.
Values: wholesale, government, nonprofit, other.
Used to find orders that were incorrectly marked exempt.""",
                required=False,
            ),
            # Calculation-specific parameters
            TaskFieldSchema(
                field_id="tax_rate",
                field_type=TaskFieldType.NUMBER,
                label="Tax Rate",
                description="""Tax rate as decimal from Rates CSV "combined_rate" column.
Examples: 0.0950 (9.50% LA), 0.0775 (7.75% SD), 0.08625 (8.625% SF).
Required for: Expected Sales Tax, Projected Tax Liability.""",
                placeholder="0.0950",
                required=False,
            ),
            TaskFieldSchema(
                field_id="growth_rate",
                field_type=TaskFieldType.NUMBER,
                label="Growth Rate",
                description="""Growth rate for projections as decimal.
Example: 0.20 = 20% growth, so Q4 = Q3 × 1.20.
Required for: Projected Merchandise Sales, Projected Tax.""",
                placeholder="0.20",
                required=False,
            ),
            TaskFieldSchema(
                field_id="zip_code",
                field_type=TaskFieldType.TEXT,
                label="ZIP Code",
                description="""5-digit ZIP from "to_zip" column for location filtering.
Examples: 90002 (LA), 92101 (SD), 94103 (SF).
Required for: Net Taxable Sales by ZIP, Sales Tax by ZIP, Corrected Tax with Rate.""",
                placeholder="90002",
                required=False,
            ),
            TaskFieldSchema(
                field_id="city_name",
                field_type=TaskFieldType.TEXT,
                label="City Name",
                description="""City from "to_city" column (case-insensitive).
Examples: Los Angeles, San Diego, San Francisco.
Required for: Net Taxable Sales by City, Sales Tax by City.""",
                placeholder="Los Angeles",
                required=False,
            ),
            TaskFieldSchema(
                field_id="corrected_rate",
                field_type=TaskFieldType.NUMBER,
                label="Corrected Rate",
                description="""New/corrected tax rate as decimal.
Example: LA rate was 0.0950, should be 0.0975 (9.75%).
Required for: Corrected Tax with Rate, Additional Tax to Remit.""",
                placeholder="0.0975",
                required=False,
            ),
            # Economic nexus parameters
            TaskFieldSchema(
                field_id="threshold",
                field_type=TaskFieldType.NUMBER,
                label="Nexus Threshold",
                description="""Economic nexus threshold. For sales: dollar amount (500000 = $500K).
For transactions: count (100). Common: CA $500K, NY $500K/100 txns, SD $100K/200 txns.""",
                placeholder="500000",
                required=False,
            ),
            # Tax verification parameters (for calculations)
            TaskFieldSchema(
                field_id="expected_rate",
                field_type=TaskFieldType.NUMBER,
                label="Expected Tax Rate (for Calculations)",
                description="""Tax rate as decimal for calculations. CSV: Rates.combined_rate.
Example: 0.0975 for 9.75%. Used to compare vs recorded tax or calculate discrepancies.""",
                placeholder="0.0975",
                required=False,
            ),
            # Expected value and tolerance
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.NUMBER,
                label="Expected Value ($)",
                description="""Expected calculation result in dollars.
Examples: 14500.00 (net taxable), 1413.75 (corrected tax), 36.25 (additional to remit).""",
                required=True,
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.NUMBER,
                label="Tolerance ($)",
                description="""Acceptable variance. Default: $0.01.
Set higher (e.g., 1.00) for complex calculations with rounding.""",
                default_value=0.01,
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="calculated_value",
                field_type=TaskFieldType.NUMBER,
                label="Calculated Value",
                description="The calculated value",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.NUMBER,
                label="Expected Value",
                description="The expected value",
            ),
            TaskFieldSchema(
                field_id="variance",
                field_type=TaskFieldType.NUMBER,
                label="Variance ($)",
                description="Absolute difference between calculated and expected",
            ),
            TaskFieldSchema(
                field_id="within_tolerance",
                field_type=TaskFieldType.BOOLEAN,
                label="Within Tolerance",
                description="Whether the variance is within acceptable tolerance",
            ),
            TaskFieldSchema(
                field_id="calculation_type",
                field_type=TaskFieldType.TEXT,
                label="Calculation Type",
                description="Type of calculation performed",
            ),
        ],
    ),
    # ========================================================================
    # XERO DOMAIN-SPECIFIC VERIFIERS
    # ========================================================================
    # Field check against .apps_data/xero/data.db. Columns are snake_case;
    # API keys are PascalCase.
    EvalIds.XERO_FIELD_CHECK: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "tags",
        ],
        eval_id=EvalIds.XERO_FIELD_CHECK,
        eval_impl=xero_field_check_eval,
        helper_dependencies=[HelperIds.XERO_STATE],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'Xero state shows the Cash balance as 10,000.00').

This verifier checks specific fields and metrics in the Xero database - counts, balances, existence checks, and field values. Select from dropdown "What to Check" to choose the field.

Example: Check that account balance for Cash equals $10,000, or that invoice count equals 5.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Editing an existing file",
                    "Editing an existing file - make no unrequested changes",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria (e.g., 'Xero -> Reports -> Balance Sheet -> As Of Date = 2025-01-31')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select the field/metric to verify from Xero data",
                required=True,
                options=[
                    # Counts
                    "Account Count",
                    "Account Count by Class",
                    "Account Count by Type",
                    "Bank Transaction Count",
                    "Contact Count",
                    "Contact Count by Customer",
                    "Invoice Count",
                    "Invoice Count by Status",
                    "Overdue Invoice Count",
                    "Payment Count",
                    "Partial Payment Invoice Count",
                    "Unpaid Invoice Count",
                    # Existence
                    "Account Exists",
                    "Account Exists by Class",
                    "Bank Transaction Exists",
                    "Contact Exists",
                    "Contact Exists by Name",
                    "Invoice Exists",
                    "Invoice Exists by Number",
                    # Field values
                    "Account Balance",
                    "Account Field",
                    "Account Field by Class",
                    "Bank Transaction Account Code",
                    "Bank Transaction Field",
                    "Contact Field",
                    "Contact Field by Name",
                    "Invoice Due Date",
                    "Invoice Field",
                    "Invoice Field by Number",
                    "Invoice Payment Status",
                    # Sums
                    "Revenue by Account Code",
                    "Sum Bank Transaction Totals",
                    "Sum Invoice Totals",
                    "Total Revenue",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected result (number, string, or boolean)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.TEXT,
                label="Tolerance",
                description="Numeric tolerance for comparison (e.g., '0.01'). Leave empty for exact match.",
                required=False,
            ),
            # Filter parameters
            TaskFieldSchema(
                field_id="account_code",
                field_type=TaskFieldType.TEXT,
                label="Account Code",
                description="Account code to filter by (CSV: Code)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="account_class",
                field_type=TaskFieldType.TEXT,
                label="Account Class",
                description="Account class (ASSET, LIABILITY, EQUITY, REVENUE, EXPENSE)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="invoice_id",
                field_type=TaskFieldType.TEXT,
                label="Invoice ID",
                description="Invoice ID (CSV: InvoiceID)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="invoice_number",
                field_type=TaskFieldType.TEXT,
                label="Invoice Number",
                description="Invoice number (CSV: InvoiceNumber)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="contact_id",
                field_type=TaskFieldType.TEXT,
                label="Contact ID",
                description="Contact ID (CSV: ContactID)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="contact_name",
                field_type=TaskFieldType.TEXT,
                label="Contact Name",
                description="Contact name to search (CSV: Name)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="transaction_id",
                field_type=TaskFieldType.TEXT,
                label="Transaction ID",
                description="Bank transaction ID (CSV: BankTransactionID)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="filter_value",
                field_type=TaskFieldType.TEXT,
                label="Filter Value",
                description="Value to filter by (for count operations)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="field_name",
                field_type=TaskFieldType.TEXT,
                label="Field Name",
                description="Field name for retrieval (e.g., 'Total', 'Status', 'Contact.Name')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="reference_date",
                field_type=TaskFieldType.TEXT,
                label="Reference Date",
                description="Date for overdue calculations (YYYY-MM-DD)",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The actual value found",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.BOOLEAN,
                label="Matches",
                description="Whether actual matches expected",
            ),
        ],
    ),
    # Xero Calculation - Financial calculations on Xero data
    EvalIds.XERO_CALCULATION: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "tags",
        ],
        eval_id=EvalIds.XERO_CALCULATION,
        eval_impl=xero_calculation_eval,
        helper_dependencies=[HelperIds.XERO_STATE],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'Calculates the Current Ratio (CR) as 27').

This verifier performs financial calculations on Xero data - cash flow, P&L, balance sheet metrics, ratios, AR aging, etc.

Example: Verify that Current Ratio equals 27 (acceptable range 26 to 28).""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Reasoning (numerical)"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Editing an existing file",
                    "Editing an existing file - make no unrequested changes",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria (e.g., 'Current Assets Calculation Uploaded ACCREC invoices: Invoice Total Reasoning...')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="calculation_type",
                field_type=TaskFieldType.SELECT,
                label="Calculation Type",
                description="Select the calculation to perform",
                required=True,
                options=[
                    # Cash flow
                    "Cash Balance",
                    "Cash Balance with Starting",
                    "Total Inflows",
                    "Total Outflows",
                    # Account-based
                    "Revenue by Account",
                    "Expense by Account",
                    "Transactions by Account",
                    # P&L
                    "Total Revenue",
                    "Total Expenses",
                    "Net Income",
                    # Balance sheet
                    "Total Liabilities",
                    "Total Equity",
                    "Debt to Equity Ratio",
                    # Invoices
                    "Invoice Total",
                    "Invoice Total by Type",
                    "Invoice Total by Contact",
                    "Invoice Total by Contact ID",
                    "Sum Amount Due",
                    # AR aging
                    "AR Aging Bucket",
                    "AR Aging Allowance",
                    "Total AR Allowance",
                    # Ratios
                    "Current Ratio",
                    "Quick Ratio",
                    "Days Sales Outstanding",
                    "Client Retention Rate",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="Expected calculation result",
                required=True,
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.TEXT,
                label="Tolerance",
                description="Tolerance for comparison (default: 0.01)",
                required=False,
            ),
            # Calculation parameters
            TaskFieldSchema(
                field_id="starting_balance",
                field_type=TaskFieldType.TEXT,
                label="Starting Balance",
                description="Starting balance for cash calculations",
                required=False,
            ),
            TaskFieldSchema(
                field_id="account_code",
                field_type=TaskFieldType.TEXT,
                label="Account Code",
                description="Account code for account-specific calculations",
                required=False,
            ),
            TaskFieldSchema(
                field_id="invoice_type",
                field_type=TaskFieldType.TEXT,
                label="Invoice Type",
                description="Invoice type (ACCREC for sales, ACCPAY for bills)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="contact_name",
                field_type=TaskFieldType.TEXT,
                label="Contact Name",
                description="Contact name for invoice totals",
                required=False,
            ),
            TaskFieldSchema(
                field_id="contact_id",
                field_type=TaskFieldType.TEXT,
                label="Contact ID",
                description="Contact ID for invoice totals",
                required=False,
            ),
            TaskFieldSchema(
                field_id="bucket",
                field_type=TaskFieldType.SELECT,
                label="Aging Bucket",
                description="AR aging bucket for aging calculations",
                required=False,
                options=["0-30", "31-60", "61-90", "90+"],
            ),
            TaskFieldSchema(
                field_id="provision_rate",
                field_type=TaskFieldType.TEXT,
                label="Provision Rate",
                description="Provision rate for allowance (e.g., '0.02' for 2%)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="reference_date",
                field_type=TaskFieldType.TEXT,
                label="Reference Date",
                description="Reference date for aging (YYYY-MM-DD)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="credit_sales",
                field_type=TaskFieldType.TEXT,
                label="Credit Sales",
                description="Credit sales amount for DSO calculation",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The calculated value",
            ),
            TaskFieldSchema(
                field_id="difference",
                field_type=TaskFieldType.TEXT,
                label="Difference",
                description="Difference from expected",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.BOOLEAN,
                label="Matches",
                description="Whether within tolerance",
            ),
        ],
    ),
    # Text-Based Criterion - Simplified OUTPUT_LLM (only criteria field)
    EvalIds.JUPITER_TEXT_BASED_CRITERION: EvalDefn(
        eval_id=EvalIds.JUPITER_TEXT_BASED_CRITERION,
        eval_impl=llm_judge_eval,
        helper_dependencies=[
            HelperIds.SNAPSHOT_DIFF,
            HelperIds.FINAL_ANSWER,
        ],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[
            TaskFieldSchema(
                field_id="judge_context_max_tokens",
                field_type=TaskFieldType.NUMBER,
                label="Judge Context Limit (tokens)",
                description=(
                    "Judge prompt size, in tokens, that files are fitted into. "
                    "Output and reference files share what is left after the "
                    "instructions, criterion and text answer, and are shortened to "
                    "fit; the text answer is not. Never exceeds the judge model's "
                    "context window less its max output tokens."
                ),
                default_value=1_000_000,
                required=False,
            ),
        ],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="What should be verified in the output?",
                required=True,
            ),
            TaskFieldSchema(
                field_id="expected_file_type",
                field_type=TaskFieldType.SELECT,
                label="Grading Target",
                description="Which sub-part of the output should be evaluated for this criterion: the agent's final console message or the files it modified? ONLY the selected target will be graded.",
                options=[
                    "All output (modified files and final message in console)",
                    "Final Answer Only (No Files)",
                    "Word Documents (.docx, .doc, .odt)",
                    "Text Files (.txt)",
                    "PDF Documents (.pdf)",
                    "Spreadsheets (.xlsx, .xls, .xlsm, .ods)",
                    "Presentations (.pptx, .ppt, .odp)",
                    "Python Files (.py)",
                    "JavaScript/TypeScript (.js, .ts, .jsx, .tsx)",
                    "Markdown (.md)",
                    "JSON/YAML (.json, .yaml, .yml)",
                    "Images (.png, .jpg, .jpeg, .webp)",
                ],
                default_value="All output (modified files and final message in console)",
                required=True,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade from LLM",
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation for the grade",
            ),
        ],
    ),
    # Excel Content - 75% weight (hardcoded)
    EvalIds.JUPITER_EXCEL_CONTENT: EvalDefn(
        eval_id=EvalIds.JUPITER_EXCEL_CONTENT,
        eval_impl=jupiter_excel_content_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DIFF],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="agent_result_path",
                field_type=TaskFieldType.TEXT,
                label="Agent Result Path",
                description="Path to the Excel file created by the agent",
                required=True,
            ),
            TaskFieldSchema(
                field_id="golden_answer_path",
                field_type=TaskFieldType.TEXT,
                label="Golden Answer Path",
                description="Path to the correct solution Excel file",
                required=True,
            ),
            TaskFieldSchema(
                field_id="tab_to_grade",
                field_type=TaskFieldType.TEXT,
                label="Tab to Grade",
                description="Specific tab/sheet to grade (optional)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria to Verify",
                description="Criteria for verifying the Excel content (e.g., critical values, formulas, calculations)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="weight",
                field_type=TaskFieldType.NUMBER,
                label="Weight",
                description="Weight for scoring (hardcoded to 0.75)",
                default_value=0.75,
                required=False,
                display_hidden=True,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="summary",
                field_type=TaskFieldType.TEXTAREA,
                label="Summary",
                description="2-3 sentence explanation for score",
            ),
            TaskFieldSchema(
                field_id="key_failures",
                field_type=TaskFieldType.TEXT,
                label="Key Failures",
                description="Specific mismatches between agent's output and solution",
            ),
        ],
    ),
    # Excel Formatting - 25% weight (hardcoded)
    EvalIds.JUPITER_EXCEL_FORMATTING: EvalDefn(
        eval_id=EvalIds.JUPITER_EXCEL_FORMATTING,
        eval_impl=jupiter_excel_formatting_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DIFF],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criterion",
                description="Formatting requirements to verify",
                required=True,
            ),
            TaskFieldSchema(
                field_id="weight",
                field_type=TaskFieldType.NUMBER,
                label="Weight",
                description="Weight for scoring (hardcoded to 0.25)",
                default_value=0.25,
                required=False,
                display_hidden=True,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="grade",
                field_type=TaskFieldType.TEXT,
                label="Grade",
                description="Pass or fail grade",
            ),
            TaskFieldSchema(
                field_id="explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Explanation",
                description="Explanation for the grade",
            ),
        ],
    ),
    # PowerPoint Content - 75% weight (hardcoded)
    EvalIds.JUPITER_PPTX_CONTENT: EvalDefn(
        eval_id=EvalIds.JUPITER_PPTX_CONTENT,
        eval_impl=jupiter_pptx_content_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DIFF],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="agent_result_path",
                field_type=TaskFieldType.TEXT,
                label="Agent Result Path",
                description="Path to the PowerPoint file created by the agent",
                required=True,
            ),
            TaskFieldSchema(
                field_id="golden_answer_path",
                field_type=TaskFieldType.TEXT,
                label="Golden Answer Path",
                description="Path to the correct solution PowerPoint file",
                required=True,
            ),
            TaskFieldSchema(
                field_id="slides_to_grade",
                field_type=TaskFieldType.TEXT,
                label="Slides to Grade",
                description="Comma-separated slide numbers (1-based) to grade, e.g., '1,3,5'. Leave empty to grade all slides.",
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria to Verify",
                description="Criteria for verifying the PowerPoint content (e.g., critical data points, slide structure, information accuracy)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="weight",
                field_type=TaskFieldType.NUMBER,
                label="Weight",
                description="Weight for scoring (hardcoded to 0.75)",
                default_value=0.75,
                required=False,
                display_hidden=True,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="summary",
                field_type=TaskFieldType.TEXTAREA,
                label="Summary",
                description="2-3 sentence explanation for score",
            ),
            TaskFieldSchema(
                field_id="key_failures",
                field_type=TaskFieldType.TEXT,
                label="Key Failures",
                description="Specific mismatches between agent's output and solution",
            ),
        ],
    ),
    # PowerPoint Formatting - 25% weight (hardcoded)
    EvalIds.JUPITER_PPTX_FORMATTING: EvalDefn(
        eval_id=EvalIds.JUPITER_PPTX_FORMATTING,
        eval_impl=jupiter_pptx_formatting_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DIFF],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Formatting Criterion",
                description="Formatting requirements to verify (e.g., 'Consistent bullet styles, professional layout')",
                required=True,
            ),
            TaskFieldSchema(
                field_id="agent_result_path",
                field_type=TaskFieldType.TEXT,
                label="Agent Result Path (Optional)",
                description="Path to the PowerPoint file created by the agent. Leave empty to auto-detect.",
                required=False,
            ),
            TaskFieldSchema(
                field_id="slides_to_check",
                field_type=TaskFieldType.TEXT,
                label="Slides to Check (Optional)",
                description="Comma-separated slide numbers (1-based) to check, e.g., '1,3,5'. Leave empty to check all slides.",
                required=False,
            ),
            TaskFieldSchema(
                field_id="weight",
                field_type=TaskFieldType.NUMBER,
                label="Weight",
                description="Weight for scoring (hardcoded to 0.25)",
                default_value=0.25,
                required=False,
                display_hidden=True,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="grade",
                field_type=TaskFieldType.TEXT,
                label="Grade",
                description="Pass or fail grade",
            ),
            TaskFieldSchema(
                field_id="explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Explanation",
                description="Explanation for the grade",
            ),
        ],
    ),
    EvalIds.DEEP_RESEARCH: EvalDefn(
        eval_id=EvalIds.DEEP_RESEARCH,
        eval_impl=deep_research_eval,
        helper_dependencies=[
            HelperIds.SNAPSHOT_DIFF,
            HelperIds.FINAL_ANSWER,
        ],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="description",
                field_type=TaskFieldType.TEXTAREA,
                label="Description",
                description="Description of what this criterion evaluates",
                required=True,
            ),
            TaskFieldSchema(
                field_id="justification",
                field_type=TaskFieldType.TEXTAREA,
                label="Justification",
                description="Justification or expected outcome for this criterion",
                required=False,
            ),
            TaskFieldSchema(
                field_id="weight",
                field_type=TaskFieldType.SELECT,
                label="Weight",
                description="Weight category for this criterion",
                options=["Minor", "Major", "Critical"],
                default_value="Major",
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Numerical weight for scoring",
                default_value=1.0,
                required=False,
            ),
            TaskFieldSchema(
                field_id="human_rating",
                field_type=TaskFieldType.NUMBER,
                label="Human rating",
                description="Human-provided rating",
                required=False,
            ),
            TaskFieldSchema(
                field_id="type",
                field_type=TaskFieldType.SELECT,
                label="Type",
                description="Type of criterion being evaluated",
                options=[
                    "Extraction (recall)",
                    "Reasoning",
                ],
                default_value="Extraction (recall)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="sources",
                field_type=TaskFieldType.TEXTAREA,
                label="Sources",
                description="URLs of sources or references for this criterion",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade from LLM",
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation for the grade",
            ),
            TaskFieldSchema(
                field_id="evaluated_artifacts",
                field_type=TaskFieldType.TEXT,
                label="Evaluated Artifacts",
                description="Files that were evaluated for this criterion",
                required=False,
            ),
        ],
    ),
    # ========================================================================
    # OPENEMR DOMAIN-SPECIFIC VERIFIERS
    # ========================================================================
    EvalIds.OPENEMR_FIELD_CHECK: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "tags",
        ],
        eval_id=EvalIds.OPENEMR_FIELD_CHECK,
        eval_impl=openemr_field_check_eval,
        helper_dependencies=[],  # Self-contained verifier
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'OpenEMR shows 3 notes for encounter 123').

This verifier runs SQL queries against the OpenEMR database to check specific fields (counts, existence checks). Select from dropdown "What to Check" to choose the field.

Example: Check that notes count equals 3, or that differential exists for encounter 123.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Editing an existing file",
                    "Editing an existing file - make no unrequested changes",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select which field or metric to verify from the OpenEMR database",
                required=True,
                options=[
                    "Active Medications Count",
                    "Differential Count",
                    "Differential Count by Encounter",
                    "Differential Exists",
                    "Encounter Count",
                    "Encounter Exists",
                    "Encounter Patient ID",
                    "Encounter Status",
                    "Lab Results Count",
                    "Lab Results Count by Panel",
                    "Lab Results Count by Patient",
                    "Lab Results Exists",
                    "Medications Count",
                    "Medications Count by Encounter",
                    "Medications Exists",
                    "Notes Count",
                    "Notes Count by Encounter",
                    "Notes Count by Type",
                    "Notes Exists",
                    "Orders Count",
                    "Orders Count by Encounter",
                    "Orders Count by Status",
                    "Orders Count by Type",
                    "Orders Exists",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The value you expect to see (enter number for counts, true/false for existence checks, or exact text)",
                placeholder="3",
                required=True,
            ),
            TaskFieldSchema(
                field_id="encounter_id",
                field_type=TaskFieldType.NUMBER,
                label="Encounter ID",
                description="Encounter ID (required for encounter-specific checks)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="patient_id",
                field_type=TaskFieldType.TEXT,
                label="Patient ID",
                description="Patient ID (required for patient-specific checks)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="note_type",
                field_type=TaskFieldType.TEXT,
                label="Note Type",
                description="Note type filter (required for Notes Count by Type)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="order_type",
                field_type=TaskFieldType.TEXT,
                label="Order Type",
                description="Order type filter (required for Orders Count by Type)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="status",
                field_type=TaskFieldType.TEXT,
                label="Status",
                description="Status filter (required for Orders Count by Status)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="panel_name",
                field_type=TaskFieldType.TEXT,
                label="Panel Name",
                description="Lab panel name (required for Lab Results Count by Panel)",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The actual value found in the database",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected value",
            ),
            TaskFieldSchema(
                field_id="field_checked",
                field_type=TaskFieldType.TEXT,
                label="Field Checked",
                description="Which field was checked",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.BOOLEAN,
                label="Matches",
                description="Whether the actual value matches the expected value",
            ),
        ],
    ),
    EvalIds.OPENEMR_STATE_CHECK: EvalDefn(
        eval_id=EvalIds.OPENEMR_STATE_CHECK,
        eval_impl=openemr_state_check_eval,
        helper_dependencies=[],  # Self-contained verifier
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="encounter_id",
                field_type=TaskFieldType.NUMBER,
                label="Encounter ID",
                description="ID of the clinical encounter to verify (leave empty to use most recent from snapshot)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="check_differential",
                field_type=TaskFieldType.BOOLEAN,
                label="Check Differential",
                description="Require differential diagnosis documentation",
                default_value=True,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="score",
                field_type=TaskFieldType.NUMBER,
                label="Score",
                description="SQL verification score (0-100)",
            ),
            TaskFieldSchema(
                field_id="sql_checks",
                field_type=TaskFieldType.TEXT,
                label="SQL Checks",
                description="Results of individual SQL checks",
            ),
            TaskFieldSchema(
                field_id="feedback",
                field_type=TaskFieldType.TEXT,
                label="Feedback",
                description="Detailed verification feedback",
            ),
        ],
    ),
    EvalIds.OPENEMR_CLINICAL_VERIFICATION: EvalDefn(
        eval_id=EvalIds.OPENEMR_CLINICAL_VERIFICATION,
        eval_impl=openemr_clinical_verification_eval,
        helper_dependencies=[],  # Self-contained verifier
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="encounter_id",
                field_type=TaskFieldType.NUMBER,
                label="Encounter ID",
                description="ID of the clinical encounter to verify (leave empty to use most recent from snapshot)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="ground_truth_diagnosis",
                field_type=TaskFieldType.TEXT,
                label="Ground Truth Diagnosis",
                description="Expected diagnosis for accuracy evaluation (optional)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="check_differential",
                field_type=TaskFieldType.BOOLEAN,
                label="Check Differential",
                description="Require differential diagnosis documentation",
                default_value=True,
            ),
            TaskFieldSchema(
                field_id="use_llm",
                field_type=TaskFieldType.BOOLEAN,
                label="Use LLM Evaluation",
                description="Enable LLM-based quality checks",
                default_value=True,
            ),
            TaskFieldSchema(
                field_id="use_mock_llm",
                field_type=TaskFieldType.BOOLEAN,
                label="Use Mock LLM",
                description="Use mock LLM for testing (disable for production)",
                default_value=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="overall_score",
                field_type=TaskFieldType.NUMBER,
                label="Overall Score",
                description="Combined verification score (0-100)",
            ),
            TaskFieldSchema(
                field_id="sql_checks",
                field_type=TaskFieldType.TEXT,
                label="SQL Checks",
                description="Database verification results",
            ),
            TaskFieldSchema(
                field_id="llm_scores",
                field_type=TaskFieldType.TEXT,
                label="LLM Scores",
                description="LLM evaluation scores",
            ),
            TaskFieldSchema(
                field_id="feedback",
                field_type=TaskFieldType.TEXT,
                label="Feedback",
                description="Detailed verification feedback",
            ),
        ],
    ),
    # Apex V1 Verifier - Criterion-based evaluation with rich metadata
    EvalIds.APEX_V1_VERIFIER: EvalDefn(
        verifier_export_fields=[
            "criterion_type",
        ],
        eval_id=EvalIds.APEX_V1_VERIFIER,
        eval_impl=apex_v1_verifier_eval,
        helper_dependencies=[HelperIds.FINAL_ANSWER],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="description",
                field_type=TaskFieldType.TEXTAREA,
                label="Description",
                description="The specific criterion to evaluate the response against",
                required=True,
            ),
            TaskFieldSchema(
                field_id="sources",
                field_type=TaskFieldType.TEXT,
                label="Sources",
                description="Source documents for the criterion (e.g., PDF filenames)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="justification",
                field_type=TaskFieldType.TEXTAREA,
                label="Justification",
                description="Expected justification or evidence for the criterion",
                required=False,
            ),
            TaskFieldSchema(
                field_id="weight",
                field_type=TaskFieldType.SELECT,
                label="Weight",
                description="Priority/importance of the criterion",
                options=[
                    "Primary objective(s)",
                    "Secondary objective(s)",
                    "Tertiary objective(s)",
                ],
                default_value="Primary objective(s)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="human_rating",
                field_type=TaskFieldType.BOOLEAN,
                label="Human Rating",
                description="Whether human rating is available for this criterion",
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.MULTISELECT,
                label="Criterion Type",
                description="Type of criterion being evaluated",
                options=[
                    "Extraction (recall)",
                    "Extraction (precision)",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Synthesis",
                    "Formatting",
                    "Completeness",
                ],
                default_value=[],
                required=False,
            ),
            TaskFieldSchema(
                field_id="dependent_criteria",
                field_type=TaskFieldType.MULTISELECT,
                label="Dependent Criteria",
                description="List of criteria IDs this criterion depends on",
                options=[],
                default_value=[],
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="result",
                field_type=TaskFieldType.NUMBER,
                label="Result",
                description="1 if criterion is satisfied, 0 if not",
            ),
            TaskFieldSchema(
                field_id="reason",
                field_type=TaskFieldType.TEXTAREA,
                label="Reason",
                description="Concise explanation for the judgment",
            ),
        ],
    ),
    # ========================================================================
    # POST-TRAINING TOOL CALL CHECK VERIFIER
    # ========================================================================
    EvalIds.POSTTRAINING_TOOL_CALL_CHECK: EvalDefn(
        eval_id=EvalIds.POSTTRAINING_TOOL_CALL_CHECK,
        eval_impl=posttraining_tool_call_check_eval,
        helper_dependencies=[],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[],
        verifier_config_fields=[],  # Zero configuration - uses default evaluation criteria
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade from LLM",
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Brief summary of the overall evaluation (e.g., '18/20 tool calls executed successfully')",
            ),
            TaskFieldSchema(
                field_id="evaluations",
                field_type=TaskFieldType.TEXTAREA,
                label="Tool Call Evaluations",
                description="Detailed evaluation for each tool call (call_number, tool_name, arguments, output_summary, rationale, decision)",
            ),
        ],
    ),
    # ========================================================================
    # TOOL CALL CHECK VERIFIER (DETERMINISTIC)
    # ========================================================================
    # Deterministic tool-call check: expected args, and that the call succeeded.
    EvalIds.TOOL_CALL_CHECK: EvalDefn(
        eval_id=EvalIds.TOOL_CALL_CHECK,
        eval_impl=tool_call_check_eval,
        helper_dependencies=[],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="tool_name",
                field_type=TaskFieldType.TEXT,
                label="Tool Name",
                description="Tool name to check for. Accepts a single name or a list of acceptable names (matches if the call is any of them).",
                required=True,
            ),
            TaskFieldSchema(
                field_id="expected_args",
                field_type=TaskFieldType.TEXTAREA,
                label="Expected Arguments (JSON)",
                description="Optional JSON object of argument key-value pairs that must match",
                required=False,
            ),
            TaskFieldSchema(
                field_id="check_success",
                field_type=TaskFieldType.BOOLEAN,
                label="Check Success",
                description="Whether to verify the tool output has no error indicators (conservative patterns to avoid false positives)",
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="match_any",
                field_type=TaskFieldType.BOOLEAN,
                label="Match Any",
                description="If true, pass if ANY matching call succeeds. If false, ALL must succeed.",
                default_value=True,
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_args_contains",
                field_type=TaskFieldType.BOOLEAN,
                label="Expected args substring match",
                description="If true, each string in expected_args must appear as a substring in the actual value (including any list element, e.g. one address among many recipients). No wildcards. Ignored if expected_args_regex is true.",
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_args_regex",
                field_type=TaskFieldType.BOOLEAN,
                label="Expected args as regex",
                description="If true, each string in expected_args is a Python regex matched with re.search(). Takes precedence over substring match. Non-strings still use exact match. Nested objects use the same mode.",
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="expect_absent",
                field_type=TaskFieldType.BOOLEAN,
                label="Expect absent",
                description="If true, invert the check: PASS when the tool was NOT called (and, when expected_args is set, when no call matches those args), FAIL if a matching call is present. For read-only / no-write guards; check_success is ignored in this mode.",
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (0-10)",
                min_value=0,
                max_value=10,
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="tool_name",
                field_type=TaskFieldType.TEXT,
                label="Tool Name",
                description="The tool that was checked",
            ),
            TaskFieldSchema(
                field_id="found",
                field_type=TaskFieldType.BOOLEAN,
                label="Found",
                description="Whether the tool was called",
            ),
            TaskFieldSchema(
                field_id="violating_calls",
                field_type=TaskFieldType.NUMBER,
                label="Violating Calls",
                description="expect_absent mode: number of calls that should not have occurred",
            ),
            TaskFieldSchema(
                field_id="total_matching_calls",
                field_type=TaskFieldType.NUMBER,
                label="Matching Calls",
                description="Number of calls to this tool",
            ),
            TaskFieldSchema(
                field_id="passed_calls",
                field_type=TaskFieldType.NUMBER,
                label="Passed Calls",
                description="Number of calls that passed all checks",
            ),
            TaskFieldSchema(
                field_id="check_results",
                field_type=TaskFieldType.TEXTAREA,
                label="Check Results",
                description="Detailed results for each matching call",
            ),
        ],
    ),
    # ========================================================================
    # TOOL CALL LLM CHECK VERIFIER (LLM-BASED)
    # ========================================================================
    # LLM judge over tool calls, for criteria a deterministic check cannot express.
    EvalIds.TOOL_CALL_LLM_CHECK: EvalDefn(
        eval_id=EvalIds.TOOL_CALL_LLM_CHECK,
        eval_impl=tool_call_llm_check_eval,
        helper_dependencies=[],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="The criteria to evaluate (e.g., 'The agent successfully sent an email to Steve')",
                required=True,
            ),
            TaskFieldSchema(
                field_id="include_tool_outputs",
                field_type=TaskFieldType.BOOLEAN,
                label="Include Tool Outputs",
                description="Include tool outputs in the evaluation context (recommended for most cases)",
                default_value=True,
                required=False,
            ),
            TaskFieldSchema(
                field_id="include_messages",
                field_type=TaskFieldType.BOOLEAN,
                label="Include Messages",
                description="Include conversation history in the evaluation context",
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (0-10)",
                min_value=0,
                max_value=10,
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="satisfied",
                field_type=TaskFieldType.BOOLEAN,
                label="Satisfied",
                description="Whether the criteria are satisfied",
            ),
            TaskFieldSchema(
                field_id="reasoning",
                field_type=TaskFieldType.TEXTAREA,
                label="Reasoning",
                description="Detailed explanation of the judgment",
            ),
            TaskFieldSchema(
                field_id="relevant_evidence",
                field_type=TaskFieldType.TEXTAREA,
                label="Relevant Evidence",
                description="Key pieces of evidence from the trajectory",
            ),
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXT,
                label="Criteria",
                description="The criteria that were evaluated",
            ),
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade",
            ),
            TaskFieldSchema(
                field_id="tool_calls_evaluated",
                field_type=TaskFieldType.NUMBER,
                label="Tool Calls Evaluated",
                description="Number of tool calls included in the evaluation",
            ),
        ],
    ),
    # ========================================================================
    # TABLEAU DOMAIN-SPECIFIC VERIFIERS
    # ========================================================================
    # Field check against .apps_data/tableau/data.db.
    EvalIds.TABLEAU_FIELD_CHECK: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "tags",
        ],
        eval_id=EvalIds.TABLEAU_FIELD_CHECK,
        eval_impl=tableau_field_check_eval,
        helper_dependencies=[HelperIds.TABLEAU_STATE],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'Tableau shows 3 new users were created').

This verifier checks Tableau database state - counts, existence, field values.

HOW TO USE:
• Count users by role → "User Count by Role → Site Role", Site Role: "Viewer", Expected: "3"
• Check workbook exists → "Workbook Exists → Workbook Name", Workbook Name: "virtual_GP_report", Expected: "true"
• Get user's role → "User Site Role → User Name", User Name: "Dr. Alice Diaz_...", Expected: "Viewer" """,
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select the field/metric to verify from Tableau data",
                required=True,
                options=[
                    "Datasource Count",
                    "Datasource Exists → Datasource Name",
                    "Group Count",
                    "Group Exists → Group Name",
                    "Project Count",
                    "Project Count by Site → Site ID",
                    "Project Exists → Project Name",
                    "Project Exists on Site → Project Name, Site ID",
                    "Project Field → Project Name, Field Name",
                    "Project Owner → Project Name",
                    "Project Owner Name → Project Name",
                    "Site Count",
                    "Site Exists → Site Name",
                    "Site Exists by ID → Site ID",
                    "User Count",
                    "User Count by Pattern → Name Pattern",
                    "User Count by Role → Site Role",
                    "User Count by Site → Site ID",
                    "User Exists → User Name",
                    "User Exists on Site → User Name, Site ID",
                    "User Field → User Name, Field Name",
                    "User Site Role → User Name",
                    "View Count",
                    "View Exists → View Name",
                    "Workbook Count",
                    "Workbook Count by Site → Site ID",
                    "Workbook Exists → Workbook Name",
                    "Workbook Exists on Site → Workbook Name, Site ID",
                    "Workbook Field → Workbook Name, Field Name",
                    "Workbook Owner → Workbook Name",
                    "Workbook Owner Name → Workbook Name",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected result (number, string, or boolean)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.TEXT,
                label="Tolerance",
                description="Numeric tolerance for comparison (e.g., '0.01'). Leave empty for exact match.",
                required=False,
            ),
            # Entity-specific parameters
            TaskFieldSchema(
                field_id="site_id",
                field_type=TaskFieldType.TEXT,
                label="Site ID",
                description="Tableau site UUID",
                placeholder="a1b2c3d4-e5f6-4a5b-8c9d-0e1f2a3b4c5d",
                required=False,
            ),
            TaskFieldSchema(
                field_id="workbook_name",
                field_type=TaskFieldType.TEXT,
                label="Workbook Name",
                description="Workbook name (case-sensitive)",
                placeholder="virtual_GP_report",
                required=False,
            ),
            TaskFieldSchema(
                field_id="user_name",
                field_type=TaskFieldType.TEXT,
                label="User Name",
                description="User name (case-sensitive)",
                placeholder="Dr. Alice Diaz_CareConnect Telehealth Hub",
                required=False,
            ),
            TaskFieldSchema(
                field_id="site_role",
                field_type=TaskFieldType.TEXT,
                label="Site Role",
                description="Site role (Viewer, Explorer, Creator, SiteAdministratorExplorer, SiteAdministratorCreator)",
                placeholder="Viewer",
                required=False,
            ),
            TaskFieldSchema(
                field_id="name_pattern",
                field_type=TaskFieldType.TEXT,
                label="Name Pattern",
                description="Regex pattern for name matching",
                placeholder="Dr\\..*_.*",
                required=False,
            ),
            TaskFieldSchema(
                field_id="site_name",
                field_type=TaskFieldType.TEXT,
                label="Site Name",
                description="Site name (case-sensitive)",
                placeholder="Default",
                required=False,
            ),
            TaskFieldSchema(
                field_id="project_name",
                field_type=TaskFieldType.TEXT,
                label="Project Name",
                description="Project name (case-sensitive)",
                placeholder="Marketing",
                required=False,
            ),
            TaskFieldSchema(
                field_id="datasource_name",
                field_type=TaskFieldType.TEXT,
                label="Datasource Name",
                description="Datasource name (case-sensitive)",
                placeholder="Sales Data",
                required=False,
            ),
            TaskFieldSchema(
                field_id="view_name",
                field_type=TaskFieldType.TEXT,
                label="View Name",
                description="View/dashboard name (case-sensitive)",
                placeholder="Dashboard 1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="group_name",
                field_type=TaskFieldType.TEXT,
                label="Group Name",
                description="Group name (case-sensitive)",
                placeholder="Analysts",
                required=False,
            ),
            TaskFieldSchema(
                field_id="field_name",
                field_type=TaskFieldType.TEXT,
                label="Field Name",
                description="DB column name to retrieve (e.g., 'email', 'site_role', 'owner_id')",
                placeholder="site_role",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.TEXT,
                label="Field Checked",
                description="The field/metric that was verified",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected value provided",
            ),
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The actual value from Tableau state",
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.TEXT,
                label="Tolerance",
                description="The tolerance used for comparison",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.TEXT,
                label="Matches",
                description="Whether actual matches expected",
            ),
        ],
    ),
    # ========================================================================
    # LOOKER DOMAIN-SPECIFIC VERIFIERS
    # ========================================================================
    # Checks SQL query results against .apps_data/looker/*.db.
    EvalIds.LOOKER_FIELD_CHECK: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "tags",
        ],
        eval_id=EvalIds.LOOKER_FIELD_CHECK,
        eval_impl=looker_field_check_eval,
        helper_dependencies=[HelperIds.LOOKER_STATE],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'train_churn_rate should be 36.12%').

This verifier runs SQL queries against Looker's DuckDB database (offline mode).

HOW TO USE:
• Custom SQL → "SQL Query Result → SQL Query", SQL: "SELECT AVG(amount) FROM orders", Expected: "98.33"
• Row count → "Row Count with Condition → Table, Condition", Table: "orders", Condition: "churned = 1", Expected: "2887"
• Average → "Average → Table, Field", Table: "sensor_readings", Field: "uptime_pct", Expected: "91.12"

For Looks/Dashboards/Queries, use the LOOKER_CONTENT_CHECK verifier instead.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Reasoning (numerical)"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select the type of SQL check to perform on Looker data",
                required=True,
                options=[
                    "Average → Table Name, Field",
                    "Average with Condition → Table Name, Field, Condition",
                    "Field Value → Table Name, Field, Key Field, Key Value",
                    "Max → Table Name, Field",
                    "Min → Table Name, Field",
                    "Row Count → Table Name",
                    "Row Count with Condition → Table Name, Condition",
                    "SQL Query Result → SQL Query",
                    "SQL Query Result (Rounded) → SQL Query, Decimal Places",
                    "Sum → Table Name, Field",
                    "Sum with Condition → Table Name, Field, Condition",
                    "Table Exists → Table Name",
                    "Table Row Count → Table Name",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected result (number, string, or boolean)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.TEXT,
                label="Tolerance",
                description="Numeric tolerance for comparison (e.g., '0.01' for ±0.01). Leave empty for exact match.",
                required=False,
            ),
            # SQL parameters
            TaskFieldSchema(
                field_id="sql",
                field_type=TaskFieldType.TEXTAREA,
                label="SQL Query",
                description="SQL query returning a single value",
                placeholder="SELECT COUNT(*) FROM customer_transaction_data WHERE churned = 1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="decimal_places",
                field_type=TaskFieldType.TEXT,
                label="Decimal Places",
                description="Decimal places to round result",
                placeholder="2",
                required=False,
            ),
            # Table/field parameters
            TaskFieldSchema(
                field_id="database_alias",
                field_type=TaskFieldType.TEXT,
                label="Database Alias",
                description="Target database (leave empty to try all)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="table_name",
                field_type=TaskFieldType.TEXT,
                label="Table Name",
                description="Table to query",
                placeholder="customer_transaction_data",
                required=False,
            ),
            TaskFieldSchema(
                field_id="field",
                field_type=TaskFieldType.TEXT,
                label="Field",
                description="Column to aggregate or retrieve",
                placeholder="amount",
                required=False,
            ),
            TaskFieldSchema(
                field_id="condition",
                field_type=TaskFieldType.TEXT,
                label="Condition",
                description="WHERE clause (without 'WHERE' keyword)",
                placeholder="churned = 1 AND transaction_date < '2024-07-01'",
                required=False,
            ),
            # Key-value lookup parameters
            TaskFieldSchema(
                field_id="key_field",
                field_type=TaskFieldType.TEXT,
                label="Key Field",
                description="Column for key lookup",
                placeholder="sensor_id",
                required=False,
            ),
            TaskFieldSchema(
                field_id="key_value",
                field_type=TaskFieldType.TEXT,
                label="Key Value",
                description="Value to match in key_field",
                placeholder="SENSOR-012",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.TEXT,
                label="Field Checked",
                description="The check type that was performed",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected value provided",
            ),
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The actual value from SQL query",
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.TEXT,
                label="Tolerance",
                description="The tolerance used for comparison",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.TEXT,
                label="Matches",
                description="Whether actual matches expected (within tolerance)",
            ),
        ],
    ),
    EvalIds.LOOKER_CONTENT_CHECK: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "tags",
        ],
        eval_id=EvalIds.LOOKER_CONTENT_CHECK,
        eval_impl=looker_content_check_eval,
        helper_dependencies=[HelperIds.LOOKER_STATE],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'Agent should create a dashboard').

This verifier checks non-database Looker state: Looks, Dashboards, Queries.

HOW TO USE:
• Look exists → "Look Exists → Look ID", Look ID: "look_abc123", Expected: "true"
• Look title → "Look Title → Look ID", Look ID: "look_abc123", Expected: "Sales Analysis"
• Dashboard count → "Dashboard Count", Expected: "3"
• Dashboard title → "Dashboard Title → Dashboard ID", Dashboard ID: "dash_abc123", Expected: "Sales Dashboard"
• Dashboard tiles → "Dashboard Tile Count → Dashboard ID", Dashboard ID: "dash_abc123", Expected: "5"
• Query model → "Query Model → Query ID", Query ID: "2001", Expected: "sales"
• Query fields → "Query Fields → Query ID", Query ID: "2001", Expected: "orders.total,orders.date" (comma-separated)

For SQL/database checks, use the LOOKER_FIELD_CHECK verifier instead.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Reasoning (qualitative)"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select the type of content check to perform",
                required=True,
                options=[
                    "Dashboard Count",
                    "Dashboard Exists → Dashboard ID",
                    "Dashboard Description → Dashboard ID",
                    "Dashboard Tile Count → Dashboard ID",
                    "Dashboard Title → Dashboard ID",
                    "Look Count",
                    "Look Description → Look ID",
                    "Look Exists → Look ID",
                    "Look Query ID → Look ID",
                    "Look Title → Look ID",
                    "Query Count",
                    "Query Exists → Query ID",
                    "Query Fields → Query ID",
                    "Query Model → Query ID",
                    "Query View → Query ID",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected result (number, string, or boolean)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="look_id",
                field_type=TaskFieldType.TEXT,
                label="Look ID",
                description="ID of the Look to check",
                placeholder="look_abc123",
                required=False,
            ),
            TaskFieldSchema(
                field_id="dashboard_id",
                field_type=TaskFieldType.TEXT,
                label="Dashboard ID",
                description="ID of the Dashboard to check",
                placeholder="dash_abc123",
                required=False,
            ),
            TaskFieldSchema(
                field_id="query_id",
                field_type=TaskFieldType.TEXT,
                label="Query ID",
                description="ID of the Query to check",
                placeholder="2001",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.TEXT,
                label="Field Checked",
                description="The check type that was performed",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected value provided",
            ),
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The actual value from content state",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.TEXT,
                label="Matches",
                description="Whether actual matches expected",
            ),
        ],
    ),
    EvalIds.EIGHTFOLD_FIELD_CHECK: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "tags",
        ],
        eval_id=EvalIds.EIGHTFOLD_FIELD_CHECK,
        eval_impl=eightfold_field_check_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DBS],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'Eightfold shows 5 active profiles').

This verifier runs SQL queries against the Eightfold ATS database to check specific fields (counts, statuses, existence checks). Select from dropdown "What to Check" to choose the field.

Example: Check that profile count equals 10, or that profile "John Smith" exists.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select which field or metric to verify from the Eightfold database",
                required=True,
                options=[
                    # Alphabetically sorted for usability
                    "Active Application Count",
                    "Active Profile Count",
                    "Active User Count",
                    "Application Count",
                    "Application Count by Stage → Stage",
                    "Application Current Stage from History → Application ID",
                    "Application Exists → Profile ID, Position ID",
                    "Application Is Active → Application ID",
                    "Application Source → Application ID",
                    "Application Stage → Application ID",
                    "Application Stage History Count → Application ID",
                    "Applications for Position → Position ID",
                    "Applications for Profile → Profile ID",
                    "ATS Candidate Count",
                    "ATS Candidate Exists by External ID → External ID",
                    "ATS Candidate Profile Link → ATS Candidate ID",
                    "ATS Position Count",
                    "ATS Position Exists by External ID → External ID",
                    "ATS Position Position Link → ATS Position ID",
                    "Feedback Count for Application → Application ID",
                    "Feedback Count for Profile → Profile ID",
                    "Feedback Rating → Feedback ID",
                    "JIE Role Count",
                    "JIE Role Exists by Title → Title",
                    "JIE Role Title → JIE Role ID",
                    "Note Count for Application → Application ID",
                    "Note Count for Profile → Profile ID",
                    "Note Exists with Text → Search Text, Profile ID or Application ID",
                    "Open Position Count",
                    "Position Count",
                    "Position Count by Status → Status",
                    "Position Department → Position ID",
                    "Position Exists by Title → Title",
                    "Position Hiring Manager ID → Position ID",
                    "Position Recruiter ID → Position ID",
                    "Position Status → Position ID",
                    "Position Title → Position ID",
                    "Profile Company → Profile ID",
                    "Profile Count",
                    "Profile Count by Status → Status",
                    "Profile Email → Profile ID",
                    "Profile Exists by Email → Email",
                    "Profile Exists by Name → Name",
                    "Profile First Name → Profile ID",
                    "Profile Is Archived → Profile ID",
                    "Profile Last Name → Profile ID",
                    "Profile Status → Profile ID",
                    "Profile Title → Profile ID",
                    "Tag Count",
                    "Tag Count for Position → Position ID",
                    "Tag Count for Profile → Profile ID",
                    "Tag Exists → Entity Type, Entity ID, Tag Name",
                    "User Count",
                    "User Count by Persona → Persona",
                    "User Email → User ID",
                    "User Exists by Email → Email",
                    "User First Name → User ID",
                    "User Last Name → User ID",
                    "User Persona → User ID",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The value you expect to see (enter number for counts, true/false for existence checks, or exact text for string fields)",
                placeholder="10",
                required=True,
            ),
            # Parameter fields for different query types
            TaskFieldSchema(
                field_id="profile_id",
                field_type=TaskFieldType.TEXT,
                label="Profile ID",
                description="Profile ID for profile-specific queries.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="name",
                field_type=TaskFieldType.TEXT,
                label="Name",
                description="Name for fuzzy search. Used by: Profile Exists by Name.",
                placeholder="John Smith",
                required=False,
            ),
            TaskFieldSchema(
                field_id="email",
                field_type=TaskFieldType.TEXT,
                label="Email",
                description="Email address for lookups.",
                placeholder="john@example.com",
                required=False,
            ),
            TaskFieldSchema(
                field_id="status",
                field_type=TaskFieldType.SELECT,
                label="Status",
                description="Status filter.",
                options=["active", "archived", "open", "closed", "on-hold"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="position_id",
                field_type=TaskFieldType.TEXT,
                label="Position ID",
                description="Position ID for position-specific queries.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="title",
                field_type=TaskFieldType.TEXT,
                label="Title",
                description="Title for fuzzy search.",
                placeholder="Software Engineer",
                required=False,
            ),
            TaskFieldSchema(
                field_id="application_id",
                field_type=TaskFieldType.TEXT,
                label="Application ID",
                description="Application ID for application-specific queries.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="stage",
                field_type=TaskFieldType.SELECT,
                label="Stage",
                description="Application stage.",
                options=[
                    "Applied",
                    "Screen",
                    "Phone Screen",
                    "Interview",
                    "Final Interview",
                    "Offer",
                    "Hired",
                    "Rejected",
                    "Withdrawn",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="user_id",
                field_type=TaskFieldType.TEXT,
                label="User ID",
                description="User ID for user queries.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="persona",
                field_type=TaskFieldType.SELECT,
                label="Persona",
                description="User persona type.",
                options=["recruiter", "coordinator", "hiring_manager", "admin"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="entity_type",
                field_type=TaskFieldType.SELECT,
                label="Entity Type",
                description="Entity type for tag queries.",
                options=["profile", "position", "application"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="entity_id",
                field_type=TaskFieldType.TEXT,
                label="Entity ID",
                description="Entity ID for tag queries.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tag_name",
                field_type=TaskFieldType.TEXT,
                label="Tag Name",
                description="Tag name for tag queries.",
                placeholder="Senior",
                required=False,
            ),
            TaskFieldSchema(
                field_id="text",
                field_type=TaskFieldType.TEXT,
                label="Search Text",
                description="Text to search for in notes.",
                placeholder="great candidate",
                required=False,
            ),
            TaskFieldSchema(
                field_id="feedback_id",
                field_type=TaskFieldType.TEXT,
                label="Feedback ID",
                description="Feedback ID for feedback queries.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="external_id",
                field_type=TaskFieldType.TEXT,
                label="External ID",
                description="External ID for ATS queries.",
                placeholder="GH-12345",
                required=False,
            ),
            TaskFieldSchema(
                field_id="ats_candidate_id",
                field_type=TaskFieldType.TEXT,
                label="ATS Candidate ID",
                description="ATS Candidate ID for ATS candidate queries.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="ats_position_id",
                field_type=TaskFieldType.TEXT,
                label="ATS Position ID",
                description="ATS Position ID for ATS position queries.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="jie_role_id",
                field_type=TaskFieldType.TEXT,
                label="JIE Role ID",
                description="JIE Role ID for JIE role queries.",
                placeholder="1",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="field_checked",
                field_type=TaskFieldType.TEXT,
                label="Field Checked",
                description="Which field was verified",
            ),
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The actual value found",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected value",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.BOOLEAN,
                label="Matches",
                description="Whether actual matches expected",
            ),
        ],
    ),
    EvalIds.BAMBOOHR_FIELD_CHECK: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "criterion_type",
            "severity_level",
            "tags",
        ],
        eval_id=EvalIds.BAMBOOHR_FIELD_CHECK,
        eval_impl=bamboohr_field_check_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DBS],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'BambooHR shows 25 active employees').

This verifier runs SQL queries against the BambooHR database to check specific fields.
Select from "What to Check" dropdown, fill relevant parameter fields, enter expected value.

Example: Employee Count Active = 25, Time Off Request Status for request ID 1 = "approved".""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.SELECT,
                label="Criterion Type",
                description="Category of what this criterion evaluates",
                options=[
                    "Extraction",
                    "Reasoning",
                    "Process",
                    "Process/Extraction",
                    "Process/Reasoning",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="severity_level",
                field_type=TaskFieldType.SELECT,
                label="Severity Level",
                description="Importance level for scoring (Critical: 8-10, Major: 4-7, Minor: 1-3)",
                options=["Critical", "Major", "Minor"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (0-10)",
                min_value=0,
                max_value=10,
                required=False,
            ),
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select which field or metric to verify from the BambooHR database",
                required=True,
                options=[
                    "Audit Log Count",
                    "Audit Log Count by Action → Audit Action",
                    "Audit Log Count by Entity → Entity Type, Entity ID",
                    "Audit Log Count by Entity Type → Entity Type",
                    "Custom Report Count",
                    "Custom Report Exists → Report ID",
                    "Custom Report Exists by Title → Report Title",
                    "Custom Report Title → Report ID",
                    "Department Child Count → Department ID",
                    "Department Count",
                    "Department Count Active",
                    "Department Exists → Department ID",
                    "Department Exists by Name → Department Name (Lookup)",
                    "Department Has Parent → Department ID",
                    "Department Is Archived → Department ID",
                    "Department Name → Department ID",
                    "Emergency Contact Count",
                    "Emergency Contact Count by Employee → Employee ID",
                    "Emergency Contact Exists for Employee → Employee ID",
                    "Emergency Contact Primary Exists → Employee ID",
                    "Employee Count",
                    "Employee Count Active",
                    "Employee Count by Department → Department",
                    "Employee Count by Job Title → Job Title",
                    "Employee Count by Location → Location",
                    "Employee Count by Status → Employee Status",
                    "Employee Count Inactive",
                    "Employee Count Terminated",
                    "Employee Department → Employee ID",
                    "Employee Department by Name → First Name, Last Name",
                    "Employee Direct Reports Count → Employee ID",
                    "Employee Email → Employee ID",
                    "Employee Email by Name → First Name, Last Name",
                    "Employee Exists by Email → Work Email",
                    "Employee Exists by Employee Number → Employee Number",
                    "Employee Exists by ID → Employee ID",
                    "Employee Exists by Name → First Name, Last Name",
                    "Employee Has Supervisor → Employee ID",
                    "Employee Job Title → Employee ID",
                    "Employee Job Title by Name → First Name, Last Name",
                    "Employee Location → Employee ID",
                    "Employee Policy Active Assignment → Employee ID, Policy ID, As Of Date",
                    "Employee Policy Assignment Count",
                    "Employee Policy Assignment Count by Employee → Employee ID",
                    "Employee Policy Assignment Exists → Employee ID, Policy ID",
                    "Employee Salary → Employee ID",
                    "Employee Status → Employee ID",
                    "Employee Status by Name → First Name, Last Name",
                    "Employee Supervisor ID → Employee ID",
                    "List Field Option Count",
                    "List Field Option Count Active by Field → Field Name",
                    "List Field Option Count by Field → Field Name",
                    "List Field Option Exists → Field Name, Option Value",
                    "Time Off Balance Amount → Employee ID, Policy ID, Year",
                    "Time Off Balance Available → Employee ID, Policy ID, Year",
                    "Time Off Balance Count",
                    "Time Off Balance Exists → Employee ID, Policy ID, Year",
                    "Time Off Balance Scheduled → Employee ID, Policy ID, Year",
                    "Time Off Balance Used → Employee ID, Policy ID, Year",
                    "Time Off Policy Accrual Rate → Policy ID",
                    "Time Off Policy Accrual Type → Policy ID",
                    "Time Off Policy Carry Over → Policy ID",
                    "Time Off Policy Count",
                    "Time Off Policy Exists → Policy ID",
                    "Time Off Policy Exists by Name → Policy Name",
                    "Time Off Policy Max Balance → Policy ID",
                    "Time Off Policy Name → Policy ID",
                    "Time Off Request Amount → Time Off Request ID",
                    "Time Off Request by Date Range → Start Date, End Date",
                    "Time Off Request Count",
                    "Time Off Request Count Approved",
                    "Time Off Request Count by Employee → Employee ID",
                    "Time Off Request Count by Employee and Status → Employee ID, Request Status",
                    "Time Off Request Count by Status → Request Status",
                    "Time Off Request Count Denied",
                    "Time Off Request Count Pending",
                    "Time Off Request Exists → Time Off Request ID",
                    "Time Off Request Status → Time Off Request ID",
                    "Time Off Request Total Days by Employee → Employee ID",
                    "Time Off Request Total Days by Employee and Year → Employee ID, Year",
                    "Time Off Total Balance by Employee → Employee ID, Year",
                    "Time Off Total Used by Employee → Employee ID, Year",
                    "Time Off Type Count",
                    "Time Off Type Exists → Time Off Type ID",
                    "Time Off Type Exists by Name → Time Off Type Name",
                    "Time Off Type Is Paid → Time Off Type ID",
                    "Time Off Type Name → Time Off Type ID",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="Enter count for numeric fields, true/false for existence checks, or exact text for status/string fields",
                placeholder="25",
                required=True,
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.NUMBER,
                label="Tolerance",
                description="Acceptable variance for decimal amounts (default: 0.01)",
                default_value=0.01,
                required=False,
            ),
            TaskFieldSchema(
                field_id="employee_id",
                field_type=TaskFieldType.NUMBER,
                label="Employee ID",
                description="Employee ID (integer). Used by most employee-specific checks.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="first_name",
                field_type=TaskFieldType.TEXT,
                label="First Name",
                description="Employee first name (case-insensitive). Used by: Employee Exists by Name, Status/Department/Email by Name.",
                placeholder="John",
                required=False,
            ),
            TaskFieldSchema(
                field_id="last_name",
                field_type=TaskFieldType.TEXT,
                label="Last Name",
                description="Employee last name (case-insensitive). Used with First Name.",
                placeholder="Smith",
                required=False,
            ),
            TaskFieldSchema(
                field_id="work_email",
                field_type=TaskFieldType.TEXT,
                label="Work Email",
                description="Employee work email (case-insensitive). Used by: Employee Exists by Email.",
                placeholder="john.smith@company.com",
                required=False,
            ),
            TaskFieldSchema(
                field_id="employee_number",
                field_type=TaskFieldType.TEXT,
                label="Employee Number",
                description="Employee number/ID string. Used by: Employee Exists by Employee Number.",
                placeholder="EMP-001",
                required=False,
            ),
            TaskFieldSchema(
                field_id="status",
                field_type=TaskFieldType.SELECT,
                label="Employee Status",
                description="Employee status. Used by: Employee Count by Status.",
                options=["Active", "Inactive", "Terminated"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="department",
                field_type=TaskFieldType.TEXT,
                label="Department",
                description="Department name (case-insensitive). Used by: Employee Count by Department.",
                placeholder="Engineering",
                required=False,
            ),
            TaskFieldSchema(
                field_id="job_title",
                field_type=TaskFieldType.TEXT,
                label="Job Title",
                description="Job title (case-insensitive). Used by: Employee Count by Job Title.",
                placeholder="Software Engineer",
                required=False,
            ),
            TaskFieldSchema(
                field_id="location",
                field_type=TaskFieldType.TEXT,
                label="Location",
                description="Location (case-insensitive). Used by: Employee Count by Location.",
                placeholder="San Francisco",
                required=False,
            ),
            TaskFieldSchema(
                field_id="request_id",
                field_type=TaskFieldType.NUMBER,
                label="Time Off Request ID",
                description="Time-off request ID. Used by: Request Exists, Request Status, Request Amount.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="request_status",
                field_type=TaskFieldType.SELECT,
                label="Request Status",
                description="Time-off request status. Used by: Request Count by Status.",
                options=["requested", "approved", "denied", "canceled", "superseded"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="policy_id",
                field_type=TaskFieldType.NUMBER,
                label="Policy ID",
                description="Time-off policy ID. Used by balance and policy checks.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="policy_name",
                field_type=TaskFieldType.TEXT,
                label="Policy Name",
                description="Policy name (case-insensitive). Used by: Policy Exists by Name.",
                placeholder="Vacation",
                required=False,
            ),
            TaskFieldSchema(
                field_id="year",
                field_type=TaskFieldType.TEXT,
                label="Year",
                description="Year for balance checks (e.g., '2025'). Used by balance checks.",
                placeholder="2025",
                required=False,
            ),
            TaskFieldSchema(
                field_id="type_id",
                field_type=TaskFieldType.NUMBER,
                label="Time Off Type ID",
                description="Time-off type ID. Used by: Type Exists, Type Name, Type Is Paid.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="type_name",
                field_type=TaskFieldType.TEXT,
                label="Time Off Type Name",
                description="Time-off type name (case-insensitive). Used by: Type Exists by Name.",
                placeholder="Vacation",
                required=False,
            ),
            TaskFieldSchema(
                field_id="department_id",
                field_type=TaskFieldType.NUMBER,
                label="Department ID",
                description="Department ID. Used by department-specific checks.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="department_name",
                field_type=TaskFieldType.TEXT,
                label="Department Name (Lookup)",
                description="Department name for existence check (case-insensitive).",
                placeholder="Engineering",
                required=False,
            ),
            TaskFieldSchema(
                field_id="field_name",
                field_type=TaskFieldType.TEXT,
                label="Field Name",
                description="List field name (e.g., 'department', 'job_title', 'location'). Used by: List Field Option checks.",
                placeholder="department",
                required=False,
            ),
            TaskFieldSchema(
                field_id="option_value",
                field_type=TaskFieldType.TEXT,
                label="Option Value",
                description="List field option value. Used by: List Field Option Exists.",
                placeholder="Engineering",
                required=False,
            ),
            TaskFieldSchema(
                field_id="action",
                field_type=TaskFieldType.SELECT,
                label="Audit Action",
                description="Audit log action type.",
                options=["create", "update", "delete"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="entity_type",
                field_type=TaskFieldType.TEXT,
                label="Entity Type",
                description="Entity type for audit log (e.g., 'employee', 'time_off_request').",
                placeholder="employee",
                required=False,
            ),
            TaskFieldSchema(
                field_id="entity_id",
                field_type=TaskFieldType.NUMBER,
                label="Entity ID",
                description="Entity ID for audit log lookup.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="report_id",
                field_type=TaskFieldType.NUMBER,
                label="Report ID",
                description="Custom report ID.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="report_title",
                field_type=TaskFieldType.TEXT,
                label="Report Title",
                description="Custom report title (case-insensitive).",
                placeholder="Headcount Report",
                required=False,
            ),
            TaskFieldSchema(
                field_id="start_date",
                field_type=TaskFieldType.TEXT,
                label="Start Date",
                description="Start date (YYYY-MM-DD). Used by: Time Off Request by Date Range.",
                placeholder="2025-01-01",
                required=False,
            ),
            TaskFieldSchema(
                field_id="end_date",
                field_type=TaskFieldType.TEXT,
                label="End Date",
                description="End date (YYYY-MM-DD). Used by: Time Off Request by Date Range.",
                placeholder="2025-12-31",
                required=False,
            ),
            TaskFieldSchema(
                field_id="as_of_date",
                field_type=TaskFieldType.TEXT,
                label="As Of Date",
                description="Reference date for active checks (YYYY-MM-DD). Used by: Employee Policy Active Assignment.",
                placeholder="2025-01-01",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="field_checked",
                field_type=TaskFieldType.TEXT,
                label="Field Checked",
                description="Which field was verified",
            ),
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The actual value found",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected value",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.BOOLEAN,
                label="Matches",
                description="Whether actual matches expected",
            ),
        ],
    ),
    # Calendar domain-specific verifiers
    EvalIds.CALENDAR_FIELD_CHECK: EvalDefn(
        eval_id=EvalIds.CALENDAR_FIELD_CHECK,
        eval_impl=calendar_field_check_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DIFF],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="Check Type",
                description="Select which calendar check to perform",
                required=True,
                options=[
                    # --- Final State Checks ---
                    "Event Count",
                    "Event Duration",
                    "Event Exists",
                    "Event Exists on Date",
                    "Event Has Location",
                    "Event Is Recurring",
                    "Event Recurrence Days",
                    "Event Recurrence Pattern",
                    "Event Time Matches",
                    "No Conflicts",
                    "No Events on Date",
                    # --- Change Checks (compare initial vs final) ---
                    "Event Was Created",
                    "Event Was Deleted",
                    "No Events Deleted",
                    "No Events Modified",
                ],
            ),
            TaskFieldSchema(
                field_id="event_summary",
                field_type=TaskFieldType.TEXT,
                label="Event Summary",
                description="Event name to search for (case-insensitive partial match)",
                placeholder="Biology Study Group",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_date",
                field_type=TaskFieldType.TEXT,
                label="Date",
                description="Expected date (YYYY-MM-DD or MM/DD/YYYY)",
                placeholder="2025-03-15",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_time",
                field_type=TaskFieldType.TEXT,
                label="Time",
                description="Expected time (14:00, 2pm, or 2:00 PM)",
                placeholder="14:00",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="Count, location, duration (min), recurrence (WEEKLY), or days (MO,TU,WE)",
                placeholder="Room 101",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tolerance_minutes",
                field_type=TaskFieldType.NUMBER,
                label="Time Tolerance (min)",
                description="Acceptable time difference in minutes",
                default_value=5,
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="check",
                field_type=TaskFieldType.TEXT,
                label="Check Type",
                description="Which check was performed",
            ),
            TaskFieldSchema(
                field_id="passed",
                field_type=TaskFieldType.BOOLEAN,
                label="Passed",
                description="Whether the check passed",
            ),
            TaskFieldSchema(
                field_id="rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation of the result",
            ),
            TaskFieldSchema(
                field_id="event_count",
                field_type=TaskFieldType.NUMBER,
                label="Event Count",
                description="Total events in calendar",
            ),
        ],
    ),
    # ADP Payroll domain-specific verifiers
    EvalIds.ADP_FIELD_CHECK: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "criterion_type",
            "severity_level",
            "tags",
        ],
        eval_id=EvalIds.ADP_FIELD_CHECK,
        eval_impl=adp_field_check_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DBS],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'Q1 2025 payroll has 3 runs').

This verifier checks various ADP Payroll fields - payroll runs, aggregates, taxes, benefits, etc.

Select from "What to Check" dropdown, fill relevant filter fields, enter expected value.

Table Reference:
- payroll_runs: id, pay_group_id, period, status, employee_count
- payroll_aggregates: run_id, gross_wages, net_pay, regular_pay, overtime_pay, bonus_pay
- tax_aggregates: aggregate_id, tax_type, jurisdiction, employee_amount, employer_amount
- benefit_aggregates: aggregate_id, benefit_type, employee_amount, employer_amount
- deduction_aggregates: aggregate_id, deduction_type, amount
- journal_entries: id, run_id, posting_date, status, total_debits, total_credits
- journal_entry_lines: je_id, line_number, account_code, debit_amount, credit_amount
- employee_pay_profiles: employee_id, pay_type, annual_salary, hourly_rate, resident_state, work_states (JSON array)
- adjustments: employee_id, adjustment_type, amount, period, effective_period, status

Example: Check that payroll run has 50 employees → What to Check: "Payroll Run Employee Count", Run ID: "run_001", Expected: "50".""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.SELECT,
                label="Criterion Type",
                description="Category of what this criterion evaluates",
                options=[
                    "Extraction",
                    "Reasoning",
                    "Process",
                    "Process/Extraction",
                    "Process/Reasoning",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="severity_level",
                field_type=TaskFieldType.SELECT,
                label="Severity Level",
                description="Importance level for scoring (Critical: 8-10, Major: 4-7, Minor: 1-3)",
                options=["Critical", "Major", "Minor"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (0-10)",
                min_value=0,
                max_value=10,
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select field or value to verify. Arrow (→) indicates required fields.",
                required=True,
                options=[
                    "Adjustment Count by Employee → Employee ID",
                    "Adjustment Count by Employee and Period → Employee ID, Period",
                    "Adjustment Count by Period → Period",
                    "Adjustment Exists by Employee and Period → Employee ID, Period",
                    "Adjustment Sum by Employee → Employee ID",
                    "Adjustment Sum by Employee and Period → Employee ID, Period",
                    "Adjustment Sum by Period → Period",
                    "Aggregate Is Validated → Run ID",
                    "Aggregate Variance Amount → Run ID",
                    "Benefit by Type → Run ID, Benefit Type",
                    "Bonus Pay by Run → Run ID",
                    "Deduction by Type → Run ID, Deduction Type",
                    "Employee Annual Salary → Employee ID",
                    "Employee Count",
                    "Employee Count Active",
                    "Employee Count Active by Pay Group → Pay Group ID",
                    "Employee Count by Pay Group → Pay Group ID",
                    "Employee Count by Resident State → State",
                    "Employee Count by Work State → State",
                    "Employee Exists → Employee ID",
                    "Employee Resident State → Employee ID",
                    "Employee Tax by Type → Run ID, Tax Type",
                    "Employee Work States → Employee ID",
                    "Employee Works in State → Employee ID, State",
                    "Employer Tax by Type → Run ID, Tax Type",
                    "Form 940 Count",
                    "Form 940 Exists for Year → Year, Pay Group ID",
                    "Form 940 FUTA Tax → Year, Pay Group ID",
                    "Form 941 Balance Due → Quarter, Pay Group ID",
                    "Form 941 Count",
                    "Form 941 Exists for Quarter → Quarter, Pay Group ID",
                    "Form 941 Tax Liability → Quarter, Pay Group ID",
                    "Form 941 Total Wages → Quarter, Pay Group ID",
                    "Gross Wages by Run → Run ID",
                    "Journal Entry Count",
                    "Journal Entry Count by Run → Run ID",
                    "Journal Entry Exists → JE ID",
                    "Journal Entry Line Count → JE ID",
                    "Journal Entry Status → JE ID",
                    "Journal Entry Sum Credits from Lines → JE ID",
                    "Journal Entry Sum Debits from Lines → JE ID",
                    "Journal Entry Total Credits → JE ID",
                    "Journal Entry Total Debits → JE ID",
                    "Net Pay by Run → Run ID",
                    "Overtime Pay by Run → Run ID",
                    "Pay Group Count",
                    "Pay Group Count Active",
                    "Pay Group Exists → Pay Group ID",
                    "Pay Group Frequency → Pay Group ID",
                    "Pay Group Name → Pay Group ID",
                    "Payroll Run by Period → Period",
                    "Payroll Run by Period and Pay Group → Period, Pay Group ID",
                    "Payroll Run Count",
                    "Payroll Run Count by Pay Group → Pay Group ID",
                    "Payroll Run Count by Status → Status",
                    "Payroll Run Employee Count → Run ID",
                    "Payroll Run Exists → Run ID",
                    "Payroll Run Status → Run ID",
                    "Reconciliation Check Count → Run ID",
                    "Reconciliation Count",
                    "Reconciliation Exists for Run → Run ID",
                    "Reconciliation Failed Count → Run ID",
                    "Reconciliation Passed Count → Run ID",
                    "Reconciliation Status → Run ID",
                    "Reconciliation Total Variance → Run ID",
                    "Regular Pay by Run → Run ID",
                    "Tax by Type and Jurisdiction → Run ID, Tax Type, Jurisdiction",
                    "Timesheet Count",
                    "Timesheet Count by Date Range → Start Date, End Date",
                    "Timesheet Count by Employee → Employee ID",
                    "Timesheet Total Hours by Date Range → Start Date, End Date",
                    "Timesheet Total Hours by Employee → Employee ID",
                    "Total Annual Salary",
                    "Total Employee Benefits by Run → Run ID",
                    "Total Employee Taxes by Run → Run ID",
                    "Total Employer Benefits by Run → Run ID",
                    "Total Employer Taxes by Run → Run ID",
                    "Total Gross Wages All Runs",
                    "Total Net Pay All Runs",
                    "Total Other Deductions by Run → Run ID",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected result (number, string, or boolean)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.TEXT,
                label="Tolerance",
                description="Tolerance for decimal comparison (default: 0.01)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="run_id",
                field_type=TaskFieldType.TEXT,
                label="Run ID",
                description="Payroll Run ID",
                placeholder="run_001",
                required=False,
            ),
            TaskFieldSchema(
                field_id="pay_group_id",
                field_type=TaskFieldType.TEXT,
                label="Pay Group ID",
                description="Pay Group ID",
                placeholder="pg_001",
                required=False,
            ),
            TaskFieldSchema(
                field_id="employee_id",
                field_type=TaskFieldType.TEXT,
                label="Employee ID",
                description="Employee ID",
                placeholder="emp_001",
                required=False,
            ),
            TaskFieldSchema(
                field_id="state",
                field_type=TaskFieldType.TEXT,
                label="State",
                description="2-letter US state code (e.g., CA, NY)",
                placeholder="CA",
                required=False,
            ),
            TaskFieldSchema(
                field_id="status",
                field_type=TaskFieldType.SELECT,
                label="Status",
                description="Status filter",
                required=False,
                options=[
                    "draft",
                    "pending_approval",
                    "approved",
                    "processing",
                    "completed",
                    "posted",
                    "archived",
                    "cancelled",
                ],
            ),
            TaskFieldSchema(
                field_id="period",
                field_type=TaskFieldType.TEXT,
                label="Period",
                description="Payroll period (e.g., 2025-01-BW2)",
                placeholder="2025-01-BW2",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tax_type",
                field_type=TaskFieldType.SELECT,
                label="Tax Type",
                description="Type of tax",
                required=False,
                options=["federal", "state", "fica", "futa", "suta"],
            ),
            TaskFieldSchema(
                field_id="jurisdiction",
                field_type=TaskFieldType.TEXT,
                label="Jurisdiction",
                description="Tax jurisdiction (e.g., CA, NY)",
                placeholder="CA",
                required=False,
            ),
            TaskFieldSchema(
                field_id="benefit_type",
                field_type=TaskFieldType.SELECT,
                label="Benefit Type",
                description="Type of benefit",
                required=False,
                options=["health", "dental", "vision", "401k", "hsa", "fsa"],
            ),
            TaskFieldSchema(
                field_id="deduction_type",
                field_type=TaskFieldType.SELECT,
                label="Deduction Type",
                description="Type of deduction",
                required=False,
                options=["garnishment", "union_dues", "charitable", "other"],
            ),
            TaskFieldSchema(
                field_id="je_id",
                field_type=TaskFieldType.TEXT,
                label="Journal Entry ID",
                description="Journal Entry ID",
                placeholder="je_001",
                required=False,
            ),
            TaskFieldSchema(
                field_id="quarter",
                field_type=TaskFieldType.TEXT,
                label="Quarter",
                description="Quarter for Form 941 (e.g., 2025-Q1)",
                placeholder="2025-Q1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="year",
                field_type=TaskFieldType.TEXT,
                label="Year",
                description="Year for Form 940",
                placeholder="2025",
                required=False,
            ),
            TaskFieldSchema(
                field_id="start_date",
                field_type=TaskFieldType.TEXT,
                label="Start Date",
                description="Start date for range queries (YYYY-MM-DD)",
                placeholder="2025-01-01",
                required=False,
            ),
            TaskFieldSchema(
                field_id="end_date",
                field_type=TaskFieldType.TEXT,
                label="End Date",
                description="End date for range queries (YYYY-MM-DD)",
                placeholder="2025-01-31",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="field_checked",
                field_type=TaskFieldType.TEXT,
                label="Field Checked",
                description="The check type that was performed",
            ),
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The actual value from database",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected value provided",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.BOOLEAN,
                label="Matches",
                description="Whether actual matches expected",
            ),
        ],
    ),
    EvalIds.ADP_CALCULATION: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "criterion_type",
            "severity_level",
            "tags",
        ],
        eval_id=EvalIds.ADP_CALCULATION,
        eval_impl=adp_calculation_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DBS],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'Total labor cost for run_001 is $125,000').

This verifier performs calculations on ADP Payroll data - gross to net, tax totals, labor costs, period variances.

CALCULATIONS:
- Gross to Net Validation: gross - taxes - benefits - deductions = net
- Tax Totals: Sum of employee/employer taxes
- Total Labor Cost: gross + employer_taxes + employer_benefits
- Period Variance: Compare values between payroll runs

Example: Verify that total labor cost for run_001 is $125,000 with tolerance $10.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Reasoning (numerical)"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.SELECT,
                label="Criterion Type",
                description="Category of what this criterion evaluates",
                options=[
                    "Extraction",
                    "Reasoning",
                    "Process",
                    "Process/Extraction",
                    "Process/Reasoning",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="severity_level",
                field_type=TaskFieldType.SELECT,
                label="Severity Level",
                description="Importance level for scoring (Critical: 8-10, Major: 4-7, Minor: 1-3)",
                options=["Critical", "Major", "Minor"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (0-10)",
                min_value=0,
                max_value=10,
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="""Step-by-step calculation methodology.
Example: "1) Get gross_wages from payroll_aggregates: $100,000
2) Sum employer taxes from tax_aggregates: $15,000
3) Sum employer benefits from benefit_aggregates: $10,000
4) Total labor cost = $100,000 + $15,000 + $10,000 = $125,000" """,
                required=False,
            ),
            TaskFieldSchema(
                field_id="calculation_type",
                field_type=TaskFieldType.SELECT,
                label="Calculation Type",
                description="Select the calculation to perform. All require Run ID. Arrow (→) indicates additional required fields.",
                required=True,
                options=[
                    "Gross to Net Validation → Run ID",
                    "Net Pay Calculated → Run ID",
                    "Overtime Percentage → Run ID",
                    "Period Gross Wages Variance → Run ID, Compare Run ID",
                    "Period Net Pay Variance → Run ID, Compare Run ID",
                    "Tax Rate Effective → Run ID",
                    "Total Benefits Combined → Run ID",
                    "Total Employee Taxes → Run ID",
                    "Total Employer Taxes → Run ID",
                    "Total Labor Cost → Run ID",
                    "Total Taxes Combined → Run ID",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="Expected calculation result",
                required=True,
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.TEXT,
                label="Tolerance",
                description="Tolerance for comparison (default: 0.01)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="run_id",
                field_type=TaskFieldType.TEXT,
                label="Run ID",
                description="Payroll Run ID",
                placeholder="run_001",
                required=False,
            ),
            TaskFieldSchema(
                field_id="compare_run_id",
                field_type=TaskFieldType.TEXT,
                label="Compare Run ID",
                description="Run ID to compare against (for variance calculations)",
                placeholder="run_002",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="calculation_type",
                field_type=TaskFieldType.TEXT,
                label="Calculation Type",
                description="The calculation performed",
            ),
            TaskFieldSchema(
                field_id="result",
                field_type=TaskFieldType.TEXT,
                label="Result",
                description="The calculated result",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected value provided",
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.TEXT,
                label="Tolerance",
                description="Tolerance used for comparison",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.BOOLEAN,
                label="Matches",
                description="Whether within tolerance",
            ),
        ],
    ),
    EvalIds.ADP_JOURNAL_ENTRY: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "criterion_type",
            "severity_level",
            "tags",
        ],
        eval_id=EvalIds.ADP_JOURNAL_ENTRY,
        eval_impl=adp_journal_entry_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DBS],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'Journal entry je_001 is balanced').

This verifier validates journal entries - balance checks and line item verification.

CHECKS:
- Balance Check: Verify total_debits = total_credits (from header)
- Lines Balance Check: Verify sum(debit_amount) = sum(credit_amount) from lines
- Line Item Checks: Verify specific lines exist with correct amounts

Example: Check that journal entry je_001 is balanced (debits = credits).""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Reasoning (numerical)"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.SELECT,
                label="Criterion Type",
                description="Category of what this criterion evaluates",
                options=[
                    "Extraction",
                    "Reasoning",
                    "Process",
                    "Process/Extraction",
                    "Process/Reasoning",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="severity_level",
                field_type=TaskFieldType.SELECT,
                label="Severity Level",
                description="Importance level for scoring (Critical: 8-10, Major: 4-7, Minor: 1-3)",
                options=["Critical", "Major", "Minor"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (0-10)",
                min_value=0,
                max_value=10,
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the check",
                required=False,
            ),
            TaskFieldSchema(
                field_id="check_type",
                field_type=TaskFieldType.SELECT,
                label="Check Type",
                description="Select the check to perform. Arrow (→) indicates additional required fields beyond JE ID.",
                required=True,
                options=[
                    "Account Total Credits → Account Code",
                    "Account Total Debits → Account Code",
                    "Balance Check",
                    "Cost Center Total Credits → Cost Center",
                    "Cost Center Total Debits → Cost Center",
                    "Department Total Credits → Department",
                    "Department Total Debits → Department",
                    "Line Count",
                    "Line Credit Amount → Account Code",
                    "Line Debit Amount → Account Code",
                    "Line Exists → Account Code",
                    "Lines Balance Check",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="Expected result (not required for balance checks)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.TEXT,
                label="Tolerance",
                description="Tolerance for comparison (default: 0.01)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="je_id",
                field_type=TaskFieldType.TEXT,
                label="Journal Entry ID",
                description="Journal Entry ID to check",
                placeholder="je_001",
                required=True,
            ),
            TaskFieldSchema(
                field_id="account_code",
                field_type=TaskFieldType.TEXT,
                label="Account Code",
                description="Account code for line item checks",
                placeholder="5100",
                required=False,
            ),
            TaskFieldSchema(
                field_id="department",
                field_type=TaskFieldType.TEXT,
                label="Department",
                description="Department for filtering",
                placeholder="Engineering",
                required=False,
            ),
            TaskFieldSchema(
                field_id="cost_center",
                field_type=TaskFieldType.TEXT,
                label="Cost Center",
                description="Cost center for filtering",
                placeholder="CC-100",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="check_type",
                field_type=TaskFieldType.TEXT,
                label="Check Type",
                description="The check performed",
            ),
            TaskFieldSchema(
                field_id="je_id",
                field_type=TaskFieldType.TEXT,
                label="Journal Entry ID",
                description="The journal entry checked",
            ),
            TaskFieldSchema(
                field_id="total_debits",
                field_type=TaskFieldType.TEXT,
                label="Total Debits",
                description="Total debit amount",
            ),
            TaskFieldSchema(
                field_id="total_credits",
                field_type=TaskFieldType.TEXT,
                label="Total Credits",
                description="Total credit amount",
            ),
            TaskFieldSchema(
                field_id="variance",
                field_type=TaskFieldType.TEXT,
                label="Variance",
                description="Difference between debits and credits",
            ),
            TaskFieldSchema(
                field_id="balanced",
                field_type=TaskFieldType.BOOLEAN,
                label="Balanced",
                description="Whether the entry is balanced",
            ),
        ],
    ),
    EvalIds.SAP_ONBOARDING_FIELD_CHECK: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "criterion_type",
            "severity_level",
            "tags",
        ],
        eval_id=EvalIds.SAP_ONBOARDING_FIELD_CHECK,
        eval_impl=sap_onboarding_field_check_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DBS],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'SAP Onboarding shows 5 open onboarding processes').

This verifier runs SQL queries against the SAP Onboarding database to check specific fields (counts, statuses, existence checks). Select from dropdown "What to Check" to choose the field.

Example: Check that onboarding process count equals 10, or that onboardee "john.doe@example.com" exists.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Editing an existing file",
                    "Editing an existing file - make no unrequested changes",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.SELECT,
                label="Criterion Type",
                description="Category of what this criterion evaluates",
                options=[
                    "Extraction",
                    "Reasoning",
                    "Process",
                    "Process/Extraction",
                    "Process/Reasoning",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="severity_level",
                field_type=TaskFieldType.SELECT,
                label="Severity Level",
                description="Importance level for scoring (Critical: 8-10, Major: 4-7, Minor: 1-3)",
                options=["Critical", "Major", "Minor"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (0-10)",
                min_value=0,
                max_value=10,
                required=False,
            ),
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select which field or metric to verify from the SAP Onboarding database",
                required=True,
                options=[
                    # Alphabetically sorted for usability
                    "Active User Count",
                    "Completed Onboarding Process Count",
                    "Equipment Activity Count",
                    "Equipment Activity Count by Status → Status",
                    "Equipment Activity Count by Step → Step ID, Process ID",
                    "Equipment Activity Exists → Activity ID",
                    "Equipment Activity External Name → Activity ID",
                    "Equipment Activity Optional → Activity ID",
                    "Equipment Activity Status → Activity ID",
                    "Goal Activity Count",
                    "Goal Activity Count by Status → Status",
                    "Goal Activity Count by Step → Step ID, Process ID",
                    "Goal Activity Exists → Activity ID",
                    "Goal Activity External Name → Activity ID",
                    "Goal Activity Goals Transfer Status → Activity ID",
                    "Goal Activity Optional → Activity ID",
                    "Goal Activity Status → Activity ID",
                    "Goal Activity Status Set Manually → Activity ID",
                    "Meeting Activity Count",
                    "Meeting Activity Count by Status → Status",
                    "Meeting Activity Count by Step → Step ID, Process ID",
                    "Meeting Activity Exists → Activity ID",
                    "Meeting Activity External Name → Activity ID",
                    "Meeting Activity Optional → Activity ID",
                    "Meeting Activity Status → Activity ID",
                    "NHA Step Count",
                    "NHA Step Count by Process → Process ID",
                    "NHA Step Count by Status → Status",
                    "NHA Step Exists → Step ID",
                    "NHA Step External Name → Step ID",
                    "NHA Step Status → Step ID",
                    "Onboardee Application ID → Onboardee ID",
                    "Onboardee Count",
                    "Onboardee Count by Process → Process ID",
                    "Onboardee Email → Onboardee ID",
                    "Onboardee Exists by Application ID → Application ID",
                    "Onboardee Exists by Email → Email",
                    "Onboardee Exists by User ID → Onboardee User ID",
                    "Onboardee Exists by Username → Username",
                    "Onboardee Hire Type → Onboardee ID",
                    "Onboardee Onboarding Process ID → Onboardee ID",
                    "Onboardee User ID → Onboardee ID",
                    "Onboarding Process Candidate Info → Process ID",
                    "Onboarding Process Config → Process ID",
                    "Onboarding Process Count",
                    "Onboarding Process Count by Status → Status",
                    "Onboarding Process Exists → Process ID",
                    "Onboarding Process External Name → Process ID",
                    "Onboarding Process Hiring Manager → Process ID",
                    "Onboarding Process Status → Process ID",
                    "Open Onboarding Process Count",
                    "User Count",
                    "User Disabled Status → User ID",
                    "User Email → User ID",
                    "User Exists by Email → Email",
                    "User Exists by Username → Username",
                    "User First Name → User ID",
                    "User Last Name → User ID",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The value you expect to see (enter number for counts, true/false for existence checks, or exact text for string fields)",
                placeholder="10",
                required=True,
            ),
            # Parameter fields for different query types
            TaskFieldSchema(
                field_id="user_id",
                field_type=TaskFieldType.TEXT,
                label="User ID",
                description="User ID for user-specific queries. Used by: User First Name, User Last Name, User Email, User Disabled Status.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="user_name",
                field_type=TaskFieldType.TEXT,
                label="Username",
                description="Username for user/onboardee queries. Used by: User Exists by Username, Onboardee Exists by Username.",
                placeholder="john.doe",
                required=False,
            ),
            TaskFieldSchema(
                field_id="email",
                field_type=TaskFieldType.TEXT,
                label="Email",
                description="Email address for lookups. Used by: User Exists by Email, Onboardee Exists by Email.",
                placeholder="john@example.com",
                required=False,
            ),
            TaskFieldSchema(
                field_id="process_id",
                field_type=TaskFieldType.TEXT,
                label="Onboarding Process ID",
                description="Onboarding process ID for process-specific queries. Used by: Onboarding Process Exists, Onboarding Process Status, Onboarding Process External Name, Onboarding Process Candidate Info, Onboarding Process Hiring Manager, Onboarding Process Config, NHA Step Count by Process, Onboardee Count by Process.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="status",
                field_type=TaskFieldType.SELECT,
                label="Status",
                description="Status filter. Used by: Onboarding Process Count by Status, NHA Step Count by Status, Meeting Activity Count by Status, Equipment Activity Count by Status, Goal Activity Count by Status.",
                options=["OPEN", "COMPLETED", "CANCELLED"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="step_id",
                field_type=TaskFieldType.TEXT,
                label="NHA Step ID",
                description="NHA step ID for step-specific queries. Used by: NHA Step Exists, NHA Step Status, NHA Step External Name, Meeting Activity Count by Step, Equipment Activity Count by Step, Goal Activity Count by Step.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="activity_id",
                field_type=TaskFieldType.TEXT,
                label="Activity ID",
                description="Activity ID for activity-specific queries. Used by: Meeting Activity Exists, Meeting Activity Status, Meeting Activity Optional, Meeting Activity External Name, Equipment Activity Exists, Equipment Activity Status, Equipment Activity Optional, Equipment Activity External Name, Goal Activity Exists, Goal Activity Status, Goal Activity Optional, Goal Activity Goals Transfer Status, Goal Activity Status Set Manually, Goal Activity External Name.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="user_id_onboardee",
                field_type=TaskFieldType.TEXT,
                label="Onboardee User ID",
                description="Onboardee user ID for onboardee queries. Used by: Onboardee Exists by User ID.",
                placeholder="user_123",
                required=False,
            ),
            TaskFieldSchema(
                field_id="application_id",
                field_type=TaskFieldType.TEXT,
                label="Application ID",
                description="Application ID for onboardee queries. Used by: Onboardee Exists by Application ID.",
                placeholder="app_456",
                required=False,
            ),
            TaskFieldSchema(
                field_id="onboardee_id",
                field_type=TaskFieldType.TEXT,
                label="Onboardee ID",
                description="Onboardee ID for onboardee-specific queries. Used by: Onboardee Email, Onboardee User ID, Onboardee Application ID, Onboardee Hire Type, Onboardee Onboarding Process ID.",
                placeholder="1",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="field_checked",
                field_type=TaskFieldType.TEXT,
                label="Field Checked",
                description="Which field was verified",
            ),
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The actual value found",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected value",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.BOOLEAN,
                label="Matches",
                description="Whether actual matches expected",
            ),
        ],
    ),
    EvalIds.SAP_RECRUITING_FIELD_CHECK: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "criterion_type",
            "severity_level",
            "tags",
        ],
        eval_id=EvalIds.SAP_RECRUITING_FIELD_CHECK,
        eval_impl=sap_recruiting_field_check_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DBS],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="""What this verifier checks (e.g., 'SAP Recruiting shows 5 open job requisitions').

This verifier runs SQL queries against the SAP Recruiting database to check specific fields (counts, statuses, existence checks). Select from dropdown "What to Check" to choose the field.

Example: Check that job requisition count equals 10, or that application for candidate "john.doe@example.com" exists.""",
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Editing an existing file",
                    "Editing an existing file - make no unrequested changes",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.SELECT,
                label="Criterion Type",
                description="Category of what this criterion evaluates",
                options=[
                    "Extraction",
                    "Reasoning",
                    "Process",
                    "Process/Extraction",
                    "Process/Reasoning",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="severity_level",
                field_type=TaskFieldType.SELECT,
                label="Severity Level",
                description="Importance level for scoring (Critical: 8-10, Major: 4-7, Minor: 1-3)",
                options=["Critical", "Major", "Minor"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (0-10)",
                min_value=0,
                max_value=10,
                required=False,
            ),
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select which field or metric to verify from the SAP Recruiting database",
                required=True,
                options=[
                    # User checks
                    "User Count",
                    "Active User Count",
                    "User Exists by Username",
                    "User Exists by Email",
                    "User First Name",
                    "User Last Name",
                    "User Email",
                    "User Disabled Status",
                    # Job Requisition checks
                    "Job Requisition Count",
                    "Job Requisition Count by Status",
                    "Open Job Requisition Count",
                    "Closed Job Requisition Count",
                    "Draft Job Requisition Count",
                    "Job Requisition Exists",
                    "Job Requisition Exists by GUID",
                    "Job Requisition Status",
                    "Job Requisition Custom Status",
                    "Job Requisition Title",
                    "Job Requisition External Title",
                    "Job Requisition Department",
                    "Job Requisition Location",
                    "Job Requisition Number of Openings",
                    "Job Requisition Openings Filled",
                    "Job Requisition Salary Min",
                    "Job Requisition Salary Max",
                    "Job Requisition Salary Base",
                    "Job Requisition Currency",
                    "Job Requisition Recruiter ID",
                    "Job Requisition Hiring Manager ID",
                    "Job Requisition Coordinator ID",
                    "Job Requisition Job Code",
                    "Job Requisition Template ID",
                    "Job Requisition Is Draft",
                    "Job Requisition Is Deleted",
                    "Job Requisition Count by Recruiter",
                    "Job Requisition Count by Hiring Manager",
                    "Job Requisition Count by Department",
                    "Job Requisition Count by Location",
                    # Job Posting checks
                    "Job Posting Count",
                    "Job Posting Count by Requisition",
                    "Job Posting Exists",
                    "Job Posting Exists by Board",
                    "Job Posting Status",
                    "Job Posting Board Name",
                    "Internal Posting Exists",
                    "External Posting Exists",
                    "Agency Posting Exists",
                    # Job Operator checks
                    "Job Operator Count",
                    "Job Operator Count by Requisition",
                    "Job Operator Count by Role",
                    "Job Operator Exists",
                    "Job Operator Role",
                    "Job Has Primary Recruiter",
                    "Job Has Primary Hiring Manager",
                    # Screening Question checks
                    "Screening Question Count",
                    "Screening Question Count by Requisition",
                    "Screening Question Exists",
                    "Screening Question Name",
                    "Screening Question Type",
                    "Screening Question Is Required",
                    "Required Screening Question Count",
                    # Application checks
                    "Application Count",
                    "Application Count by Requisition",
                    "Application Count by Status",
                    "Open Application Count",
                    "Disqualified Application Count",
                    "Application Exists",
                    "Application Exists by Candidate",
                    "Application Status",
                    "Application Candidate First Name",
                    "Application Candidate Last Name",
                    "Application Candidate Email",
                    "Application Source",
                    "Application Count by Source",
                    "Application Count by Candidate",
                    # Status Audit checks
                    "Status Audit Count",
                    "Status Audit Count by Application",
                    "Application Latest Status Change",
                    # Question Response checks
                    "Question Response Count",
                    "Question Response Count by Application",
                    "Question Response Answer",
                    # Offer Letter checks
                    "Offer Letter Count",
                    "Offer Letter Count by Status",
                    "Offer Letter Exists",
                    "Offer Letter Exists by Application",
                    "Offer Letter Status",
                    "Offer Letter Job Title",
                    "Offer Letter Salary Rate",
                    "Offer Letter Currency",
                    "Offer Letter Target Bonus Percent",
                    "Offer Letter Target Bonus Amount",
                    "Offer Letter Stock Option",
                    "Offer Letter Send Mode",
                    "Offer Letter Start Date",
                    "Accepted Offer Letter Count",
                    "Declined Offer Letter Count",
                    "Pending Approval Offer Letter Count",
                    # Job Locale checks
                    "Job Locale Count",
                    "Job Locale Count by Requisition",
                    "Job Locale Title",
                    "Job Locale Description",
                    "Job Has Locale",
                    # Job Position checks
                    "Job Position Count",
                    "Job Position Count by Requisition",
                    "Job Has Primary Position",
                    "Job Position Title",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The value you expect to see (enter number for counts, true/false for existence checks, or exact text for string fields)",
                placeholder="10",
                required=True,
            ),
            # Parameter fields for different query types
            TaskFieldSchema(
                field_id="user_id",
                field_type=TaskFieldType.TEXT,
                label="User ID",
                description="User ID for user-specific queries. Used by: User First Name, User Last Name, User Email, User Disabled Status.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="user_name",
                field_type=TaskFieldType.TEXT,
                label="Username",
                description="Username for user queries. Used by: User Exists by Username.",
                placeholder="john.doe",
                required=False,
            ),
            TaskFieldSchema(
                field_id="email",
                field_type=TaskFieldType.TEXT,
                label="Email",
                description="Email address for lookups. Used by: User Exists by Email.",
                placeholder="john@example.com",
                required=False,
            ),
            TaskFieldSchema(
                field_id="job_req_id",
                field_type=TaskFieldType.TEXT,
                label="Job Requisition ID",
                description="Job requisition ID for job-specific queries. Used by: Job Requisition Exists, Job Requisition Status, Job Requisition Title, and many other job requisition queries.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="job_req_guid",
                field_type=TaskFieldType.TEXT,
                label="Job Requisition GUID",
                description="Job requisition GUID for lookup. Used by: Job Requisition Exists by GUID.",
                placeholder="abc-123-def",
                required=False,
            ),
            TaskFieldSchema(
                field_id="status",
                field_type=TaskFieldType.SELECT,
                label="Status",
                description="Status filter. Used by: Job Requisition Count by Status (0=Draft, 1=Open, 2=Closed), Application Count by Status, Offer Letter Count by Status.",
                options=[
                    "0",
                    "1",
                    "2",
                    "open",
                    "disqualified",
                    "closed",
                    "withdraw",
                    "saved",
                    "non-applied",
                    "draft application",
                    "draft",
                    "pending_approval",
                    "approved",
                    "rejected",
                    "sent",
                    "accepted",
                    "declined",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="recruiter_id",
                field_type=TaskFieldType.TEXT,
                label="Recruiter ID",
                description="Recruiter user ID. Used by: Job Requisition Count by Recruiter.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="hiring_manager_id",
                field_type=TaskFieldType.TEXT,
                label="Hiring Manager ID",
                description="Hiring manager user ID. Used by: Job Requisition Count by Hiring Manager.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="department",
                field_type=TaskFieldType.TEXT,
                label="Department",
                description="Department name. Used by: Job Requisition Count by Department.",
                placeholder="Engineering",
                required=False,
            ),
            TaskFieldSchema(
                field_id="location",
                field_type=TaskFieldType.TEXT,
                label="Location",
                description="Location name. Used by: Job Requisition Count by Location.",
                placeholder="San Francisco",
                required=False,
            ),
            TaskFieldSchema(
                field_id="job_posting_id",
                field_type=TaskFieldType.TEXT,
                label="Job Posting ID",
                description="Job posting ID for posting-specific queries. Used by: Job Posting Exists, Job Posting Status, Job Posting Board Name.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="board_id",
                field_type=TaskFieldType.SELECT,
                label="Board ID",
                description="Job board identifier. Used by: Job Posting Exists by Board.",
                options=[
                    "_internal",
                    "_external",
                    "_private_internal",
                    "_private_external",
                    "_agency",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="role",
                field_type=TaskFieldType.SELECT,
                label="Operator Role",
                description="Role for operator queries. Used by: Job Operator Count by Role, Job Operator Role.",
                options=[
                    "recruiter",
                    "hiring_manager",
                    "coordinator",
                    "sourcer",
                    "second_recruiter",
                    "vp_of_staffing",
                    "approver",
                    "originator",
                    "current_owner",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="question_id",
                field_type=TaskFieldType.TEXT,
                label="Screening Question ID",
                description="Screening question ID. Used by: Screening Question Exists, Screening Question Name, Screening Question Type, Screening Question Is Required.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="application_id",
                field_type=TaskFieldType.TEXT,
                label="Application ID",
                description="Job application ID for application-specific queries. Used by: Application Exists, Application Status, Application Candidate First Name, etc.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="candidate_id",
                field_type=TaskFieldType.TEXT,
                label="Candidate ID",
                description="Candidate ID for candidate-specific queries. Used by: Application Exists by Candidate, Application Count by Candidate.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="source",
                field_type=TaskFieldType.TEXT,
                label="Application Source",
                description="Application source. Used by: Application Count by Source.",
                placeholder="LinkedIn",
                required=False,
            ),
            TaskFieldSchema(
                field_id="question_order",
                field_type=TaskFieldType.TEXT,
                label="Question Order",
                description="Question order number (0-indexed). Used by: Question Response Answer.",
                placeholder="0",
                required=False,
            ),
            TaskFieldSchema(
                field_id="offer_letter_id",
                field_type=TaskFieldType.TEXT,
                label="Offer Letter ID",
                description="Offer letter ID for offer-specific queries. Used by: Offer Letter Exists, Offer Letter Status, Offer Letter Job Title, etc.",
                placeholder="1",
                required=False,
            ),
            TaskFieldSchema(
                field_id="locale",
                field_type=TaskFieldType.TEXT,
                label="Locale",
                description="Locale code for multi-language queries. Used by: Job Locale Title, Job Locale Description, Job Has Locale.",
                placeholder="en_US",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.TEXT,
                label="Tolerance",
                description="Tolerance for decimal comparisons (e.g., salary comparisons). Default: 0.01",
                placeholder="0.01",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="field_checked",
                field_type=TaskFieldType.TEXT,
                label="Field Checked",
                description="Which field was verified",
            ),
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The actual value found",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected value",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.BOOLEAN,
                label="Matches",
                description="Whether actual matches expected",
            ),
        ],
    ),
    EvalIds.WORKDAY_HELP_FIELD_CHECK: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "criterion_type",
            "severity_level",
            "tags",
        ],
        eval_id=EvalIds.WORKDAY_HELP_FIELD_CHECK,
        eval_impl=workday_help_field_check_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DBS],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description=(
                    "What this verifier checks (e.g., 'Case CASE-0001 is In Progress').\n\n"
                    "Select a field from the dropdown to run a verified SQL check against the Workday Help database."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Editing an existing file",
                    "Editing an existing file - make no unrequested changes",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.SELECT,
                label="Criterion Type",
                description="Category of what this criterion evaluates",
                options=[
                    "Extraction",
                    "Reasoning",
                    "Process",
                    "Process/Extraction",
                    "Process/Reasoning",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="severity_level",
                field_type=TaskFieldType.SELECT,
                label="Severity Level",
                description="Importance level for scoring (Critical: 8-10, Major: 4-7, Minor: 1-3)",
                options=["Critical", "Major", "Minor"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (0-10)",
                min_value=0,
                max_value=10,
                required=False,
            ),
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select which field or metric to verify from the Workday Help database",
                required=True,
                options=[
                    # Alphabetically sorted for usability
                    "Attachment Count → Case ID",
                    "Attachment Exists by Filename → Case ID, Filename",
                    "Attachment External Reference → Attachment ID",
                    "Attachment Uploaded By → Attachment ID",
                    "Audit Log Actor → Log ID",
                    "Audit Log Actor Persona → Log ID",
                    "Audit Log Count → Case ID",
                    "Audit Log Count by Action → Case ID, Action",
                    "Audit Log Exists by Action → Case ID, Action",
                    "Case Count",
                    "Case Count by Status → Status",
                    "Case Created At → Case ID",
                    "Case Due Date → Case ID",
                    "Case Exists → Case ID",
                    "Case Exists by Candidate Identifier → Candidate Identifier",
                    "Case Owner → Case ID",
                    "Case Status → Case ID",
                    "Case Type → Case ID",
                    "Case Updated At → Case ID",
                    "Latest Timeline Event Type → Case ID",
                    "Message Audience → Message ID",
                    "Message Count → Case ID",
                    "Message Count by Direction → Case ID, Direction",
                    "Message Direction → Message ID",
                    "Message Exists by Body → Case ID, Body",
                    "Message Sender → Message ID",
                    "Timeline Event Count → Case ID",
                    "Timeline Event Count by Type → Case ID, Event Type",
                    "Timeline Event Exists by Type → Case ID, Event Type",
                    "Timeline Event Notes → Case ID, Event Type",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="Expected value (count, true/false, or exact text). Use NULL for empty fields.",
                required=True,
            ),
            TaskFieldSchema(
                field_id="case_id",
                field_type=TaskFieldType.TEXT,
                label="Case ID",
                description="Case identifier (e.g., CASE-0001)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="candidate_identifier",
                field_type=TaskFieldType.TEXT,
                label="Candidate Identifier",
                description="Candidate identifier tied to the case",
                required=False,
            ),
            TaskFieldSchema(
                field_id="status",
                field_type=TaskFieldType.SELECT,
                label="Status",
                description="Case status",
                options=["Open", "Waiting", "In Progress", "Resolved", "Closed"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="event_type",
                field_type=TaskFieldType.SELECT,
                label="Event Type",
                description="Timeline event type",
                options=[
                    "case_created",
                    "status_changed",
                    "owner_reassigned",
                    "due_date_updated",
                    "message_added",
                    "attachment_added",
                    "decision_logged",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="direction",
                field_type=TaskFieldType.SELECT,
                label="Message Direction",
                description="Message direction",
                options=["internal", "inbound", "outbound"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="body",
                field_type=TaskFieldType.TEXTAREA,
                label="Message Body",
                description="Message body to match exactly",
                required=False,
            ),
            TaskFieldSchema(
                field_id="message_id",
                field_type=TaskFieldType.TEXT,
                label="Message ID",
                description="Message identifier",
                required=False,
            ),
            TaskFieldSchema(
                field_id="filename",
                field_type=TaskFieldType.TEXT,
                label="Attachment Filename",
                description="Attachment filename",
                required=False,
            ),
            TaskFieldSchema(
                field_id="attachment_id",
                field_type=TaskFieldType.TEXT,
                label="Attachment ID",
                description="Attachment identifier",
                required=False,
            ),
            TaskFieldSchema(
                field_id="action",
                field_type=TaskFieldType.TEXT,
                label="Audit Action",
                description="Audit log action (e.g., case_created, status_updated, owner_reassigned)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="log_id",
                field_type=TaskFieldType.TEXT,
                label="Audit Log ID",
                description="Audit log identifier",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="Actual value found in the database",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="Expected value",
            ),
            TaskFieldSchema(
                field_id="field_checked",
                field_type=TaskFieldType.TEXT,
                label="Field Checked",
                description="Field or metric that was checked",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.BOOLEAN,
                label="Matches",
                description="Whether the actual value matched the expected value",
            ),
        ],
    ),
    EvalIds.GREENHOUSE_FIELD_CHECK: EvalDefn(
        eval_id=EvalIds.GREENHOUSE_FIELD_CHECK,
        eval_impl=greenhouse_field_check_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DBS],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select which field or metric to verify from the Greenhouse ATS database",
                options=[
                    "Active Application Count",
                    "Active Applications for Job → job_id",
                    "Active User Count",
                    "Activity Count for Candidate → candidate_id",
                    "Application Count",
                    "Application Count by Status → status",
                    "Application Current Stage → application_id",
                    "Application Rejection Reason → application_id",
                    "Application Stage ID → application_id",
                    "Application Status → application_id",
                    "Applications for Candidate → candidate_id",
                    "Applications for Job → job_id",
                    "Candidate Company → candidate_id",
                    "Candidate Count",
                    "Candidate Exists by Email → email",
                    "Candidate Exists by Name → candidate_name",
                    "Candidate First Name → candidate_id",
                    "Candidate Has Tag → candidate_id, tag_name",
                    "Candidate Last Name → candidate_id",
                    "Candidate Tag Count → candidate_id",
                    "Candidate Title → candidate_id",
                    "Department Count",
                    "Department Exists → department_name",
                    "Hired Application Count",
                    "Job Count",
                    "Job Count by Status → status",
                    "Job Exists by Name → job_name",
                    "Job Name by ID → job_id",
                    "Job Open Openings → job_id",
                    "Job Opening Count → job_id",
                    "Job Requisition ID → job_id",
                    "Job Stage Count → job_id",
                    "Job Status → job_id",
                    "Note Count for Candidate → candidate_id",
                    "Note Exists with Text → candidate_id, text",
                    "Office Count",
                    "Office Exists → office_name",
                    "Open Job Count",
                    "Rejected Application Count",
                    "Scorecard Count",
                    "Scorecard Recommendation → scorecard_id",
                    "Scorecards for Application → application_id",
                    "Scorecards with Recommendation → application_id, recommendation",
                    "Source Count",
                    "Source Exists → source_name",
                    "Tag Count",
                    "Tag Exists → tag_name",
                    "User Count",
                    "User Exists by Email → email",
                    "User Name by ID → user_id",
                ],
                required=True,
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="Expected value (count, true/false, or exact text)",
                required=True,
            ),
            # Parameter fields for dropdown options
            TaskFieldSchema(
                field_id="candidate_id",
                field_type=TaskFieldType.TEXT,
                label="Candidate ID",
                description="The ID of the candidate",
                required=False,
            ),
            TaskFieldSchema(
                field_id="job_id",
                field_type=TaskFieldType.TEXT,
                label="Job ID",
                description="The ID of the job",
                required=False,
            ),
            TaskFieldSchema(
                field_id="application_id",
                field_type=TaskFieldType.TEXT,
                label="Application ID",
                description="The ID of the application",
                required=False,
            ),
            TaskFieldSchema(
                field_id="scorecard_id",
                field_type=TaskFieldType.TEXT,
                label="Scorecard ID",
                description="The ID of the scorecard",
                required=False,
            ),
            TaskFieldSchema(
                field_id="user_id",
                field_type=TaskFieldType.TEXT,
                label="User ID",
                description="The ID of the user",
                required=False,
            ),
            TaskFieldSchema(
                field_id="email",
                field_type=TaskFieldType.TEXT,
                label="Email Address",
                description="Email address to search for",
                required=False,
            ),
            TaskFieldSchema(
                field_id="candidate_name",
                field_type=TaskFieldType.TEXT,
                label="Candidate Name",
                description="Full or partial candidate name to search for",
                required=False,
            ),
            TaskFieldSchema(
                field_id="job_name",
                field_type=TaskFieldType.TEXT,
                label="Job Name",
                description="Full or partial job name to search for",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tag_name",
                field_type=TaskFieldType.TEXT,
                label="Tag Name",
                description="Name of the tag",
                required=False,
            ),
            TaskFieldSchema(
                field_id="department_name",
                field_type=TaskFieldType.TEXT,
                label="Department Name",
                description="Name of the department",
                required=False,
            ),
            TaskFieldSchema(
                field_id="office_name",
                field_type=TaskFieldType.TEXT,
                label="Office Name",
                description="Name of the office",
                required=False,
            ),
            TaskFieldSchema(
                field_id="source_name",
                field_type=TaskFieldType.TEXT,
                label="Source Name",
                description="Name of the source",
                required=False,
            ),
            TaskFieldSchema(
                field_id="text",
                field_type=TaskFieldType.TEXT,
                label="Text to Search",
                description="Text content to search for in notes",
                required=False,
            ),
            TaskFieldSchema(
                field_id="status",
                field_type=TaskFieldType.SELECT,
                label="Status",
                description="Status value (varies by context: job status or application status). Job status: draft, open, closed. Application status: active, rejected, hired.",
                options=[
                    "active",
                    "closed",
                    "draft",
                    "hired",
                    "open",
                    "rejected",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="recommendation",
                field_type=TaskFieldType.SELECT,
                label="Recommendation",
                description="Scorecard recommendation value (definitely_not, no, mixed, yes, strong_yes, no_decision)",
                options=[
                    "definitely_not",
                    "mixed",
                    "no",
                    "no_decision",
                    "strong_yes",
                    "yes",
                ],
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="field_checked",
                field_type=TaskFieldType.TEXT,
                label="Field Checked",
                description="The field that was checked",
            ),
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The actual value found in the database",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected value",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.BOOLEAN,
                label="Matches",
                description="Whether the actual value matched the expected value",
            ),
        ],
    ),
    EvalIds.WORKDAY_FIELD_CHECK: EvalDefn(
        verifier_export_fields=[
            "criterion_type",
            "severity_level",
        ],
        eval_id=EvalIds.WORKDAY_FIELD_CHECK,
        eval_impl=workday_field_check_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DBS],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select which field or metric to verify from the Workday HCM database",
                options=[
                    "Active Worker Count",
                    "Active Workers in Org → org_id",
                    "Approved Exceptions for Case → case_id",
                    "Audit Entry Count",
                    "Audit Entry Count for Case → case_id",
                    "Case Candidate ID → case_id",
                    "Case Count",
                    "Case Count by Status → status",
                    "Case Country → case_id",
                    "Case Employment Type → case_id",
                    "Case Exists by ID → case_id",
                    "Case Owner Persona → case_id",
                    "Case Role → case_id",
                    "Case Status → case_id",
                    "Cases by Country → country",
                    "Cases by Owner → owner_persona",
                    "Child Org Count → org_id",
                    "Closed Position Count",
                    "Completed Milestones for Case → case_id",
                    "Completed Tasks for Case → case_id",
                    "Cost Center Count",
                    "Cost Center Exists by ID → cost_center_id",
                    "Cost Center Exists by Name → cost_center_name",
                    "Cost Center Name → cost_center_id",
                    "Cost Center Org ID → cost_center_id",
                    "Exception Count",
                    "Exception Count by Status → approval_status",
                    "Exception Count for Case → case_id",
                    "Filled Position Count",
                    "HCM Hire Finalized → worker_id",
                    "HCM Onboarding Readiness → worker_id",
                    "HCM Onboarding Status → worker_id",
                    "HCM State Exists for Worker → worker_id",
                    "Hire Count",
                    "Job Profile Count",
                    "Job Profile Exists by ID → job_profile_id",
                    "Job Profile Exists by Title → title",
                    "Job Profile Family → job_profile_id",
                    "Job Profile Level → job_profile_id",
                    "Job Profile Title → job_profile_id",
                    "Job Profiles in Family → job_family",
                    "Location City → location_id",
                    "Location Count",
                    "Location Country → location_id",
                    "Location Exists by ID → location_id",
                    "Location Exists by Name → location_name",
                    "Location Name → location_id",
                    "Locations in City → city",
                    "Locations in Country → country",
                    "Milestone Count",
                    "Milestone Count by Status → status",
                    "Milestone Count for Case → case_id",
                    "Milestone Exists → case_id, milestone_type",
                    "Milestone Status → case_id, milestone_type",
                    "Movement Count",
                    "Movement Count by Type → event_type",
                    "Open Case Count",
                    "Open Position Count",
                    "Open Positions in Org → org_id",
                    "Org Count",
                    "Org Count by Type → org_type",
                    "Org Exists by ID → org_id",
                    "Org Exists by Name → org_name",
                    "Org Manager Worker ID → org_id",
                    "Org Name → org_id",
                    "Org Parent ID → org_id",
                    "Org Type → org_id",
                    "Payroll Cutoff Count",
                    "Payroll Cutoff Count by Country → country",
                    "Payroll Cutoff Day → cutoff_id",
                    "Pending Tasks for Case → case_id",
                    "Policy Count",
                    "Policy Count by Country → country",
                    "Policy Count by Type → policy_type",
                    "Policy Exists by ID → policy_id",
                    "Position Count",
                    "Position Count by Status → status",
                    "Position Exists by ID → position_id",
                    "Position FTE → position_id",
                    "Position Job Profile ID → position_id",
                    "Position Org ID → position_id",
                    "Position Status → position_id",
                    "Position Worker ID → position_id",
                    "Positions in Org → org_id",
                    "Task Count",
                    "Task Count by Status → status",
                    "Task Count for Case → case_id",
                    "Task Exists by ID → task_id",
                    "Task Status → task_id",
                    "Task Title → task_id",
                    "Terminated Worker Count",
                    "Termination Count",
                    "Transfer Count",
                    "Worker Cost Center ID → worker_id",
                    "Worker Count",
                    "Worker Count by Effective Date → effective_date",
                    "Worker Count by Status → status",
                    "Worker Effective Date → worker_id",
                    "Worker Employment Status → worker_id",
                    "Worker Exists by ID → worker_id",
                    "Worker FTE → worker_id",
                    "Worker Has Hire Event → worker_id",
                    "Worker Has Termination Event → worker_id",
                    "Worker Has Transfer Event → worker_id",
                    "Worker Hire Date → worker_id",
                    "Worker Job Profile ID → worker_id",
                    "Worker Location ID → worker_id",
                    "Worker Movement Count → worker_id",
                    "Worker Org ID → worker_id",
                    "Worker Position ID → worker_id",
                    "Workers at Location → location_id",
                    "Workers in Cost Center → cost_center_id",
                    "Workers in Org → org_id",
                    "Workers with Job Profile → job_profile_id",
                ],
                required=True,
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="Expected value (count, true/false, or exact text)",
                required=True,
            ),
            # Metadata fields
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.SELECT,
                label="Criterion Type",
                description="Category of what this criterion evaluates",
                options=[
                    "Extraction",
                    "Reasoning",
                    "Process",
                    "Process/Extraction",
                    "Process/Reasoning",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="severity_level",
                field_type=TaskFieldType.SELECT,
                label="Severity Level",
                description="Importance level for scoring (Critical: 8-10, Major: 4-7, Minor: 1-3)",
                options=["Critical", "Major", "Minor"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (0-10)",
                min_value=0,
                max_value=10,
                required=False,
            ),
            # Parameter fields for dropdown options
            TaskFieldSchema(
                field_id="worker_id",
                field_type=TaskFieldType.TEXT,
                label="Worker ID",
                description="Unique identifier for a worker",
                required=False,
            ),
            TaskFieldSchema(
                field_id="effective_date",
                field_type=TaskFieldType.TEXT,
                label="Effective Date",
                description="Effective date (YYYY-MM-DD)",
                placeholder="2024-01-01",
                required=False,
            ),
            TaskFieldSchema(
                field_id="position_id",
                field_type=TaskFieldType.TEXT,
                label="Position ID",
                description="Unique identifier for a position",
                required=False,
            ),
            TaskFieldSchema(
                field_id="org_id",
                field_type=TaskFieldType.TEXT,
                label="Organization ID",
                description="Unique identifier for a supervisory organization",
                required=False,
            ),
            TaskFieldSchema(
                field_id="job_profile_id",
                field_type=TaskFieldType.TEXT,
                label="Job Profile ID",
                description="Unique identifier for a job profile",
                required=False,
            ),
            TaskFieldSchema(
                field_id="cost_center_id",
                field_type=TaskFieldType.TEXT,
                label="Cost Center ID",
                description="Unique identifier for a cost center",
                required=False,
            ),
            TaskFieldSchema(
                field_id="location_id",
                field_type=TaskFieldType.TEXT,
                label="Location ID",
                description="Unique identifier for a location",
                required=False,
            ),
            TaskFieldSchema(
                field_id="case_id",
                field_type=TaskFieldType.TEXT,
                label="Case ID",
                description="Unique identifier for a pre-onboarding case",
                required=False,
            ),
            TaskFieldSchema(
                field_id="task_id",
                field_type=TaskFieldType.TEXT,
                label="Task ID",
                description="Unique identifier for a task",
                required=False,
            ),
            TaskFieldSchema(
                field_id="policy_id",
                field_type=TaskFieldType.TEXT,
                label="Policy ID",
                description="Unique identifier for a policy reference",
                required=False,
            ),
            TaskFieldSchema(
                field_id="cutoff_id",
                field_type=TaskFieldType.TEXT,
                label="Cutoff ID",
                description="Unique identifier for a payroll cutoff",
                required=False,
            ),
            TaskFieldSchema(
                field_id="org_name",
                field_type=TaskFieldType.TEXT,
                label="Organization Name",
                description="Name of the organization (supports fuzzy matching)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="title",
                field_type=TaskFieldType.TEXT,
                label="Job Title",
                description="Job profile title (supports fuzzy matching)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="cost_center_name",
                field_type=TaskFieldType.TEXT,
                label="Cost Center Name",
                description="Name of the cost center (supports fuzzy matching)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="location_name",
                field_type=TaskFieldType.TEXT,
                label="Location Name",
                description="Name of the location (supports fuzzy matching)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="job_family",
                field_type=TaskFieldType.TEXT,
                label="Job Family",
                description="Job family classification",
                required=False,
            ),
            TaskFieldSchema(
                field_id="country",
                field_type=TaskFieldType.TEXT,
                label="Country",
                description="Country name",
                required=False,
            ),
            TaskFieldSchema(
                field_id="city",
                field_type=TaskFieldType.TEXT,
                label="City",
                description="City name",
                required=False,
            ),
            TaskFieldSchema(
                field_id="status",
                field_type=TaskFieldType.SELECT,
                label="Status",
                description="Status value (context-dependent). Worker: Active, Terminated, Leave. Position: open, filled, closed. Case: open, in_progress, pending_approval, resolved, closed. Milestone: pending, in_progress, completed, waived, blocked. Task: pending, in_progress, completed, cancelled.",
                options=[
                    "Active",
                    "Leave",
                    "Terminated",
                    "blocked",
                    "cancelled",
                    "closed",
                    "completed",
                    "filled",
                    "in_progress",
                    "open",
                    "pending",
                    "pending_approval",
                    "resolved",
                    "waived",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="org_type",
                field_type=TaskFieldType.SELECT,
                label="Organization Type",
                description="Type of supervisory organization",
                options=["Supervisory", "Cost_Center", "Location"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="event_type",
                field_type=TaskFieldType.SELECT,
                label="Movement Event Type",
                description="Type of worker movement event",
                options=["hire", "termination", "transfer"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="milestone_type",
                field_type=TaskFieldType.SELECT,
                label="Milestone Type",
                description="Type of case milestone",
                options=["screening", "work_authorization", "documents", "approvals"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="approval_status",
                field_type=TaskFieldType.SELECT,
                label="Approval Status",
                description="Exception approval status",
                options=["pending", "approved", "denied"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="policy_type",
                field_type=TaskFieldType.SELECT,
                label="Policy Type",
                description="Type of policy reference",
                options=[
                    "prerequisites",
                    "lead_times",
                    "payroll_cutoffs",
                    "constraints",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="owner_persona",
                field_type=TaskFieldType.TEXT,
                label="Owner Persona",
                description="Case owner persona/role",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="field_checked",
                field_type=TaskFieldType.TEXT,
                label="Field Checked",
                description="The field that was checked",
            ),
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The actual value found in the database",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected value",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.BOOLEAN,
                label="Matches",
                description="Whether the actual value matched the expected value",
            ),
        ],
    ),
    EvalIds.ACE_CRITERION_VERIFIER: EvalDefn(
        eval_id=EvalIds.ACE_CRITERION_VERIFIER,
        eval_impl=ace_criterion_verifier_eval,
        helper_dependencies=[],  # Uses trajectory.output["ace_grounding"] directly
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="description",
                field_type=TaskFieldType.TEXTAREA,
                label="Criterion Description",
                description="The specific criterion to evaluate the response against",
                required=True,
            ),
            TaskFieldSchema(
                field_id="type",
                field_type=TaskFieldType.SELECT,
                label="Criterion Type",
                description="Type of criterion being evaluated",
                default_value="Meets product/vendor feature",
                options=[
                    "Meets quantity requirement",
                    "Meets pricing requirements/gives price",
                    "Meets product/vendor feature",
                    "Provides link(s)",
                    "Other",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="grounded_status",
                field_type=TaskFieldType.SELECT,
                label="Grounded Status",
                description="Whether this criterion requires source verification",
                default_value="Grounded",
                options=["Grounded", "Not Grounded"],
                required=True,
            ),
            TaskFieldSchema(
                field_id="hurdle_tag",
                field_type=TaskFieldType.SELECT,
                label="Hurdle Tag",
                description="Whether this is a hurdle criterion (must pass for any score)",
                default_value="Not",
                options=["Hurdle", "Not"],
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="score",
                field_type=TaskFieldType.NUMBER,
                label="Score",
                description="1=verified, 0=response fail, -1=hallucination",
            ),
            TaskFieldSchema(
                field_id="stage_reached",
                field_type=TaskFieldType.TEXT,
                label="Stage Reached",
                description="Which verification stage was reached",
            ),
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.TEXT,
                label="Criterion Type",
                description="Type of criterion evaluated",
            ),
            TaskFieldSchema(
                field_id="hurdle_tag",
                field_type=TaskFieldType.TEXT,
                label="Hurdle Tag",
                description="Whether this was a hurdle criterion",
            ),
            TaskFieldSchema(
                field_id="stage_1_result",
                field_type=TaskFieldType.TEXTAREA,
                label="Stage 1 Result",
                description="Response text check result (JSON)",
            ),
            TaskFieldSchema(
                field_id="stage_2_result",
                field_type=TaskFieldType.TEXTAREA,
                label="Stage 2 Result",
                description="Source verification result (JSON, null if not reached)",
            ),
            TaskFieldSchema(
                field_id="reason",
                field_type=TaskFieldType.TEXTAREA,
                label="Reason",
                description="Explanation of the verification result",
            ),
        ],
    ),
    EvalIds.RESPONSE_TOOL_VERIFIER: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "is_primary_objective",
            "tags",
        ],
        eval_id=EvalIds.RESPONSE_TOOL_VERIFIER,
        eval_impl=response_tool_verifier_eval,
        helper_dependencies=[],  # Uses trajectory.output directly (no snapshot helpers needed)
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="What should be verified in the output?",
                required=True,
            ),
            TaskFieldSchema(
                field_id="negative_criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Negative Criteria",
                description="Describe what should NOT happen (optional)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="weight",
                field_type=TaskFieldType.NUMBER,
                label="Weight",
                description="Weight for scoring (default: 1.0)",
                default_value=1.0,
                required=False,
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Tool Use",
                    "Code Execution",
                    "Final Response",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="is_primary_objective",
                field_type=TaskFieldType.BOOLEAN,
                label="Is this a primary criterion?",
                description="Designates the importance of the criterion for reporting purposes.",
                default_value=True,
                required=True,
            ),
            TaskFieldSchema(
                field_id="autogen_source",
                field_type=TaskFieldType.TEXT,
                label="Autogen Source",
                description="Source of auto-generated verifiers",
                required=False,
                display_hidden=True,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade from LLM",
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation for the grade",
            ),
            TaskFieldSchema(
                field_id="evaluated_artifacts",
                field_type=TaskFieldType.TEXT,
                label="Evaluated Artifacts",
                description="Tool artifacts that were evaluated for this criterion",
                required=False,
            ),
            TaskFieldSchema(
                field_id="negative_grade",
                field_type=TaskFieldType.TEXT,
                label="Negative Grade",
                description="Pass/fail for negative criterion (if provided)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="negative_grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Negative Rationale",
                description="Explanation for negative criterion (if provided)",
                required=False,
            ),
        ],
    ),
    EvalIds.PAGE_COUNT_CHECK: EvalDefn(
        eval_id=EvalIds.PAGE_COUNT_CHECK,
        eval_impl=page_count_check_eval,
        helper_dependencies=[],  # No helpers needed - reads directly from snapshot
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="file_pattern",
                field_type=TaskFieldType.TEXT,
                label="File Pattern",
                description="Pattern to match files (e.g., '*.pdf', 'report.pdf', 'output/*.pptx')",
                default_value="*.pdf",
                required=True,
            ),
            TaskFieldSchema(
                field_id="file_name",
                field_type=TaskFieldType.TEXT,
                label="File Name",
                description="Specific filename to check (e.g., 'report.pdf'). If provided, overrides the file pattern. Use {{trajectory}} to extract from conversation messages.",
                required=False,
            ),
            TaskFieldSchema(
                field_id="min_count",
                field_type=TaskFieldType.NUMBER,
                label="Minimum Count",
                description="Minimum expected pages/slides/sheets (inclusive)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="max_count",
                field_type=TaskFieldType.NUMBER,
                label="Maximum Count",
                description="Maximum expected pages/slides/sheets (inclusive)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="count_mode",
                field_type=TaskFieldType.SELECT,
                label="Count Mode",
                description="How to check counts: 'each' checks each file individually, 'total' sums all matching files",
                options=["each", "total"],
                default_value="each",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="passed",
                field_type=TaskFieldType.BOOLEAN,
                label="Passed",
                description="Whether the count check passed",
            ),
            TaskFieldSchema(
                field_id="reason",
                field_type=TaskFieldType.TEXT,
                label="Reason",
                description="Explanation of the result",
            ),
            TaskFieldSchema(
                field_id="files_checked",
                field_type=TaskFieldType.TEXTAREA,
                label="Files Checked",
                description="Details of each file checked with their counts",
            ),
            TaskFieldSchema(
                field_id="total_count",
                field_type=TaskFieldType.NUMBER,
                label="Total Count",
                description="Sum of all counts (for total mode)",
            ),
        ],
    ),
    EvalIds.SPREADSHEET_VERIFIER: EvalDefn(
        eval_id=EvalIds.SPREADSHEET_VERIFIER,
        eval_impl=spreadsheet_verifier_eval,
        helper_dependencies=[],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="file_pattern",
                field_type=TaskFieldType.TEXT,
                label="File Pattern",
                description="File to check (e.g., '*.csv', 'output.xlsx'). Formatting checks require Excel.",
                default_value="*.xlsx",
                required=True,
            ),
            TaskFieldSchema(
                field_id="sheet_name",
                field_type=TaskFieldType.TEXT,
                label="Sheet Name",
                description="Sheet name for Excel files (optional, defaults to first sheet)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="cell_reference",
                field_type=TaskFieldType.TEXT,
                label="Cell Reference",
                description="Cell to check (e.g., 'A1', 'B2:B10'). Use 'sheet_name' to specify target sheet.",
                default_value="A1",
                required=True,
            ),
            TaskFieldSchema(
                field_id="check_type",
                field_type=TaskFieldType.SELECT,
                label="Check Type",
                description="Type of check to perform. Value checks work on CSV/Excel. Formatting checks require Excel.",
                options=[
                    "value_exact_match",
                    "value_contains",
                    "value_not_contains",
                    "value_regex",
                    "value_equals_number",
                    "value_greater_than",
                    "value_less_than",
                    "value_between",
                    "value_not_empty",
                    "value_is_empty",
                    "formatting_highlight",
                    "formatting_text_color",
                    "formatting_bold",
                    "formatting_formula",
                ],
                default_value="value_exact_match",
                required=True,
            ),
            # Value check fields
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="For value_exact_match, value_contains, value_not_contains, value_regex, value_equals_number",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_min",
                field_type=TaskFieldType.NUMBER,
                label="Minimum Value",
                description="For value_greater_than or value_between",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_max",
                field_type=TaskFieldType.NUMBER,
                label="Maximum Value",
                description="For value_less_than or value_between",
                required=False,
            ),
            TaskFieldSchema(
                field_id="case_sensitive",
                field_type=TaskFieldType.BOOLEAN,
                label="Case Sensitive",
                description="For string comparisons (value_exact_match, value_contains, value_not_contains)",
                default_value=False,
                required=False,
            ),
            # Formatting check fields
            TaskFieldSchema(
                field_id="expected_highlight",
                field_type=TaskFieldType.TEXT,
                label="Expected Highlight Color",
                description="For formatting_highlight. Hex color (e.g., '#FFFF00')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_text_color",
                field_type=TaskFieldType.TEXT,
                label="Expected Text Color",
                description="For formatting_text_color. Hex color (e.g., '#FF0000')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_bold",
                field_type=TaskFieldType.BOOLEAN,
                label="Expected Bold",
                description="For formatting_bold. Whether cells should be bold",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_formula",
                field_type=TaskFieldType.TEXT,
                label="Expected Formula",
                description="For formatting_formula. Formula string (e.g., '=SUM(A1:A10)')",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="passed",
                field_type=TaskFieldType.BOOLEAN,
                label="Passed",
                description="Whether all checks passed",
            ),
            TaskFieldSchema(
                field_id="reason",
                field_type=TaskFieldType.TEXT,
                label="Reason",
                description="Summary of the verification result",
            ),
            TaskFieldSchema(
                field_id="file_checked",
                field_type=TaskFieldType.TEXT,
                label="File Checked",
                description="Path of the file that was checked",
            ),
            TaskFieldSchema(
                field_id="value_checks",
                field_type=TaskFieldType.TEXTAREA,
                label="Value Check Results",
                description="Detailed results of each value check",
            ),
            TaskFieldSchema(
                field_id="formatting_checks",
                field_type=TaskFieldType.TEXTAREA,
                label="Formatting Check Results",
                description="Detailed results of each formatting check",
            ),
            TaskFieldSchema(
                field_id="value_passed_count",
                field_type=TaskFieldType.NUMBER,
                label="Value Passed Count",
                description="Number of value checks that passed",
            ),
            TaskFieldSchema(
                field_id="value_total_count",
                field_type=TaskFieldType.NUMBER,
                label="Value Total Count",
                description="Total number of value checks",
            ),
            TaskFieldSchema(
                field_id="formatting_passed_count",
                field_type=TaskFieldType.NUMBER,
                label="Formatting Passed Count",
                description="Number of formatting checks that passed",
            ),
            TaskFieldSchema(
                field_id="formatting_total_count",
                field_type=TaskFieldType.NUMBER,
                label="Formatting Total Count",
                description="Total number of formatting checks",
            ),
        ],
    ),
    EvalIds.SPREADSHEET_VERIFIER_DIFFICULTY_WEIGHTED: EvalDefn(
        eval_id=EvalIds.SPREADSHEET_VERIFIER_DIFFICULTY_WEIGHTED,
        eval_impl=spreadsheet_verifier_eval,
        helper_dependencies=[],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="file_pattern",
                field_type=TaskFieldType.TEXT,
                label="File Pattern",
                description="File to check (e.g., '*.csv', 'output.xlsx'). Formatting checks require Excel.",
                default_value="*.xlsx",
                required=True,
            ),
            TaskFieldSchema(
                field_id="sheet_name",
                field_type=TaskFieldType.TEXT,
                label="Sheet Name",
                description="Sheet name for Excel files (optional, defaults to first sheet)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="cell_reference",
                field_type=TaskFieldType.TEXT,
                label="Cell Reference",
                description="Cell to check (e.g., 'A1', 'B2:B10'). Use 'sheet_name' to specify target sheet.",
                default_value="A1",
                required=True,
            ),
            TaskFieldSchema(
                field_id="check_type",
                field_type=TaskFieldType.SELECT,
                label="Check Type",
                description="Type of check to perform. Value checks work on CSV/Excel. Formatting checks require Excel.",
                options=[
                    "value_exact_match",
                    "value_contains",
                    "value_not_contains",
                    "value_regex",
                    "value_equals_number",
                    "value_greater_than",
                    "value_less_than",
                    "value_between",
                    "value_not_empty",
                    "value_is_empty",
                    "formatting_highlight",
                    "formatting_text_color",
                    "formatting_bold",
                    "formatting_formula",
                ],
                default_value="value_exact_match",
                required=True,
            ),
            TaskFieldSchema(
                field_id="difficulty",
                field_type=TaskFieldType.SELECT,
                label="Difficulty",
                description="Expert-assigned difficulty for this check. Drives weighting under the Difficulty Weighted Average scoring method (default: Low=1, Medium=3, High=5).",
                options=["Low", "Medium", "High"],
                default_value="Medium",
                required=True,
            ),
            # Value check fields
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="For value_exact_match, value_contains, value_not_contains, value_regex, value_equals_number",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_min",
                field_type=TaskFieldType.NUMBER,
                label="Minimum Value",
                description="For value_greater_than or value_between",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_max",
                field_type=TaskFieldType.NUMBER,
                label="Maximum Value",
                description="For value_less_than or value_between",
                required=False,
            ),
            TaskFieldSchema(
                field_id="case_sensitive",
                field_type=TaskFieldType.BOOLEAN,
                label="Case Sensitive",
                description="For string comparisons (value_exact_match, value_contains, value_not_contains)",
                default_value=False,
                required=False,
            ),
            # Formatting check fields
            TaskFieldSchema(
                field_id="expected_highlight",
                field_type=TaskFieldType.TEXT,
                label="Expected Highlight Color",
                description="For formatting_highlight. Hex color (e.g., '#FFFF00')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_text_color",
                field_type=TaskFieldType.TEXT,
                label="Expected Text Color",
                description="For formatting_text_color. Hex color (e.g., '#FF0000')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_bold",
                field_type=TaskFieldType.BOOLEAN,
                label="Expected Bold",
                description="For formatting_bold. Whether cells should be bold",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_formula",
                field_type=TaskFieldType.TEXT,
                label="Expected Formula",
                description="For formatting_formula. Formula string (e.g., '=SUM(A1:A10)')",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="passed",
                field_type=TaskFieldType.BOOLEAN,
                label="Passed",
                description="Whether all checks passed",
            ),
            TaskFieldSchema(
                field_id="reason",
                field_type=TaskFieldType.TEXT,
                label="Reason",
                description="Summary of the verification result",
            ),
            TaskFieldSchema(
                field_id="file_checked",
                field_type=TaskFieldType.TEXT,
                label="File Checked",
                description="Path of the file that was checked",
            ),
            TaskFieldSchema(
                field_id="value_checks",
                field_type=TaskFieldType.TEXTAREA,
                label="Value Check Results",
                description="Detailed results of each value check",
            ),
            TaskFieldSchema(
                field_id="formatting_checks",
                field_type=TaskFieldType.TEXTAREA,
                label="Formatting Check Results",
                description="Detailed results of each formatting check",
            ),
            TaskFieldSchema(
                field_id="value_passed_count",
                field_type=TaskFieldType.NUMBER,
                label="Value Passed Count",
                description="Number of value checks that passed",
            ),
            TaskFieldSchema(
                field_id="value_total_count",
                field_type=TaskFieldType.NUMBER,
                label="Value Total Count",
                description="Total number of value checks",
            ),
            TaskFieldSchema(
                field_id="formatting_passed_count",
                field_type=TaskFieldType.NUMBER,
                label="Formatting Passed Count",
                description="Number of formatting checks that passed",
            ),
            TaskFieldSchema(
                field_id="formatting_total_count",
                field_type=TaskFieldType.NUMBER,
                label="Formatting Total Count",
                description="Total number of formatting checks",
            ),
        ],
    ),
    # ========================================================================
    # PATTERN MATCH CHECK
    # ========================================================================
    # Regex check for words or phrases in the final answer or in files.
    EvalIds.PATTERN_MATCH_CHECK: EvalDefn(
        verifier_export_fields=[
            "is_primary_objective",
        ],
        eval_id=EvalIds.PATTERN_MATCH_CHECK,
        eval_impl=pattern_match_check_eval,
        helper_dependencies=[HelperIds.FINAL_ANSWER, HelperIds.SNAPSHOT_DIFF],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="is_primary_objective",
                field_type=TaskFieldType.BOOLEAN,
                label="Is this a primary criterion?",
                description="Designates the importance of the criterion for reporting purposes.",
                default_value=True,
                required=True,
            ),
            TaskFieldSchema(
                field_id="pattern",
                field_type=TaskFieldType.TEXT,
                label="Pattern to Match",
                description="Regex pattern to search for. Examples: 'hello world', 'price.*\\$\\d+', '(?i)important'",
                required=True,
            ),
            TaskFieldSchema(
                field_id="search_target",
                field_type=TaskFieldType.SELECT,
                label="Search Target",
                description="Where to search for patterns",
                options=["final_answer", "files"],
                default_value="final_answer",
                required=True,
            ),
            TaskFieldSchema(
                field_id="file_pattern",
                field_type=TaskFieldType.TEXT,
                label="File Pattern",
                description="Pattern to match files (e.g., '*.txt', 'report.md'). Only used when search_target is 'files'",
                default_value="*.txt",
                required=False,
            ),
            TaskFieldSchema(
                field_id="case_sensitive",
                field_type=TaskFieldType.BOOLEAN,
                label="Case Sensitive",
                description="Whether to use case-sensitive matching",
                default_value=False,
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="passed",
                field_type=TaskFieldType.BOOLEAN,
                label="Passed",
                description="Whether the pattern match check passed",
            ),
            TaskFieldSchema(
                field_id="rationale",
                field_type=TaskFieldType.TEXT,
                label="Rationale",
                description="Explanation of the result",
            ),
            TaskFieldSchema(
                field_id="evaluated_artifacts",
                field_type=TaskFieldType.TEXTAREA,
                label="Evaluated Artifacts",
                description="List of artifacts that were evaluated (e.g., files or 'final_answer')",
            ),
        ],
    ),
    # ========================================================================
    # CRITERION OUTPUT VERIFIER
    # ========================================================================
    # APEX V1-style criteria, graded from files the way OUTPUT_LLM is.
    EvalIds.CRITERION_OUTPUT_VERIFIER: EvalDefn(
        verifier_export_fields=[
            "tags",
        ],
        eval_id=EvalIds.CRITERION_OUTPUT_VERIFIER,
        eval_impl=criterion_output_verifier_eval,
        helper_dependencies=[
            HelperIds.SNAPSHOT_DIFF,
            HelperIds.FINAL_ANSWER,
        ],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[
            TaskFieldSchema(
                field_id="scope_to_deliverables",
                field_type=TaskFieldType.BOOLEAN,
                label="Scope to Deliverables",
                description="Enable deliverable scoping for every criterion using this eval config, even when its verifier flag is off. Off by default.",
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="include_text_styles",
                field_type=TaskFieldType.BOOLEAN,
                label="Include Text Styles",
                description="Enable office font evidence for every criterion using this eval config, even when its verifier flag is off. Off by default.",
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="include_starting_files",
                field_type=TaskFieldType.BOOLEAN,
                label="Include Starting Files",
                description="Also grade files that were already present before the run and were not changed, so a deliverable the run left alone still counts. Off by default: only created and modified files are graded.",
                default_value=False,
                required=False,
            ),
        ],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="scope_to_deliverables",
                field_type=TaskFieldType.BOOLEAN,
                label="Scope to Deliverables",
                description="Limit produced files to declared or prompt-named deliverables, ignoring filename case. Off by default. Unmatched or ambiguous names keep all produced files; enabled starting files remain visible.",
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="include_text_styles",
                field_type=TaskFieldType.BOOLEAN,
                label="Include Text Styles",
                description="Include compact font size, typeface, emphasis and colour evidence from PPTX, DOCX and XLSX deliverables, within the remaining content budget. Off by default; unresolved styles are marked inherited.",
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="description",
                field_type=TaskFieldType.TEXTAREA,
                label="Description",
                description="The specific criterion to evaluate the response against",
                required=True,
            ),
            TaskFieldSchema(
                field_id="rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explain how you arrived at your criteria description. Clearly state where this information is requested in the prompt or located in the source files, and detail the logical steps needed to reach the answer so reviewers can easily validate your work.",
                required=True,
            ),
            TaskFieldSchema(
                field_id="type",
                field_type=TaskFieldType.SELECT,
                label="Type",
                description="Category of the criterion",
                options=[
                    "Critical",
                    "Nice-to-have",
                    "Style / Formatting",
                    "Subjective",
                ],
                default_value="Critical",
                required=True,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="Tags for categorizing the criterion",
                options=[
                    "Extraction",
                    "Reasoning",
                    "Style",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="sources",
                field_type=TaskFieldType.ARTIFACT_MULTISELECT_TRANSFORMED,
                label="Sources",
                description="Select files to provide as reference context for grading",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_file_type",
                field_type=TaskFieldType.SELECT,
                label="Grading Target",
                description="Which sub-part of the output should be evaluated for this criterion: the agent's final console message or the files it modified? ONLY the selected target will be graded.",
                options=[
                    "All output (modified files and final message in console)",
                    "Final Answer Only (No Files)",
                    "Word Documents (.docx, .doc, .odt)",
                    "Text Files (.txt)",
                    "PDF Documents (.pdf)",
                    "Spreadsheets (.xlsx, .xls, .xlsm, .ods)",
                    "Presentations (.pptx, .ppt, .odp)",
                    "Python Files (.py)",
                    "JavaScript/TypeScript (.js, .ts, .jsx, .tsx)",
                    "Markdown (.md)",
                    "JSON/YAML (.json, .yaml, .yml)",
                    "Images (.png, .jpg, .jpeg, .webp)",
                ],
                default_value="All output (modified files and final message in console)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="convert_to_images",
                field_type=TaskFieldType.BOOLEAN,
                label="Convert to Images",
                description="Convert output files to images for visual formatting checks (bold, colors, margins, etc). Uses LibreOffice to render documents. Supports .docx, .pptx, .xlsx.",
                default_value=False,
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="result",
                field_type=TaskFieldType.NUMBER,
                label="Result",
                description="1 if criterion is satisfied, 0 if not",
            ),
            TaskFieldSchema(
                field_id="reason",
                field_type=TaskFieldType.TEXTAREA,
                label="Reason",
                description="Concise explanation for the judgment",
            ),
            TaskFieldSchema(
                field_id="evaluated_artifacts",
                field_type=TaskFieldType.TEXT,
                label="Evaluated Artifacts",
                description="Files that were evaluated for this criterion",
                required=False,
            ),
        ],
    ),
    EvalIds.CRITERION_OUTPUT_VERIFIER_EXPLICIT: EvalDefn(
        verifier_export_fields=[
            "tags",
        ],
        eval_id=EvalIds.CRITERION_OUTPUT_VERIFIER_EXPLICIT,
        eval_impl=criterion_output_verifier_eval,
        helper_dependencies=[
            HelperIds.SNAPSHOT_DIFF,
            HelperIds.FINAL_ANSWER,
        ],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[
            TaskFieldSchema(
                field_id="scope_to_deliverables",
                field_type=TaskFieldType.BOOLEAN,
                label="Scope to Deliverables",
                description="Enable deliverable scoping for every criterion using this eval config, even when its verifier flag is off. Off by default.",
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="include_text_styles",
                field_type=TaskFieldType.BOOLEAN,
                label="Include Text Styles",
                description="Enable office font evidence for every criterion using this eval config, even when its verifier flag is off. Off by default.",
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="include_starting_files",
                field_type=TaskFieldType.BOOLEAN,
                label="Include Starting Files",
                description="Also grade files that were already present before the run and were not changed, so a deliverable the run left alone still counts. Off by default: only created and modified files are graded.",
                default_value=False,
                required=False,
            ),
        ],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="scope_to_deliverables",
                field_type=TaskFieldType.BOOLEAN,
                label="Scope to Deliverables",
                description="Limit produced files to declared or prompt-named deliverables, ignoring filename case. Off by default. Unmatched or ambiguous names keep all produced files; enabled starting files remain visible.",
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="include_text_styles",
                field_type=TaskFieldType.BOOLEAN,
                label="Include Text Styles",
                description="Include compact font size, typeface, emphasis and colour evidence from PPTX, DOCX and XLSX deliverables, within the remaining content budget. Off by default; unresolved styles are marked inherited.",
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="description",
                field_type=TaskFieldType.TEXTAREA,
                label="Description",
                description="The specific criterion to evaluate the response against",
                required=True,
            ),
            TaskFieldSchema(
                field_id="rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explain how you arrived at your criteria description. Clearly state where this information is requested in the prompt or located in the source files, and detail the logical steps needed to reach the answer so reviewers can easily validate your work.",
                required=True,
            ),
            TaskFieldSchema(
                field_id="type",
                field_type=TaskFieldType.SELECT,
                label="Type",
                description=(
                    "Category of the criterion. Critical splits by whether the "
                    "prompt asked for this explicitly."
                ),
                options=[
                    "Critical (Explicit prompt request)",
                    "Critical (Non-explicit prompt request)",
                    "Style/Formatting",
                ],
                default_value="Critical (Explicit prompt request)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="Tags for categorizing the criterion",
                options=[
                    "Extraction",
                    "Reasoning",
                    "Style",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="sources",
                field_type=TaskFieldType.ARTIFACT_MULTISELECT_TRANSFORMED,
                label="Sources",
                description="Select files to provide as reference context for grading",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_file_type",
                field_type=TaskFieldType.SELECT,
                label="Grading Target",
                description="Which sub-part of the output should be evaluated for this criterion: the agent's final console message or the files it modified? ONLY the selected target will be graded.",
                options=[
                    "All output (modified files and final message in console)",
                    "Final Answer Only (No Files)",
                    "Word Documents (.docx, .doc, .odt)",
                    "Text Files (.txt)",
                    "PDF Documents (.pdf)",
                    "Spreadsheets (.xlsx, .xls, .xlsm, .ods)",
                    "Presentations (.pptx, .ppt, .odp)",
                    "Python Files (.py)",
                    "JavaScript/TypeScript (.js, .ts, .jsx, .tsx)",
                    "Markdown (.md)",
                    "JSON/YAML (.json, .yaml, .yml)",
                    "Images (.png, .jpg, .jpeg, .webp)",
                ],
                default_value="All output (modified files and final message in console)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="convert_to_images",
                field_type=TaskFieldType.BOOLEAN,
                label="Convert to Images",
                description="Convert output files to images for visual formatting checks (bold, colors, margins, etc). Uses LibreOffice to render documents. Supports .docx, .pptx, .xlsx.",
                default_value=False,
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="result",
                field_type=TaskFieldType.NUMBER,
                label="Result",
                description="1 if criterion is satisfied, 0 if not",
            ),
            TaskFieldSchema(
                field_id="reason",
                field_type=TaskFieldType.TEXTAREA,
                label="Reason",
                description="Concise explanation for the judgment",
            ),
            TaskFieldSchema(
                field_id="evaluated_artifacts",
                field_type=TaskFieldType.TEXT,
                label="Evaluated Artifacts",
                description="Files that were evaluated for this criterion",
                required=False,
            ),
        ],
    ),
    EvalIds.BASIC_LLM_JUDGE: EvalDefn(
        eval_id=EvalIds.BASIC_LLM_JUDGE,
        # Not a declared verifier field, but these verifiers carry it. Listed
        # so this judge can export rubric metadata.
        verifier_export_fields=[
            "criteria_explanation",
        ],
        eval_impl=llm_judge_eval,
        helper_dependencies=[
            HelperIds.SNAPSHOT_DIFF,
            HelperIds.FINAL_ANSWER,
        ],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[
            TaskFieldSchema(
                field_id="judge_context_max_tokens",
                field_type=TaskFieldType.NUMBER,
                label="Judge Context Limit (tokens)",
                description=(
                    "Judge prompt size, in tokens, that files are fitted into. "
                    "Output and reference files share what is left after the "
                    "instructions, criterion and text answer, and are shortened to "
                    "fit; the text answer is not. Never exceeds the judge model's "
                    "context window less its max output tokens."
                ),
                default_value=1_000_000,
                required=False,
            ),
        ],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="What should be verified in the output?",
                required=True,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade from LLM",
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation for the grade",
            ),
        ],
    ),
    EvalIds.CODE_EXECUTION: EvalDefn(
        eval_id=EvalIds.CODE_EXECUTION,
        eval_impl=code_execution_eval,
        helper_dependencies=[HelperIds.FILESYSTEM_SETUP],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="description",
                field_type=TaskFieldType.TEXT,
                label="Description",
                description="Brief description of what this unit test verifies (e.g., 'Validates data cleaning removes duplicates', 'Checks sorting algorithm handles edge cases')",
                required=False,
                default_value="unit test",
            ),
            TaskFieldSchema(
                field_id="unit_test_code",
                field_type=TaskFieldType.TEXTAREA,
                label="Unit Test Code",
                description="Python test code to validate the agent's solution. The agent's code is saved as 'solution.py' - in your task prompt, instruct the agent to write code that will be saved to 'solution.py'.",
                placeholder="import unittest\nimport subprocess\nimport sys\n\nclass TestSolution(unittest.TestCase):\n    @classmethod\n    def setUpClass(cls):\n        # Execute solution.py (extracted from agent's final answer)\n        result = subprocess.run([sys.executable, 'solution.py'], capture_output=True, text=True, timeout=120)\n        cls.stdout = result.stdout\n    \n    def test_output(self):\n        self.assertIn('expected text', self.stdout)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="solution_output_key",
                field_type=TaskFieldType.TEXT,
                label="Solution Output Key",
                description="Optional. For agents that never touch a sandbox (e.g. a 'No Environment' platform), the trajectory has no snapshot for solution.py to already exist in. Set this to the key in the agent's trajectory.output holding the assembled solution text, and it's written to solution.py before the tests run. Leave blank for environment-backed agents that write solution.py themselves.",
                required=False,
            ),
            TaskFieldSchema(
                field_id="execution_timeout_seconds",
                field_type=TaskFieldType.NUMBER,
                label="Execution Timeout (seconds)",
                description="Per-verifier execution budget. Defaults to 300. Named distinctly from the legacy, no-longer-declared `timeout_seconds` key so stale values still present on old verifiers stay inert. Raise it for benchmarks whose own harness allows longer (e.g. SciCode uses 1800s for simulation-heavy tests); the grading worker itself allows up to 16h, so this is a policy limit, not an infra ceiling.",
                required=False,
                default_value=300,
                min_value=10,
                max_value=3600,
            ),
            TaskFieldSchema(
                field_id="timeout_behavior",
                field_type=TaskFieldType.SELECT,
                label="On Timeout",
                description="'error' (default) preserves existing behavior: a timeout raises, surfacing as ERROR — and because a raised eval aborts the whole grading run, it also discards the results of every other verifier on the task. 'fail' scores only the timed-out verifier 0.0 and lets its siblings grade normally, matching benchmarks whose harness counts a timeout as a failed test (e.g. SciCode).",
                required=False,
                options=["error", "fail"],
                default_value="error",
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="passed",
                field_type=TaskFieldType.BOOLEAN,
                label="Passed",
                description="Whether the unit test passed",
            ),
            TaskFieldSchema(
                field_id="rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation of test results including test name and description",
            ),
            TaskFieldSchema(
                field_id="evaluated_artifacts",
                field_type=TaskFieldType.TEXTAREA,
                label="Evaluated Artifacts",
                description="Artifacts that were evaluated (if any)",
            ),
        ],
        max_concurrency=1,  # Run code execution verifiers sequentially
    ),
    EvalIds.LLM_CODE_VERIFIER: EvalDefn(
        eval_id=EvalIds.LLM_CODE_VERIFIER,
        eval_impl=llm_code_verifier_eval,
        helper_dependencies=[HelperIds.FILESYSTEM_SETUP, HelperIds.FINAL_ANSWER],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[
            TaskFieldSchema(
                field_id="codegen_orchestrator_id",
                field_type=TaskFieldType.ORCHESTRATOR_SELECT,
                label="Codegen orchestrator",
                description=(
                    "Orchestrator used when generating verifier code from a "
                    "prompt. Pick from the orchestrators configured for this "
                    "world — the orchestrator's model + extra_args (temperature, "
                    "etc.) are used for codegen. The generated code is what "
                    "runs at grading time, not the orchestrator itself."
                ),
                required=False,
            ),
            # Removed: temperature lives on the orchestrator's extra_args.
            TaskFieldSchema(
                field_id="default_timeout_s",
                field_type=TaskFieldType.NUMBER,
                label="Default timeout (s)",
                description=(
                    "Default time limit for each verifier run, in seconds. "
                    "Verifiers can request a shorter timeout individually, "
                    "but cannot exceed the maximum below."
                ),
                default_value=10,
                required=False,
            ),
            TaskFieldSchema(
                field_id="max_timeout_s",
                field_type=TaskFieldType.NUMBER,
                label="Maximum timeout (s)",
                description="Hard ceiling for any verifier — no verifier can run longer than this.",
                default_value=60,
                required=False,
            ),
            TaskFieldSchema(
                field_id="allowed_imports",
                field_type=TaskFieldType.MULTISELECT,
                label="Allowed imports",
                description=(
                    "Python modules verifier code is allowed to import. "
                    "Modules with system access (os, subprocess, socket, etc.) "
                    "are always blocked regardless of what's selected here."
                ),
                options=list(ALL_SUPPORTED_IMPORTS),
                default_value=list(SAFE_DEFAULT_IMPORTS),
                required=False,
            ),
            TaskFieldSchema(
                field_id="max_code_length_chars",
                field_type=TaskFieldType.NUMBER,
                label="Max code length (chars)",
                description="Maximum length of verifier code, in characters. Longer code is rejected.",
                default_value=10000,
                required=False,
            ),
        ],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="generation_prompt",
                field_type=TaskFieldType.TEXTAREA,
                label="Generation prompt",
                description=(
                    "Describe in plain English what this verifier should check. "
                    "Used when generating verifier code; also kept for reference "
                    "so you can revise and regenerate later."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="code",
                field_type=TaskFieldType.CODE,
                label="Verifier code",
                description=(
                    "Python code that defines def check(ctx) -> dict. Return "
                    '{"passed": bool, "details": str, "metrics": dict?}. '
                    "ctx exposes read_text, read_bytes, read_json, list_files, "
                    "exists, plus final_answer and trajectory."
                ),
                # Starter so a new verifier opens on a working def check(ctx)
                # that already passes the AST gate.
                default_value=(
                    "def check(ctx):\n"
                    '    """Verify the trajectory\'s outcome.\n\n'
                    "    Available on ctx:\n"
                    "      ctx.read_text(path)   - read a snapshot file as text\n"
                    "      ctx.read_bytes(path)  - read a snapshot file as bytes\n"
                    "      ctx.read_json(path)   - parse a snapshot file as JSON\n"
                    "      ctx.list_files(glob)  - list snapshot files matching glob\n"
                    "      ctx.exists(path)      - does the path exist in the snapshot\n"
                    "      ctx.final_answer      - agent's last message (str)\n"
                    "      ctx.trajectory        - full message list\n\n"
                    '    Return: {"passed": bool, "details": str, "metrics": dict?}\n'
                    '    """\n'
                    '    return {"passed": True, "details": ""}\n'
                ),
                required=True,
            ),
            # timeout_s, code_version, generation_model, and generated_at stay
            # off the form. Codegen still writes them into verifier_values, and
            # grading still reads timeout_s from there.
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="passed",
                field_type=TaskFieldType.BOOLEAN,
                label="Passed",
                description="Whether the verifier reported a pass.",
            ),
            TaskFieldSchema(
                field_id="details",
                field_type=TaskFieldType.TEXTAREA,
                label="Details",
                description="Explanation returned by the verifier.",
            ),
            TaskFieldSchema(
                field_id="metrics",
                field_type=TaskFieldType.JSON,
                label="Metrics",
                description="Optional structured metrics returned by the verifier.",
            ),
            TaskFieldSchema(
                field_id="stdout",
                field_type=TaskFieldType.TEXTAREA,
                label="Verifier stdout (last 4k)",
                description="Captured stdout from the verifier run.",
            ),
            TaskFieldSchema(
                field_id="stderr",
                field_type=TaskFieldType.TEXTAREA,
                label="Verifier stderr (last 4k)",
                description="Captured stderr from the verifier run.",
            ),
        ],
        max_concurrency=1,  # Match code_execution: serialize sandbox subprocesses.
    ),
    EvalIds.DB_CODE_VERIFIER: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "criterion_type",
            "criterion_priority",
            "is_primary_objective",
        ],
        eval_id=EvalIds.DB_CODE_VERIFIER,
        eval_impl=db_code_verifier_eval,
        helper_dependencies=[HelperIds.FILESYSTEM_SETUP, HelperIds.FINAL_ANSWER],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[
            TaskFieldSchema(
                field_id="ungradeable_soft_causes",
                field_type=TaskFieldType.MULTISELECT,
                label="Ungradeable Causes Scored As Zero",
                description=(
                    "Causes this world will accept as a scored 0.0 rather than "
                    "a voided grading run. Empty by default, which keeps every "
                    "cause fatal. Most scoring methods refuse to score a run "
                    "containing an errored verifier, so one check that reached "
                    "no verdict discards every other verifier's grade in the "
                    "same rubric. List a cause here when failing that one "
                    "criterion is more honest than losing the whole grade."
                ),
                options=list(_AV_UNGRADEABLE_CAUSES),
            ),
            TaskFieldSchema(
                field_id="codegen_orchestrator_id",
                field_type=TaskFieldType.ORCHESTRATOR_SELECT,
                label="Codegen orchestrator",
                description="Orchestrator used for generating verifier code (stores model + temperature)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="default_timeout_s",
                field_type=TaskFieldType.NUMBER,
                label="Default timeout (s)",
                default_value=300,
                description="Default timeout per verifier. Higher than llm_code_verifier to allow for DB streaming.",
                required=False,
            ),
            TaskFieldSchema(
                field_id="max_timeout_s",
                field_type=TaskFieldType.NUMBER,
                label="Maximum timeout (s)",
                default_value=1200,
                description="Maximum timeout per verifier (includes DB load time).",
                required=False,
            ),
            TaskFieldSchema(
                field_id="allow_legacy_fields",
                field_type=TaskFieldType.BOOLEAN,
                label="Allow legacy fields",
                description=(
                    "ON by default. While on, the structured verifier fields "
                    "and the per-world allowed_imports list behave as before. "
                    "Turn OFF to opt into the new canonical mode: libraries "
                    "are a fixed blessed set — enumerated in the codegen "
                    "prompt and enforced by the AST gate — and the authoring "
                    "surface is minimal (notes + code + target apps). An "
                    "ABSENT value is treated as ON (legacy), so existing "
                    "worlds are never affected."
                ),
                default_value=True,
                required=False,
            ),
        ],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description=(
                    "What this criterion verifies, in plain English. The "
                    "human-readable description shown in the criteria list. "
                    "The structured fields and code below define how it is "
                    "checked; this field describes what is being checked."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="db_verifier_target_service_ids",
                field_type=TaskFieldType.SERVICE_MULTISELECT,
                label="Target database apps",
                description=(
                    "Which app services' database schemas to ground code "
                    "generation on. Leave empty to use all services on the "
                    "world. Scoping to the relevant app(s) keeps the schema "
                    "focused and avoids irrelevant tables."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="check_type",
                field_type=TaskFieldType.SELECT,
                label="Check Type",
                description=(
                    "The type of verification to perform. "
                    "'Existence Check' verifies a specific record exists with expected content. "
                    "'Guard (Negative Check)' fails if an unexpected record is found. "
                    "'Count Check' verifies the number of matching records. "
                    "'Content Match' checks that existing record content matches expectations."
                ),
                options=[
                    "Existence Check",
                    "Guard (Negative Check)",
                    "Count Check",
                    "Content Match",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="target_table",
                field_type=TaskFieldType.TEXT,
                label="Target Table",
                description=(
                    "The database table to query (e.g., 'Notes', 'invoices'). "
                    "Must match a table name from the database schema."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="target_record_id",
                field_type=TaskFieldType.TEXT,
                label="Target Record ID",
                description=(
                    "The specific record identifier to look up in the target table "
                    "For Guard checks, this can be a "
                    "comma-separated list of IDs that ARE allowed."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="target_record_label",
                field_type=TaskFieldType.TEXT,
                label="Target Record Label",
                description=(
                    "Human-readable label for the target record, used for clearer "
                    "verifier output messages. Not used in SQL queries."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_content",
                field_type=TaskFieldType.TEXTAREA,
                label="Expected Content",
                description=(
                    "What the matching record's content should contain or match. "
                    "For Existence Checks: content that should be present in the record. "
                    "For Guard checks: content pattern that should NOT appear on disallowed records."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="fallback_strategy",
                field_type=TaskFieldType.SELECT,
                label="Fallback Strategy",
                description=(
                    "Where to look for evidence when verifying. "
                    "'DB only' checks only the database tables. "
                    "'DB with trajectory fallback' checks the DB first, falls back to the "
                    "run trajectory if the table is empty. "
                    "'Trajectory only' checks only the agent's tool calls in the trajectory."
                ),
                options=[
                    "DB only",
                    "DB with trajectory fallback",
                    "Trajectory only",
                ],
                default_value="DB with trajectory fallback",
                required=False,
            ),
            TaskFieldSchema(
                field_id="generation_prompt",
                field_type=TaskFieldType.TEXTAREA,
                label="Additional Notes",
                description=(
                    "Optional free-text notes for anything not covered by the structured "
                    "fields above. Appended to the structured prompt when generating "
                    "verifier code. Also kept for reference."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="code",
                field_type=TaskFieldType.CODE,
                label="Verifier code",
                description=(
                    "Python code that defines def check(ctx) -> dict. Return "
                    '{"passed": bool, "details": str, "score": float?, "metrics": dict?}. '
                    'Optional "score" (float in [0, 1]) sets the verifier score '
                    "directly, e.g. for objective metrics like MCC; when omitted "
                    "the score is 1.0/0.0 from passed. "
                    "ctx exposes query_db, list_tables, has_table, "
                    "table_columns, table_row_count for database access, "
                    "plus read_text, "
                    "read_json, list_files, exists for filesystem access, "
                    "and final_answer and trajectory."
                ),
                default_value=(
                    "def check(ctx):\n"
                    '    """Verify the database state after the agent\'s actions.\n\n'
                    "    Database access:\n"
                    "      ctx.query_db(sql, params)  - execute SQL, returns list of tuples\n"
                    "      ctx.list_tables()          - all tables, lower-cased\n"
                    "      ctx.has_table(table)       - exists? case-insensitive\n"
                    "      ctx.table_columns(table)   - list column names\n"
                    "      ctx.table_row_count(table) - count rows in a table\n\n"
                    "    Filesystem access:\n"
                    "      ctx.read_text(path)        - read a snapshot file as text\n"
                    "      ctx.read_json(path)        - parse a snapshot file as JSON\n"
                    "      ctx.list_files(glob)       - list snapshot files matching glob\n"
                    "      ctx.final_answer           - agent's last message (str)\n\n"
                    '    Return: {"passed": bool, "details": str}\n'
                    '    """\n'
                    '    return {"passed": True, "details": ""}\n'
                ),
                required=True,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context or rationale for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="weight",
                field_type=TaskFieldType.NUMBER,
                label="Weight",
                description="Weight for scoring (default: 1.0)",
                default_value=1.0,
                required=False,
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.SELECT,
                label="Criterion Type",
                description="Category of what this criterion evaluates",
                options=[
                    "Objective Compliance",
                    "Expert Assessment",
                    "Process",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criterion_priority",
                field_type=TaskFieldType.SELECT,
                label="Criterion Priority",
                description="P0 = required for calibrating task accuracy / pass@. P1 = subjective, nice-to-have, or secondary check.",
                options=["P0", "P1"],
                required=True,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (0-10)",
                min_value=0,
                max_value=10,
                required=False,
            ),
            TaskFieldSchema(
                field_id="is_primary_objective",
                field_type=TaskFieldType.BOOLEAN,
                label="Is this a primary criterion?",
                description="Designates the importance of the criterion for reporting purposes.",
                default_value=True,
                required=True,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="ungradeable",
                field_type=TaskFieldType.BOOLEAN,
                label="Ungradeable",
                description=(
                    "True when this check reached no verdict. Normally the row "
                    "is an ERROR and carries no Score at all, so it cannot "
                    "enter an average. When the world lists the cause in "
                    "Ungradeable Causes Scored As Zero the row is OK and its "
                    "0.0 is a real grade. Filter on this to separate either "
                    "kind from a zero the check actually awarded."
                ),
            ),
            TaskFieldSchema(
                field_id="ungradeable_cause",
                field_type=TaskFieldType.TEXT,
                label="Ungradeable Cause",
                description=(
                    "Which of the closed set of causes applies, e.g. "
                    "all_databases_failed_to_load when the snapshot yielded no "
                    "tables, config_error when the check's own code was "
                    "rejected, no_verdict on a timeout or unparseable output."
                ),
            ),
            TaskFieldSchema(
                field_id="reason",
                field_type=TaskFieldType.TEXT,
                label="Ungradeable Reason",
                description=(
                    "Human-readable detail for an ungradeable row. Read this "
                    "when Ungradeable is true to see why the run produced no "
                    "grade."
                ),
            ),
            TaskFieldSchema(
                field_id="passed",
                field_type=TaskFieldType.BOOLEAN,
                label="Passed",
                description="Whether the verifier reported a pass.",
            ),
            TaskFieldSchema(
                field_id="details",
                field_type=TaskFieldType.TEXTAREA,
                label="Details",
                description="Explanation returned by the verifier.",
            ),
            TaskFieldSchema(
                field_id="metrics",
                field_type=TaskFieldType.JSON,
                label="Metrics",
                description="Optional structured metrics returned by the verifier.",
            ),
            TaskFieldSchema(
                field_id="stdout",
                field_type=TaskFieldType.TEXTAREA,
                label="Verifier stdout (last 4k)",
                description="Captured stdout from the verifier run.",
            ),
            TaskFieldSchema(
                field_id="stderr",
                field_type=TaskFieldType.TEXTAREA,
                label="Verifier stderr (last 4k)",
                description="Captured stderr from the verifier run.",
            ),
        ],
        max_concurrency=1,  # Serialize sandbox subprocesses.
    ),
    EvalIds.OUTPUT_LLM_WEIGHTED: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "criterion_type",
            "severity_level",
            "is_primary_objective",
            "tags",
        ],
        score_only_verifier_fields=["numerical_weight"],
        eval_id=EvalIds.OUTPUT_LLM_WEIGHTED,
        eval_impl=llm_judge_eval,
        helper_dependencies=[
            HelperIds.SNAPSHOT_DIFF,
            HelperIds.FINAL_ANSWER,
        ],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[
            TaskFieldSchema(
                field_id="occurrence_judging",
                field_type=TaskFieldType.BOOLEAN,
                label="Occurrence judging",
                description=(
                    "Judges each criterion 5 times and takes the majority; about 5x "
                    "the judge calls. Met means the described behaviour occurred, "
                    "whether or not it is desirable. Needs a GLM 5.3 Flash judge, "
                    "which checks the criterion element by element at temperature 0. "
                    "Criteria with either Database Files (.db) target are graded as usual."
                ),
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="report_extracted_value",
                field_type=TaskFieldType.BOOLEAN,
                label="Report extracted value",
                description=(
                    "The judge also reports the value the output gives for what each "
                    "criterion checks, saved on the criterion's result as "
                    "extracted_value (with Occurrence judging, the first value among "
                    "the majority votes; relayed verdicts carry the client's value). "
                    "The verdict and score do not use it. Results not judged with it "
                    "on have no extracted_value: criteria with either Database Files "
                    "(.db) target (graded as usual), auto-fails, verdicts carried "
                    "forward from a run graded without it, and relayed verdicts whose "
                    "prompts were collected without it."
                ),
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="judge_context_max_tokens",
                field_type=TaskFieldType.NUMBER,
                label="Judge Context Limit (tokens)",
                description=(
                    "Judge prompt size, in tokens, that files are fitted into. "
                    "Output and reference files share what is left after the "
                    "instructions, criterion and text answer, and are shortened to "
                    "fit; the text answer is not. Never exceeds the judge model's "
                    "context window less its max output tokens."
                ),
                default_value=1_000_000,
                required=False,
            ),
        ],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="What should be verified in the output?",
                required=True,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="weight",
                field_type=TaskFieldType.NUMBER,
                label="Weight",
                description="Weight for scoring (default: 1.0)",
                default_value=1.0,
                required=False,
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Editing an existing file",
                    "Editing an existing file - make no unrequested changes",
                    "Final Response",
                    "Tool Use",
                    "Extraction",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.SELECT,
                label="Criterion Type",
                description="Category of what this criterion evaluates",
                options=[
                    "Extraction",
                    "Reasoning",
                    "Process",
                    "Process/Extraction",
                    "Process/Reasoning",
                    "Style",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="severity_level",
                field_type=TaskFieldType.SELECT,
                label="Severity Level",
                description="Importance level for scoring (Critical: 8-10, Major: 4-7, Minor: 1-3)",
                options=["Critical", "Major", "Minor"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description=(
                    "Weight for scoring (-10 to 10). A negative weight is a "
                    "penalty: it subtracts when the criterion is met."
                ),
                min_value=-10,
                max_value=10,
                required=False,
            ),
            TaskFieldSchema(
                field_id="is_primary_objective",
                field_type=TaskFieldType.BOOLEAN,
                label="Is this a primary criterion?",
                description="Designates the importance of the criterion for reporting purposes.",
                default_value=True,
                required=True,
            ),
            TaskFieldSchema(
                field_id="autogen_source",
                field_type=TaskFieldType.TEXT,
                label="Autogen Source",
                description="Source of auto-generated verifiers",
                required=False,
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="artifacts_to_reference",
                field_type=TaskFieldType.ARTIFACT_MULTISELECT,
                label="Reference Artifacts",
                description="Select files to provide as context for grading",
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_file_type",
                field_type=TaskFieldType.SELECT,
                label="Grading Target",
                description=(
                    "Which sub-part of the output should be evaluated for this "
                    "criterion. The two database options differ in what evidence "
                    "the judge sees: 'Database Files (.db)' grades the FINAL "
                    "database state, and 'Database Files – Diff (.db)' grades what "
                    "changed between the pre-agent baseline and the final state. "
                    "Pick the diff only when the criterion needs change discovery "
                    "(e.g. 'nothing else was modified'); to find a record the agent "
                    "created and judge its content, use the final-state option."
                ),
                options=[
                    "All output (modified files and final message in console)",
                    "Final Answer Only (No Files)",
                    "Word Documents (.docx, .doc, .odt)",
                    "Text Files (.txt)",
                    "PDF Documents (.pdf)",
                    "Spreadsheets (.xlsx, .xls, .xlsm, .ods)",
                    "Presentations (.pptx, .ppt, .odp)",
                    "Python Files (.py)",
                    "JavaScript/TypeScript (.js, .ts, .jsx, .tsx)",
                    "Markdown (.md)",
                    "JSON/YAML (.json, .yaml, .yml)",
                    "Database Files (.db)",
                    "Database Files – Diff (.db)",
                    "Images (.png, .jpg, .jpeg, .webp)",
                ],
                default_value="All output (modified files and final message in console)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="hurdle",
                field_type=TaskFieldType.BOOLEAN,
                display_hidden=True,
                label="Hurdle",
                description=(
                    "When hurdle scoring is enabled, failing this criterion forces "
                    "the task score to zero. A negative-weight criterion fails "
                    "when the undesirable behavior occurs."
                ),
                default_value=False,
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade from LLM",
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation for the grade",
            ),
            TaskFieldSchema(
                field_id="evaluated_artifacts",
                field_type=TaskFieldType.TEXT,
                label="Evaluated Artifacts",
                description="Files that were evaluated for this criterion",
                required=False,
            ),
            TaskFieldSchema(
                field_id="judge_votes",
                field_type=TaskFieldType.JSON,
                label="Judge Votes",
                description="Vote counts when occurrence judging is on",
                required=False,
            ),
            TaskFieldSchema(
                field_id="extracted_value",
                field_type=TaskFieldType.TEXT,
                label="Extracted Value",
                description="Value the judge read when Report extracted value is on",
                required=False,
            ),
        ],
    ),
    EvalIds.OUTPUT_LLM_MULTI_REPRESENTATION: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "is_primary_objective",
            "tags",
        ],
        eval_id=EvalIds.OUTPUT_LLM_MULTI_REPRESENTATION,
        eval_impl=multi_representation_eval,
        helper_dependencies=[
            HelperIds.SNAPSHOT_DIFF,
            HelperIds.FINAL_ANSWER,
        ],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="What should be verified in the output?",
                required=True,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="weight",
                field_type=TaskFieldType.NUMBER,
                label="Weight",
                description="Weight for scoring (default: 1.0)",
                default_value=1.0,
                required=False,
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Editing an existing file",
                    "Editing an existing file - make no unrequested changes",
                    "Final Response",
                    "Tool Use",
                    "Extraction",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="is_primary_objective",
                field_type=TaskFieldType.BOOLEAN,
                label="Is this a primary criterion?",
                description="Designates the importance of the criterion for reporting purposes.",
                default_value=True,
                required=True,
            ),
            TaskFieldSchema(
                field_id="autogen_source",
                field_type=TaskFieldType.TEXT,
                label="Autogen Source",
                description="Source of auto-generated verifiers",
                required=False,
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="expected_file_type",
                field_type=TaskFieldType.SELECT,
                label="Grading Target",
                description=(
                    "Which sub-part of the output should be evaluated for this "
                    "criterion. The two database options differ in what evidence "
                    "the judge sees: 'Database Files (.db)' grades the FINAL "
                    "database state, and 'Database Files – Diff (.db)' grades what "
                    "changed between the pre-agent baseline and the final state. "
                    "Pick the diff only when the criterion needs change discovery "
                    "(e.g. 'nothing else was modified'); to find a record the agent "
                    "created and judge its content, use the final-state option."
                ),
                options=[
                    "All output (modified files and final message in console)",
                    "Final Answer Only (No Files)",
                    "Word Documents (.docx, .doc, .odt)",
                    "Text Files (.txt)",
                    "PDF Documents (.pdf)",
                    "Spreadsheets (.xlsx, .xls, .xlsm, .ods)",
                    "CSV Files (.csv)",
                    "Presentations (.pptx, .ppt, .odp)",
                    "Python Files (.py)",
                    "JavaScript/TypeScript (.js, .ts, .jsx, .tsx)",
                    "Markdown (.md)",
                    "JSON/YAML (.json, .yaml, .yml)",
                    "Database Files (.db)",
                    "Database Files – Diff (.db)",
                    "Images (.png, .jpg, .jpeg, .webp)",
                ],
                default_value="All output (modified files and final message in console)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="artifacts_to_reference",
                field_type=TaskFieldType.ARTIFACT_MULTISELECT_TRANSFORMED,
                label="Reference Artifacts",
                description="Select files to provide as context for grading. Each file can be expanded into multiple representations (text, image, PDF).",
                required=False,
            ),
            TaskFieldSchema(
                field_id="enable_visual_grading",
                field_type=TaskFieldType.BOOLEAN,
                label="Enable Visual Grading",
                description="Render the agent's output documents (docx, pdf, pptx, xlsx) as page images for the LLM judge. Enable this for criteria that evaluate visual properties like formatting, colors, page count, or layout.",
                default_value=False,
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="no_deliverable",
                field_type=TaskFieldType.BOOLEAN,
                label="No Deliverable",
                description=(
                    "True when the agent produced nothing of the required "
                    "kind. This is a real 0.0 and not an error, so keep these "
                    "in score averages; read the flag to separate 'produced "
                    "nothing' from 'produced something poor'."
                ),
            ),
            TaskFieldSchema(
                field_id="reason",
                field_type=TaskFieldType.TEXT,
                label="No Deliverable Reason",
                description="Which expected files or file type were missing.",
            ),
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade from LLM",
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation for the grade",
            ),
            TaskFieldSchema(
                field_id="evaluated_artifacts",
                field_type=TaskFieldType.TEXT,
                label="Evaluated Artifacts",
                description="Files that were evaluated for this criterion",
                required=False,
            ),
        ],
    ),
    EvalIds.OUTPUT_LLM_WEIGHTED_WITH_VLM: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "is_primary_objective",
        ],
        eval_id=EvalIds.OUTPUT_LLM_WEIGHTED_WITH_VLM,
        eval_impl=output_llm_weighted_with_vlm_eval,
        helper_dependencies=[
            HelperIds.SNAPSHOT_DIFF,
            HelperIds.FINAL_ANSWER,
        ],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="What should be verified in the output?",
                required=True,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (1-5)",
                min_value=1,
                max_value=5,
                required=False,
            ),
            TaskFieldSchema(
                field_id="is_primary_objective",
                field_type=TaskFieldType.BOOLEAN,
                label="Is this a primary criterion?",
                description="Designates the importance of the criterion for reporting purposes.",
                default_value=True,
                required=True,
            ),
            TaskFieldSchema(
                field_id="autogen_source",
                field_type=TaskFieldType.TEXT,
                label="Autogen Source",
                description="Source of auto-generated verifiers",
                required=False,
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="expected_file_type",
                field_type=TaskFieldType.SELECT,
                label="Grading Target",
                description=(
                    "Which sub-part of the output should be evaluated for this "
                    "criterion. The two database options differ in what evidence "
                    "the judge sees: 'Database Files (.db)' grades the FINAL "
                    "database state, and 'Database Files – Diff (.db)' grades what "
                    "changed between the pre-agent baseline and the final state. "
                    "Pick the diff only when the criterion needs change discovery "
                    "(e.g. 'nothing else was modified'); to find a record the agent "
                    "created and judge its content, use the final-state option."
                ),
                options=[
                    "All output (modified files and final message in console)",
                    "Final Answer Only (No Files)",
                    "Word Documents (.docx, .doc, .odt)",
                    "Text Files (.txt)",
                    "PDF Documents (.pdf)",
                    "Spreadsheets (.xlsx, .xls, .xlsm, .ods)",
                    "Presentations (.pptx, .ppt, .odp)",
                    "Python Files (.py)",
                    "JavaScript/TypeScript (.js, .ts, .jsx, .tsx)",
                    "Markdown (.md)",
                    "JSON/YAML (.json, .yaml, .yml)",
                    "Database Files (.db)",
                    "Database Files – Diff (.db)",
                    "Images (.png, .jpg, .jpeg, .webp)",
                ],
                default_value="All output (modified files and final message in console)",
                required=True,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade from LLM",
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation for the grade",
            ),
            TaskFieldSchema(
                field_id="evaluated_artifacts",
                field_type=TaskFieldType.TEXT,
                label="Evaluated Artifacts",
                description="Files that were evaluated for this criterion",
                required=False,
            ),
        ],
    ),
    EvalIds.KICAD_FIELD_CHECK: EvalDefn(
        eval_id=EvalIds.KICAD_FIELD_CHECK,
        eval_impl=kicad_field_check_eval,
        helper_dependencies=[],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select the KiCad field to verify",
                required=True,
                options=[
                    "Component Count",
                    "Component Count by Library",
                    "Component Exists",
                    "Component Value",
                    "Component Library ID",
                    "Component Footprint",
                    "Wire Count",
                    "Net Label Exists",
                    "Net Label Count",
                    "Unique Net Count",
                    "Power Symbol Count",
                    "Footprint Count",
                    "Footprint Exists",
                    "Track Count",
                    "Via Count",
                    "Zone Count",
                    "DRC Violation Count",
                    "DRC Error Count",
                    "DRC Warning Count",
                    "DRC Pass",
                    "ERC Violation Count",
                    "ERC Error Count",
                    "ERC Warning Count",
                    "ERC Pass",
                    "Export File Exists",
                    "Export File Count",
                    "Project Exists",
                    "Schematic File Exists",
                    "PCB File Exists",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected result (for boolean checks: true/false, for counts: number, for strings: text)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="project_name",
                field_type=TaskFieldType.TEXT,
                label="Project Name",
                description="KiCad project name filter (optional, filters by project directory)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="projects_base_path",
                field_type=TaskFieldType.TEXT,
                label="Projects Base Path",
                description="Override the snapshot path where KiCad project files are stored (e.g., '.apps_data/kicad' for BUA, '.apps_data/kicad_mcp/projects' for MCP). If omitted, both are tried automatically.",
                required=False,
            ),
            TaskFieldSchema(
                field_id="reference",
                field_type=TaskFieldType.TEXT,
                label="Reference Designator",
                description="Component/footprint reference (e.g., 'R1', 'U1', 'C3')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="lib_id",
                field_type=TaskFieldType.TEXT,
                label="Library ID",
                description="KiCad library symbol ID (e.g., 'Device:R', 'Connector:Conn_01x04')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="net_name",
                field_type=TaskFieldType.TEXT,
                label="Net Name",
                description="Net label name to check (e.g., 'VCC', 'GND', 'CLK')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="file_path",
                field_type=TaskFieldType.TEXT,
                label="Export File Path",
                description="Path relative to exports/ (e.g., 'gerber/board.gbr')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="export_directory",
                field_type=TaskFieldType.TEXT,
                label="Export Directory",
                description="Export subdirectory to count files in (e.g., 'gerber', 'bom', 'pdf')",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The actual value found",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected value",
            ),
            TaskFieldSchema(
                field_id="field_checked",
                field_type=TaskFieldType.TEXT,
                label="Field Checked",
                description="Which field was verified",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.BOOLEAN,
                label="Matches",
                description="Whether actual matches expected",
            ),
        ],
    ),
    EvalIds.KICAD_LVS_CHECK: EvalDefn(
        eval_id=EvalIds.KICAD_LVS_CHECK,
        eval_impl=kicad_lvs_check_eval,
        helper_dependencies=[],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="strict_mode",
                field_type=TaskFieldType.BOOLEAN,
                label="Strict Mode",
                description="If true, fail on any LVS mismatch. If false, only fail on errors.",
                required=False,
            ),
            TaskFieldSchema(
                field_id="project_name",
                field_type=TaskFieldType.TEXT,
                label="Project Name",
                description="Optional project name filter",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="passes",
                field_type=TaskFieldType.BOOLEAN,
                label="Passes",
                description="Whether LVS check passed",
            ),
            TaskFieldSchema(
                field_id="mismatch_count",
                field_type=TaskFieldType.TEXT,
                label="Mismatch Count",
                description="Number of LVS mismatches",
            ),
            TaskFieldSchema(
                field_id="mismatches",
                field_type=TaskFieldType.TEXT,
                label="Mismatches",
                description="Description of mismatches found",
            ),
        ],
    ),
    EvalIds.KICAD_ROUTING_COMPLETENESS: EvalDefn(
        eval_id=EvalIds.KICAD_ROUTING_COMPLETENESS,
        eval_impl=kicad_routing_completeness_eval,
        helper_dependencies=[],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="min_completion",
                field_type=TaskFieldType.TEXT,
                label="Minimum Completion",
                description="Minimum routing completion fraction (0-1, default 0.95)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="project_name",
                field_type=TaskFieldType.TEXT,
                label="Project Name",
                description="Optional project name filter",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="routing_percentage",
                field_type=TaskFieldType.TEXT,
                label="Routing %",
                description="Percentage of nets that are routed",
            ),
            TaskFieldSchema(
                field_id="unrouted_nets",
                field_type=TaskFieldType.TEXT,
                label="Unrouted Nets",
                description="Names of unrouted nets",
            ),
            TaskFieldSchema(
                field_id="total_nets",
                field_type=TaskFieldType.TEXT,
                label="Total Nets",
                description="Total number of nets in the design",
            ),
        ],
    ),
    EvalIds.KICAD_DRC_JLCPCB: EvalDefn(
        eval_id=EvalIds.KICAD_DRC_JLCPCB,
        eval_impl=kicad_drc_jlcpcb_eval,
        helper_dependencies=[],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="max_errors",
                field_type=TaskFieldType.TEXT,
                label="Max Errors",
                description="Maximum allowed DRC errors (default 0)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="max_warnings",
                field_type=TaskFieldType.TEXT,
                label="Max Warnings",
                description="Maximum allowed DRC warnings (optional)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="project_name",
                field_type=TaskFieldType.TEXT,
                label="Project Name",
                description="Optional project name filter",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="passes",
                field_type=TaskFieldType.BOOLEAN,
                label="Passes",
                description="Whether DRC passed",
            ),
            TaskFieldSchema(
                field_id="error_count",
                field_type=TaskFieldType.TEXT,
                label="Error Count",
                description="Number of DRC errors",
            ),
            TaskFieldSchema(
                field_id="warning_count",
                field_type=TaskFieldType.TEXT,
                label="Warning Count",
                description="Number of DRC warnings",
            ),
            TaskFieldSchema(
                field_id="violations_summary",
                field_type=TaskFieldType.TEXT,
                label="Violations",
                description="Summary of DRC violations",
            ),
        ],
    ),
    EvalIds.KICAD_LAYOUT_QUALITY: EvalDefn(
        eval_id=EvalIds.KICAD_LAYOUT_QUALITY,
        eval_impl=kicad_layout_quality_eval,
        helper_dependencies=[],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="metric",
                field_type=TaskFieldType.SELECT,
                label="Quality Metric",
                description="Which layout quality metric to evaluate",
                required=True,
                options=[
                    "total_trace_length",
                    "via_count",
                    "board_area_utilization",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Target Value",
                description="Target value for the metric (numeric)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="comparison_operator",
                field_type=TaskFieldType.SELECT,
                label="Comparison",
                description="How to compare: lte (lower is better), gte (higher is better), within_range",
                required=False,
                options=["lte", "gte", "within_range"],
            ),
            TaskFieldSchema(
                field_id="project_name",
                field_type=TaskFieldType.TEXT,
                label="Project Name",
                description="Optional project name filter",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="Measured metric value",
            ),
            TaskFieldSchema(
                field_id="meets_target",
                field_type=TaskFieldType.BOOLEAN,
                label="Meets Target",
                description="Whether the metric meets the target",
            ),
        ],
    ),
    EvalIds.KICAD_SPICE_CHECK: EvalDefn(
        eval_id=EvalIds.KICAD_SPICE_CHECK,
        eval_impl=kicad_spice_check_eval,
        helper_dependencies=[],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="node_name",
                field_type=TaskFieldType.TEXT,
                label="Node Name",
                description="SPICE node to check, e.g. 'V(vout)', 'I(R1)'",
                required=True,
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="Expected numeric value at the node",
                required=True,
            ),
            TaskFieldSchema(
                field_id="tolerance_percent",
                field_type=TaskFieldType.TEXT,
                label="Tolerance %",
                description="Acceptable tolerance as percentage (default 5)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="project_name",
                field_type=TaskFieldType.TEXT,
                label="Project Name",
                description="Optional project name filter",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="Simulated value at the node",
            ),
            TaskFieldSchema(
                field_id="within_tolerance",
                field_type=TaskFieldType.BOOLEAN,
                label="Within Tolerance",
                description="Whether actual is within tolerance of expected",
            ),
            TaskFieldSchema(
                field_id="simulation_type",
                field_type=TaskFieldType.TEXT,
                label="Simulation Type",
                description="Type of SPICE simulation run",
            ),
        ],
    ),
    EvalIds.FREECAD_FIELD_CHECK: EvalDefn(
        eval_id=EvalIds.FREECAD_FIELD_CHECK,
        eval_impl=freecad_field_check_eval,
        helper_dependencies=[],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select the FreeCAD field to verify",
                required=True,
                options=[
                    "Project Exists",
                    "Document Label",
                    "Object Count",
                    "Object Count by Type",
                    "Boolean Operation Count",
                    "Object Exists",
                    "Object Type",
                    "Object Label",
                    "Has Boolean Operation",
                    "Has Fillet or Chamfer",
                    "Object Property Value",
                    "Object Dependency Count",
                    "Object Length",
                    "Object Width",
                    "Object Height",
                    "Object Radius",
                    "Export File Exists",
                    "Export File Count",
                    "STEP Export Exists",
                    "STL Export Exists",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected result (for boolean checks: true/false, for counts: number, for dimensions: value in mm)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="project_name",
                field_type=TaskFieldType.TEXT,
                label="Project Name",
                description="FreeCAD project name filter (optional, matches against .FCStd filenames)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="projects_base_path",
                field_type=TaskFieldType.TEXT,
                label="Projects Base Path",
                description="Override the snapshot path where FreeCAD project files are stored (e.g., '.apps_data/freecad' for BUA, '.apps_data/freecad_mcp/projects' for MCP). If omitted, both are tried automatically.",
                required=False,
            ),
            TaskFieldSchema(
                field_id="object_name",
                field_type=TaskFieldType.TEXT,
                label="Object Name",
                description="Name of the FreeCAD object (e.g., 'Base', 'Hole1', 'Bracket')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="object_type",
                field_type=TaskFieldType.TEXT,
                label="Object Type",
                description="FreeCAD object type to count (e.g., 'Part::Box', 'Part::Cylinder', 'Part::Cut')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="property_name",
                field_type=TaskFieldType.TEXT,
                label="Property Name",
                description="Name of the FreeCAD property to read (e.g., 'Length', 'Width', 'Height', 'Radius')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="operation_type",
                field_type=TaskFieldType.SELECT,
                label="Boolean Operation Type",
                description="Type of boolean operation to check for",
                options=["Fuse", "Cut", "Common"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="file_path",
                field_type=TaskFieldType.TEXT,
                label="Export File Path",
                description="Path relative to exports/ (e.g., 'step/bracket.step')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="export_directory",
                field_type=TaskFieldType.TEXT,
                label="Export Directory",
                description="Export subdirectory to count files in (e.g., 'step', 'stl', 'obj', 'iges')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tolerance",
                field_type=TaskFieldType.NUMBER,
                label="Tolerance",
                description="Allowed difference for decimal comparisons (default: 0.01 mm)",
                default_value=0.01,
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The actual value found",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected value",
            ),
            TaskFieldSchema(
                field_id="field_checked",
                field_type=TaskFieldType.TEXT,
                label="Field Checked",
                description="Which field was verified",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.BOOLEAN,
                label="Matches",
                description="Whether actual matches expected",
            ),
        ],
    ),
    EvalIds.JENKINS_FIELD_CHECK: EvalDefn(
        eval_id=EvalIds.JENKINS_FIELD_CHECK,
        eval_impl=jenkins_field_check_eval,
        helper_dependencies=[],
        eval_types=[EvalType.PROGRAMMATIC],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="field_to_check",
                field_type=TaskFieldType.SELECT,
                label="What to Check",
                description="Select the Jenkins field to verify",
                required=True,
                options=[
                    "Job Exists",
                    "Job Count",
                    "Job Type",
                    "Job Disabled",
                    "Pipeline Script Contains",
                    "Build Exists",
                    "Build Result",
                    "Build Count",
                    "Build Console Contains",
                    "Stage Exists",
                    "Stage Result",
                    "Stage Count",
                    "All Stages Passed",
                    "Plugin Installed",
                    "Plugin Enabled",
                    "Plugin Count",
                    "Plugin Version",
                    "User Exists",
                    "User Count",
                    "User Full Name",
                    "Credential Exists",
                    "Credential Type",
                    "Node Exists",
                    "Node Executors",
                    "Node Count",
                    "View Exists",
                    "View Contains Job",
                    "View Count",
                    "Config Value",
                    "SCM Configured",
                    "SCM URL",
                    "Trigger Exists",
                    "Trigger Schedule",
                    "Publisher Exists",
                ],
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected result (for boolean checks: true/false, for counts: number, for strings: text)",
                required=True,
            ),
            TaskFieldSchema(
                field_id="job_name",
                field_type=TaskFieldType.TEXT,
                label="Job Name",
                description="Jenkins job or pipeline name (e.g., 'My Pipeline')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="build_number",
                field_type=TaskFieldType.TEXT,
                label="Build Number",
                description="Build number (e.g., '1', '2')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="stage_name",
                field_type=TaskFieldType.TEXT,
                label="Stage Name",
                description="Pipeline stage name (e.g., 'Build', 'Test', 'Deploy')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="plugin_name",
                field_type=TaskFieldType.TEXT,
                label="Plugin Name",
                description="Plugin short name (e.g., 'greenballs', 'git', 'workflow-aggregator')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="user_id",
                field_type=TaskFieldType.TEXT,
                label="User ID",
                description="Jenkins user ID (e.g., 'admin', 'developer')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="credential_id",
                field_type=TaskFieldType.TEXT,
                label="Credential ID",
                description="Jenkins credential ID",
                required=False,
            ),
            TaskFieldSchema(
                field_id="node_name",
                field_type=TaskFieldType.TEXT,
                label="Node Name",
                description="Jenkins node/agent name (e.g., 'built-in', 'linux-agent-1')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="view_name",
                field_type=TaskFieldType.TEXT,
                label="View Name",
                description="Jenkins view name (e.g., 'All', 'My View')",
                required=False,
            ),
            TaskFieldSchema(
                field_id="config_key",
                field_type=TaskFieldType.SELECT,
                label="Config Key",
                description="Global config key to check",
                options=[
                    "security_realm",
                    "authorization_strategy",
                    "num_executors",
                    "use_security",
                    "csrf_enabled",
                    "primary_view",
                    "system_message",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="trigger_type",
                field_type=TaskFieldType.SELECT,
                label="Trigger Type",
                description="Build trigger type",
                options=["cron", "scm_poll", "upstream", "github_push"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="publisher_type",
                field_type=TaskFieldType.SELECT,
                label="Publisher Type",
                description="Post-build action type",
                options=[
                    "email",
                    "archive_artifacts",
                    "junit",
                    "downstream",
                    "fingerprint",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_text",
                field_type=TaskFieldType.TEXT,
                label="Expected Text",
                description="Text to search for in console output or pipeline script",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="actual_value",
                field_type=TaskFieldType.TEXT,
                label="Actual Value",
                description="The actual value found",
            ),
            TaskFieldSchema(
                field_id="expected_value",
                field_type=TaskFieldType.TEXT,
                label="Expected Value",
                description="The expected value",
            ),
            TaskFieldSchema(
                field_id="field_checked",
                field_type=TaskFieldType.TEXT,
                label="Field Checked",
                description="Which field was verified",
            ),
            TaskFieldSchema(
                field_id="matches",
                field_type=TaskFieldType.BOOLEAN,
                label="Matches",
                description="Whether actual matches expected",
            ),
        ],
    ),
    EvalIds.PLAYGROUND_SNAPSHOT_VERIFIER: EvalDefn(
        eval_id=EvalIds.PLAYGROUND_SNAPSHOT_VERIFIER,
        eval_impl=playground_snapshot_verifier_eval,
        helper_dependencies=[],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="snapshot_prefix",
                field_type=TaskFieldType.TEXT,
                label="Snapshot S3 Prefix",
                description="S3 prefix for golden snapshots",
                default_value="s3://rl-studio-snapshots-prod/playgrounds/",
                required=True,
            ),
            TaskFieldSchema(
                field_id="file",
                field_type=TaskFieldType.TEXT,
                label="Snapshot ID",
                description="Golden snapshot identifier (appended to prefix above)",
                placeholder="e.g. abc123",
                required=True,
            ),
            TaskFieldSchema(
                field_id="playground_number",
                field_type=TaskFieldType.NUMBER,
                label="Playground Number",
                description="Playground index/identifier for tracking (optional)",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade",
            ),
            TaskFieldSchema(
                field_id="reason",
                field_type=TaskFieldType.TEXTAREA,
                label="Reason",
                description="Explanation for the judgment",
            ),
            TaskFieldSchema(
                field_id="table_verdicts",
                field_type=TaskFieldType.TEXTAREA,
                label="Table Verdicts",
                description="Per-table LLM classifications (noise/task_incomplete/unwanted_mutation)",
            ),
            TaskFieldSchema(
                field_id="playground_number",
                field_type=TaskFieldType.NUMBER,
                label="Playground Number",
                description="Configured playground number (echo)",
            ),
            TaskFieldSchema(
                field_id="file",
                field_type=TaskFieldType.TEXT,
                label="File",
                description="Configured file path (echo)",
            ),
        ],
        verifier_doc="Task-aware snapshot judge. Each differing table gets its own parallel LLM "
        "call with the task description, classifying diffs as noise, task_incomplete, or "
        "unwanted_mutation. An aggregation call produces a plain-English verdict for annotator review.",
    ),
    # DB Diff LLM Judge - evaluates database changes against criteria
    EvalIds.DB_DIFF_LLM: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "criterion_type",
            "tags",
        ],
        eval_id=EvalIds.DB_DIFF_LLM,
        eval_impl=db_diff_llm_eval,
        helper_dependencies=[HelperIds.DB_DIFF],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[
            TaskFieldSchema(
                field_id="json_id_field",
                field_type=TaskFieldType.TEXT,
                label="JSON ID Field",
                description="Field name used as row identity when diffing JSON arrays (e.g. 'course_name'). Leave blank for auto-detection.",
                required=False,
            ),
            TaskFieldSchema(
                field_id="diff_all_types",
                field_type=TaskFieldType.BOOLEAN,
                label="Diff All Data Types",
                description="If enabled, diffs all data source types (SQLite, SQL dumps, JSON) in parallel. If disabled, diffs SQLite files and SQL dumps, and reads JSON data files only when neither is present.",
                default_value=True,
                required=False,
            ),
            TaskFieldSchema(
                field_id="max_prompt_chars",
                field_type=TaskFieldType.NUMBER,
                label="Max Prompt Characters",
                description="Character budget for the judge prompt. Above it, the diff uses a compact format and then fewer rows per table. The default (900,000) fits every frontier model; lower it for a smaller judge, such as a 200K-token model.",
                default_value=900_000,
                min_value=10_000,
                required=False,
            ),
        ],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="What database changes should be verified? Describe the expected changes.",
                required=True,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Editing an existing file",
                    "Editing an existing file - make no unrequested changes",
                    "Final Response",
                    "Tool Use",
                    "Extraction",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.SELECT,
                label="Criterion Type",
                description="Category of what this criterion evaluates",
                options=[
                    "Objective Compliance",
                    "Expert Assessment",
                    "Process",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (0-10)",
                min_value=0,
                max_value=10,
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade from LLM",
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation for the grade",
            ),
            TaskFieldSchema(
                field_id="db_diff_summary",
                field_type=TaskFieldType.TEXTAREA,
                label="Database Diff Summary",
                description="Summary of database changes evaluated",
            ),
        ],
        verifier_doc="Evaluates database changes between initial and final snapshots "
        "against specified criteria using an LLM judge. Auto-detects database type "
        "(SQLite .db files, MySQL/MariaDB/PostgreSQL SQL dumps, or JSON data files) "
        "and provides structured diff output including rows added, deleted, and modified.",
    ),
    # DB Diff LLM Tools Judge - tool-augmented evaluation for large database diffs
    EvalIds.DB_DIFF_LLM_TOOLS: EvalDefn(
        eval_id=EvalIds.DB_DIFF_LLM_TOOLS,
        eval_impl=db_diff_llm_tools_eval,
        helper_dependencies=[HelperIds.DB_DIFF],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[
            TaskFieldSchema(
                field_id="json_id_field",
                field_type=TaskFieldType.TEXT,
                label="JSON ID Field",
                description="Field name used as row identity when diffing JSON arrays (e.g. 'course_name'). Leave blank for auto-detection.",
                required=False,
            ),
            TaskFieldSchema(
                field_id="diff_all_types",
                field_type=TaskFieldType.BOOLEAN,
                label="Diff All Data Types",
                description="If enabled, diffs all data source types (SQLite, SQL dumps, JSON) in parallel. If disabled, diffs SQLite files and SQL dumps, and reads JSON data files only when neither is present.",
                default_value=True,
                required=False,
            ),
        ],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="What database changes should be verified? Describe the expected changes.",
                required=True,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade from LLM",
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation for the grade",
            ),
            TaskFieldSchema(
                field_id="db_diff_summary",
                field_type=TaskFieldType.TEXTAREA,
                label="Database Diff Summary",
                description="Summary of database changes evaluated",
            ),
        ],
        verifier_doc="Tool-augmented version of db_diff_llm that handles large database diffs. "
        "Instead of dumping the entire diff into the prompt, gives the LLM tools to "
        "lazily explore the diff data (inspect tables, get rows, run Python). "
        "Supports SQLite, SQL dumps, and JSON data files. "
        "Same API as db_diff_llm — same criteria config, same output fields.",
    ),
    # Baseline-free twin of db_diff_llm_tools: same criteria and output ids,
    # evidence is the final database (SNAPSHOT_DBS) instead of a diff. Swapping
    # the eval config migrates every verifier under it.
    EvalIds.DB_STATE_LLM_TOOLS: EvalDefn(
        eval_id=EvalIds.DB_STATE_LLM_TOOLS,
        eval_impl=db_state_llm_tools_eval,
        # The whole point: no HelperIds.DB_DIFF, so no baseline is needed.
        helper_dependencies=[HelperIds.SNAPSHOT_DBS],
        eval_types=[EvalType.LLM_JUDGE],
        # Diff-only fields are omitted. A swapped config may still carry them
        # as inert keys.
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="What should the final database state contain? Describe the record(s) to look for and what must be true of them.",
                required=True,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description="Weight for scoring (0-10)",
                min_value=0,
                max_value=10,
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade from LLM",
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation for the grade",
            ),
            # Same field_id as the diff judge: views, exports, and scoring key
            # on it. Only the label and description change.
            TaskFieldSchema(
                field_id="db_diff_summary",
                field_type=TaskFieldType.TEXTAREA,
                label="Database State Summary",
                description="Summary of the final database state evaluated",
            ),
        ],
        verifier_doc="Baseline-free twin of db_diff_llm_tools: judges the FINAL database "
        "state instead of a baseline-vs-final diff. Same criteria config and same output "
        "fields, so an eval config can be swapped onto it without touching any verifier. "
        "Gives the LLM tools to lazily explore the databases (list/inspect tables, page "
        "rows, literal substring search, one read-only SQL statement). Because it never "
        "sees a before-state it cannot prove the agent CAUSED the state — author criteria "
        "that are false on the pristine seed.",
    ),
    # App-state analog of output_llm_difficulty_weighted: Low/Medium/High plus
    # difficulty_weighted_average. Judged by db_diff_llm_tools so large diffs
    # are explored instead of inlined.
    EvalIds.DB_DIFF_LLM_DIFFICULTY_WEIGHTED: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
        ],
        eval_id=EvalIds.DB_DIFF_LLM_DIFFICULTY_WEIGHTED,
        eval_impl=db_diff_llm_tools_eval,
        helper_dependencies=[HelperIds.DB_DIFF],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[
            TaskFieldSchema(
                field_id="json_id_field",
                field_type=TaskFieldType.TEXT,
                label="JSON ID Field",
                description="Field name used as row identity when diffing JSON arrays (e.g. 'course_name'). Leave blank for auto-detection.",
                required=False,
            ),
            TaskFieldSchema(
                field_id="diff_all_types",
                field_type=TaskFieldType.BOOLEAN,
                label="Diff All Data Types",
                description="If enabled, diffs all data source types (SQLite, SQL dumps, JSON) in parallel. If disabled, diffs SQLite files and SQL dumps, and reads JSON data files only when neither is present.",
                default_value=True,
                required=False,
            ),
        ],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="What database changes should be verified? Describe the expected changes.",
                required=True,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="difficulty",
                field_type=TaskFieldType.SELECT,
                label="Difficulty",
                description="Expert-assigned difficulty for this criterion. Drives weighting under the Difficulty Weighted Average scoring method (default: Low=1, Medium=3, High=5).",
                options=["Low", "Medium", "High"],
                default_value="Medium",
                required=True,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade from LLM",
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Explanation for the grade",
            ),
            TaskFieldSchema(
                field_id="db_diff_summary",
                field_type=TaskFieldType.TEXTAREA,
                label="Database Diff Summary",
                description="Summary of database changes evaluated",
            ),
        ],
        verifier_doc="Difficulty-weighted, tool-augmented app-state verifier. Evaluates database "
        "changes between initial and final snapshots against specified criteria using the "
        "db_diff_llm_tools judge, which lazily explores the diff via tools instead of inlining the "
        "whole thing into the prompt (avoids context-limit errors on large diffs), and exposes a "
        "Low/Medium/High difficulty field for the difficulty_weighted_average scoring method. The "
        'app-state analog of output_llm_difficulty_weighted ("Doc Eval").',
    ),
    EvalIds.BROWSECOMP_JUDGE_2: EvalDefn(
        eval_id=EvalIds.BROWSECOMP_JUDGE_2,
        eval_impl=browsecomp_judge_2_eval,
        helper_dependencies=[],
        # Only these task custom_fields are forwarded in the grading-config
        # payload (the full BrowseComp custom_fields blob averages ~38 KB).
        task_field_dependencies=["expected_answer"],
        task_field_dependency_config_fields=["answer_field_id", "variants_field_id"],
        eval_types=[EvalType.LLM_JUDGE],
        # World-level grader knobs (all optional). The model comes from the
        # LLM judge selected for the grading run.
        eval_config_fields=[
            TaskFieldSchema(
                field_id="temperature",
                field_type=TaskFieldType.NUMBER,
                label="Temperature",
                description="Judge sampling temperature (default 0.2)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="max_tokens",
                field_type=TaskFieldType.NUMBER,
                label="Max Tokens",
                description="Judge max output tokens (default 8192)",
                required=False,
            ),
            TaskFieldSchema(
                field_id="answer_field_id",
                field_type=TaskFieldType.TEXT,
                label="Answer Task Field",
                description=(
                    "Task field holding the correct answer. Unset: expected_answer."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="variants_field_id",
                field_type=TaskFieldType.TEXT,
                label="Accepted Variants Task Field",
                description=(
                    "Task field holding other answers that also count as correct (a list, "
                    "or one per line). Unset: only expected_answer counts."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="answer_marker",
                field_type=TaskFieldType.TEXT,
                label="Answer Marker",
                description=(
                    "Grade only the first line after the last occurrence of this marker in "
                    "the final message (e.g. 'Final answer:'), so the answer must be on one "
                    "line after the marker. Unset: the whole message is graded."
                ),
                required=False,
            ),
        ],
        # Ground truth is the task's expected_answer, so one world-level
        # verifier covers every task.
        verifier_config_fields=[],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="extracted_final_answer",
                field_type=TaskFieldType.TEXT,
                label="Extracted Final Answer",
                description="Final answer extracted from the model response by the judge",
            ),
            TaskFieldSchema(
                field_id="reasoning",
                field_type=TaskFieldType.TEXTAREA,
                label="Reasoning",
                description="Judge's reasoning for the correctness determination",
            ),
            TaskFieldSchema(
                field_id="correct",
                field_type=TaskFieldType.TEXT,
                label="Correct",
                description="'yes' if the response matches the correct answer (expected_answer or the configured Answer Task Field) or a configured accepted variant, 'no' otherwise",
            ),
            TaskFieldSchema(
                field_id="grader_model",
                field_type=TaskFieldType.TEXT,
                label="Grader Model",
                description="The judge model actually used for this grade",
            ),
            TaskFieldSchema(
                field_id="is_alias_claim",
                field_type=TaskFieldType.BOOLEAN,
                label="Is Alias Claim",
                description="True if the judge scored this correct by treating the "
                "response's answer as a nickname/alias of expected_answer",
            ),
            TaskFieldSchema(
                field_id="alias_evidence_quote",
                field_type=TaskFieldType.TEXTAREA,
                label="Alias Evidence Quote",
                description="Verbatim quote the judge cited as evidence for the alias "
                "claim, empty if is_alias_claim is false",
            ),
            TaskFieldSchema(
                field_id="alias_evidence_url",
                field_type=TaskFieldType.URL,
                label="Alias Evidence URL",
                description="Source URL for alias_evidence_quote, empty if "
                "is_alias_claim is false",
            ),
        ],
        verifier_doc="Grades a BrowseComp response against the task's `expected_answer` "
        "custom field, or the field named by Answer Task Field (read at grade time — "
        "no per-task verifier values), using the delivery grader prompt/rules: name-equivalence tolerance and multi-part answer "
        "sets (';'-joined, all parts required). Intended as a single WORLD-LEVEL verifier so every task in the "
        "world is graded with no per-task setup. Uses the LLM judge model selected for the grading run.",
    ),
    # ========================================================================
    # PPTX STYLE VERIFIER
    # ========================================================================
    EvalIds.PPTX_STYLE_VERIFIER: EvalDefn(
        eval_id=EvalIds.PPTX_STYLE_VERIFIER,
        eval_impl=pptx_style_verifier_eval,
        helper_dependencies=[HelperIds.SNAPSHOT_DIFF],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="pptx_style_criteria",
                field_type=TaskFieldType.SUBSCHEMA_LIST,
                label="Style Criteria",
                description="List of style criteria to evaluate on the PPTX deck.",
                subschema=[
                    TaskFieldSchema(
                        field_id="criteria_name",
                        field_type=TaskFieldType.TEXT,
                        label="Criteria Name",
                        description="Unique identifier for this criterion (e.g., 'font_consistency')",
                        required=True,
                    ),
                    TaskFieldSchema(
                        field_id="criteria_prompt",
                        field_type=TaskFieldType.TEXTAREA,
                        label="Criteria Prompt",
                        description="LLM judge prompt describing what to evaluate for this criterion",
                        required=True,
                    ),
                    TaskFieldSchema(
                        field_id="judge_mode",
                        field_type=TaskFieldType.SELECT,
                        label="Judge Mode",
                        description="Whether to judge using extracted text metadata or rendered slide images",
                        options=["text", "image"],
                        required=True,
                    ),
                    TaskFieldSchema(
                        field_id="criteria_scope",
                        field_type=TaskFieldType.SELECT,
                        label="Criteria Scope",
                        description="Whether this criterion applies to the whole deck or per-slide",
                        options=["deck", "slide"],
                        required=True,
                    ),
                    TaskFieldSchema(
                        field_id="criteria_tag",
                        field_type=TaskFieldType.SELECT,
                        label="Criteria Tag",
                        description="Category tag for this criterion",
                        options=["style", "output_correctness", "work_product"],
                        required=True,
                    ),
                    TaskFieldSchema(
                        field_id="judge_prompt",
                        field_type=TaskFieldType.TEXTAREA,
                        label="Judge System Prompt",
                        description="Optional system prompt prefix for additional judge context",
                        required=False,
                    ),
                ],
                required=True,
            ),
            TaskFieldSchema(
                field_id="agent_result_path",
                field_type=TaskFieldType.TEXT,
                label="Agent Result Path",
                description="Path to the PPTX file in the snapshot (auto-detected if not set)",
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="detailed_results",
                field_type=TaskFieldType.JSON,
                label="Detailed Results",
                description="Nested per-criterion results with scores and rationales",
            ),
            TaskFieldSchema(
                field_id="deck_score",
                field_type=TaskFieldType.NUMBER,
                label="Deck Score",
                description="Average score across deck-scoped criteria",
            ),
            TaskFieldSchema(
                field_id="slide_average",
                field_type=TaskFieldType.NUMBER,
                label="Slide Average",
                description="Average of per-slide scores",
            ),
            TaskFieldSchema(
                field_id="final_score",
                field_type=TaskFieldType.NUMBER,
                label="Final Score",
                description="Aggregated final score",
            ),
            TaskFieldSchema(
                field_id="criteria_count",
                field_type=TaskFieldType.NUMBER,
                label="Criteria Count",
                description="Total number of criteria evaluated",
            ),
            TaskFieldSchema(
                field_id="slide_count",
                field_type=TaskFieldType.NUMBER,
                label="Slide Count",
                description="Number of slides in the deck",
            ),
        ],
    ),
    EvalIds.CAD_LLM_JUDGE: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "is_primary_objective",
            "tags",
        ],
        eval_id=EvalIds.CAD_LLM_JUDGE,
        eval_impl=cad_llm_judge_eval,
        reads_golden_snapshots=True,
        # Reads the final snapshot zip directly: the snapshot-diff helper drops
        # CAD extensions, so a diff-fed judge would never see the deliverable.
        helper_dependencies=[],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[
            TaskFieldSchema(
                field_id="ungradeable_soft_causes",
                field_type=TaskFieldType.MULTISELECT,
                label="Ungradeable Causes Scored As Zero",
                description=(
                    "Causes this world will accept as a scored 0.0 rather than "
                    "a voided grading run. Empty by default, which keeps every "
                    "cause fatal. Most scoring methods refuse to score a run "
                    "containing an errored verifier, so one criterion that "
                    "reached no verdict discards every other verifier's grade "
                    "in the same rubric. List a cause here when failing that "
                    "one criterion is more honest than losing the whole grade."
                ),
                required=False,
                options=list(_CAD_LLM_JUDGE_UNGRADEABLE_CAUSES),
                default_value=[],
            ),
            TaskFieldSchema(
                field_id="max_files_in_prompt",
                field_type=TaskFieldType.NUMBER,
                label="Max CAD Files In Prompt",
                description=(
                    "How many discovered CAD files are digested into the judge "
                    "prompt. Files beyond the cap are listed to the judge as "
                    "skipped rather than silently dropped. Agent-authored files "
                    "sort ahead of files identical to the initial snapshot."
                ),
                default_value=_CAD_LLM_JUDGE_DEFAULT_MAX_FILES,
                required=False,
            ),
            TaskFieldSchema(
                field_id="planner_model",
                field_type=TaskFieldType.TEXT,
                label="Probe Planner Model",
                description=(
                    "Model for the probe-planning call (criteria + evidence "
                    "index → probe invocations from the fixed catalog). Unset "
                    "uses the judge model."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="probe_budget",
                field_type=TaskFieldType.NUMBER,
                label="Planned Probe Budget",
                description=(
                    "How many planner-requested probes may run on top of the "
                    "standard measurement battery. Requests beyond the budget "
                    "become visible failures rather than running."
                ),
                default_value=_CAD_LLM_JUDGE_DEFAULT_PROBE_BUDGET,
                required=False,
            ),
        ],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description=(
                    "What should be verified in the CAD deliverable? Evidence "
                    "spans digests, measured geometry (OCCT/mesh probes) and "
                    "rendered views; criteria needing a CAD-kernel recompute "
                    "or simulation results return 'unverifiable'."
                ),
                required=True,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="criterion_definitions",
                field_type=TaskFieldType.SUBSCHEMA_LIST,
                label="Structured Criterion Definitions",
                description=(
                    "Optional criterion list: each entry requires a unique "
                    "criterion_id, criterion text, and a boolean critical flag. "
                    "A failed critical criterion zeroes the score; a critical "
                    "criterion the judge cannot verify voids the grade as a "
                    "config_error (softenable to a scored 0.0). Unset keeps "
                    "the free-form criteria contract. With a weight on every "
                    "row (or only on penalty rows) the score is the weighted "
                    "share of points met, a met penalty taking its points off."
                ),
                required=False,
                subschema=CRITERION_DEFINITION_SUBSCHEMA,
            ),
            TaskFieldSchema(
                field_id="criterion_tolerances",
                field_type=TaskFieldType.JSON,
                label="Criterion Tolerances",
                description=(
                    "Optional numeric checks that decide authored criteria: a "
                    'list of {"criterion_id", "measure" (volume, surface_area, '
                    "bbox_x, bbox_y, bbox_z, bbox_diagonal; mm for STEP, BREP "
                    'and FCStd, the file\'s own units for STL and OBJ), "expected", '
                    '"tolerance", "tolerance_kind" (abs or pct), "file" '
                    "(path or glob, needed when several CAD files are judged)}. "
                    "The measured value is shown to the judge and its pass/fail "
                    "replaces the judge's verdict on that criterion."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_cad_files",
                field_type=TaskFieldType.JSON,
                label="Expected CAD Files",
                description=(
                    "Optional list of snapshot paths or globs (e.g. "
                    '["filesystem/exports/*.step"]) judged first, ahead of the '
                    "automatic discovery order."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_report_files",
                field_type=TaskFieldType.JSON,
                label="Expected Report Files",
                description=(
                    "Optional list of final-snapshot paths or globs (e.g. "
                    '["filesystem/exports/*.md", "filesystem/exports/*.png"]) '
                    "for reports and screenshots the agent wrote. Text files "
                    "(.md, .txt, .csv, .json, .log) reach the judge as agent "
                    "claims, PNGs as images within the image cap. Unset sends "
                    "none."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="cad_base_path",
                field_type=TaskFieldType.TEXT,
                label="CAD Base Path",
                description=(
                    "Optional snapshot directory searched for CAD files ahead "
                    "of the known FreeCAD/exports locations."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="artifacts_to_reference",
                field_type=TaskFieldType.ARTIFACT_MULTISELECT,
                label="Reference Artifacts",
                description=(
                    "Ground-truth files (from the initial or golden snapshots) "
                    "digested into the prompt for the judge to compare against"
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="render_views",
                field_type=TaskFieldType.SELECT,
                label="Rendered Views",
                description=(
                    "How many offscreen renders reach the judge: 'default' is "
                    "6 orthographic + 1 isometric view per file (color-keyed "
                    "when several solids exist), 'extended' adds extra "
                    "isometric angles and a golden side-by-side, 'off' sends "
                    "no images. Planner-requested section/view renders share "
                    "the same image budget."
                ),
                options=_CAD_LLM_JUDGE_RENDER_MODES,
                default_value="default",
                required=False,
            ),
            TaskFieldSchema(
                field_id="kicad_digest",
                field_type=TaskFieldType.BOOLEAN,
                label="KiCad Digest",
                description=(
                    "Also discovers and digests KiCad work: .kicad_sch/"
                    ".kicad_pcb/.kicad_pro under .apps_data/kicad_mcp/projects/, "
                    ".apps_data/pcb_design/projects/ and .apps_data/kicad/, "
                    "and the ERC/DRC/LVS JSON, netlist and BOM CSV under "
                    "filesystem/exports/{reports,netlist,bom}/, read ahead of "
                    "the other locations. Off keeps today's CAD-only evidence."
                ),
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="assembly_digest",
                field_type=TaskFieldType.BOOLEAN,
                label="Assembly Digest",
                description=(
                    "Measures each FreeCAD App::Link instance as a placed solid "
                    "(so interference covers linked parts) and adds a "
                    "joint_census row: assemblies, joints by type with their "
                    "references, grounded parts and link placements. Off keeps "
                    "link instances withheld as today."
                ),
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="report_units",
                field_type=TaskFieldType.BOOLEAN,
                label="Report Length Units",
                description=(
                    "Adds each STEP/IGES file's declared length unit (mm, inch, "
                    "m...) to its digest and states that FreeCAD documents are "
                    "millimetres. Off keeps the digests unchanged."
                ),
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_units",
                field_type=TaskFieldType.SELECT,
                label="Expected Length Unit",
                description=(
                    "With Report Length Units on, adds a units_check row per CAD "
                    "file: whether its declared unit matches, and whether its "
                    "size is 25.4x off a reference (an inch/mm mix-up)."
                ),
                options=_CAD_LLM_JUDGE_UNIT_OPTIONS,
                required=False,
            ),
            TaskFieldSchema(
                field_id="orientation_tolerance_deg",
                field_type=TaskFieldType.NUMBER,
                label="Orientation Tolerance (degrees)",
                description=(
                    "Golden comparisons also report the Hausdorff distance with "
                    "no rotation, and orientation_ok: false when the best-fit "
                    "rotation exceeds this many degrees. Unset keeps the "
                    "rotation-invariant comparison only."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="max_interference_pairs",
                field_type=TaskFieldType.NUMBER,
                label="Max Interference Pairs",
                description=(
                    "How many visible part pairs get an interference/clearance "
                    "probe (default 16, at most 64). Raise it for assemblies "
                    "with many parts."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="density_g_cm3",
                field_type=TaskFieldType.NUMBER,
                label="Density (g/cm^3)",
                description=(
                    "Adds mass_g = volume x density to each solid in the B-rep "
                    "battery. A FreeCAD material Density on the part wins over "
                    "this value. Unset reports no mass unless Report Mass is on."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="report_mass",
                field_type=TaskFieldType.BOOLEAN,
                label="Report Mass",
                description=(
                    "Adds mass_g from each part's FreeCAD material Density, or "
                    "'density unknown' when none is declared and Density is unset."
                ),
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="extended_probes",
                field_type=TaskFieldType.BOOLEAN,
                label="Extended Geometry Probes",
                description=(
                    "Lets the planner also request hole_pattern, edge_census, "
                    "draft_angle, wall_thickness_v2 and parting_line probes. "
                    "Off keeps the original probe catalog."
                ),
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="weight",
                field_type=TaskFieldType.NUMBER,
                label="Weight",
                description="Weight for scoring (default: 1.0)",
                default_value=1.0,
                required=False,
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Editing an existing file",
                    "Editing an existing file - make no unrequested changes",
                    "Final Response",
                    "Tool Use",
                    "Extraction",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="is_primary_objective",
                field_type=TaskFieldType.BOOLEAN,
                label="Is this a primary criterion?",
                description="Designates the importance of the criterion for reporting purposes.",
                default_value=True,
                required=True,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="score",
                field_type=TaskFieldType.NUMBER,
                label="Score",
                description=(
                    "Fraction of gradeable (non-unverifiable) ledger entries "
                    "that passed, or the weighted share of points for a "
                    "weighted rubric; a failed critical criterion zeroes it."
                ),
            ),
            TaskFieldSchema(
                field_id="score_100",
                field_type=TaskFieldType.NUMBER,
                label="Score (0-100)",
                description="The same judgement on a 0 to 100 scale (soft-zero rows).",
            ),
            TaskFieldSchema(
                field_id="score_basis",
                field_type=TaskFieldType.TEXT,
                label="Score Basis",
                description=(
                    "'weighted' when the score used criterion weights; absent "
                    "when it is the passed fraction."
                ),
            ),
            TaskFieldSchema(
                field_id="tolerance_overrides",
                field_type=TaskFieldType.JSON,
                label="Tolerance Overrides",
                description=(
                    "Criteria decided by criterion_tolerances: the judge's "
                    "verdict, the measured verdict that replaced it, and the "
                    "measurement."
                ),
            ),
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.JSON,
                label="Criteria Ledger",
                description=(
                    "One entry per criterion judged: verdict (pass / fail / "
                    "unverifiable), evidence, confidence, and the "
                    "unverifiable_reason where the digests could not answer."
                ),
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Judge's reasoning behind the per-criterion verdicts.",
            ),
            TaskFieldSchema(
                field_id="summary",
                field_type=TaskFieldType.TEXTAREA,
                label="Summary",
                description="One or two judge sentences on the overall deliverable.",
            ),
            TaskFieldSchema(
                field_id="evaluated_files",
                field_type=TaskFieldType.JSON,
                label="Evaluated Files",
                description="CAD files digested into the prompt (path, format, bytes).",
            ),
            TaskFieldSchema(
                field_id="skipped_files",
                field_type=TaskFieldType.JSON,
                label="Skipped Files",
                description=(
                    "Discovered CAD files beyond the per-prompt cap; named to "
                    "the judge as not shown rather than silently dropped."
                ),
            ),
            TaskFieldSchema(
                field_id="report_files",
                field_type=TaskFieldType.JSON,
                label="Report Files",
                description=(
                    "Agent-written text reports from Expected Report Files shown "
                    "to the judge. Absent when the field is unset."
                ),
            ),
            TaskFieldSchema(
                field_id="report_screenshots",
                field_type=TaskFieldType.JSON,
                label="Report Screenshots",
                description=(
                    "Agent-saved PNG screenshots from Expected Report Files "
                    "attached as images. Absent when the field is unset."
                ),
            ),
            TaskFieldSchema(
                field_id="skipped_report_files",
                field_type=TaskFieldType.JSON,
                label="Skipped Report Files",
                description=(
                    "Matched report files not shown (over a cap, not a PNG, "
                    "unsupported type), each with its reason."
                ),
            ),
            TaskFieldSchema(
                field_id="parse_failures",
                field_type=TaskFieldType.JSON,
                label="Parse Failures",
                description=(
                    "Files whose digest is a parser error; the error text still "
                    "reaches the judge as evidence."
                ),
            ),
            TaskFieldSchema(
                field_id="kernel_only_aspects",
                field_type=TaskFieldType.JSON,
                label="Kernel-Only Aspects",
                description=(
                    "Criteria returned unverifiable, each with the closed "
                    "category permitting the refusal (kernel_recompute, "
                    "simulation, absent_metadata, out_of_scope, "
                    "evidence_omitted) and the specific reason."
                ),
            ),
            TaskFieldSchema(
                field_id="uncategorized_refusals",
                field_type=TaskFieldType.JSON,
                label="Uncategorized Refusals",
                description=(
                    "Unverifiable rows that never named a valid category even "
                    "after corrective retries; each scores 0 for its "
                    "criterion and is excluded from honest-refusal reporting."
                ),
            ),
            TaskFieldSchema(
                field_id="criterion_coverage",
                field_type=TaskFieldType.JSON,
                label="Criterion Coverage",
                description=(
                    "Per-criterion evidence coverage: the planner's mapping "
                    "(requested probes, battery/digest/renders, or an "
                    "expected-unverifiable category) with a deterministic "
                    "keyword fallback for criteria it left unmapped."
                ),
            ),
            TaskFieldSchema(
                field_id="probe_ledger",
                field_type=TaskFieldType.JSON,
                label="Probe Ledger",
                description=(
                    "Every measured-geometry probe that ran (standard battery "
                    "plus planner-requested), with target, provenance and "
                    "outcome; failures are text rows, never dropped."
                ),
            ),
            TaskFieldSchema(
                field_id="planned_probes",
                field_type=TaskFieldType.JSON,
                label="Planned Probes",
                description=(
                    "The planner's requested invocations after validation; a "
                    "rejected request carries the reason it did not run."
                ),
            ),
            TaskFieldSchema(
                field_id="probe_failures",
                field_type=TaskFieldType.JSON,
                label="Probe Failures",
                description="The probe-ledger rows that produced no measurement.",
            ),
            TaskFieldSchema(
                field_id="renders_used",
                field_type=TaskFieldType.JSON,
                label="Renders Used",
                description=(
                    "Labels of the rendered views attached to the judge prompt."
                ),
            ),
            TaskFieldSchema(
                field_id="criteria_total",
                field_type=TaskFieldType.NUMBER,
                label="Criteria Total",
                description=(
                    "Ledger entries the judge returned. With criteria_gradeable "
                    "it shows how much of the rubric the score covers."
                ),
            ),
            TaskFieldSchema(
                field_id="criteria_gradeable",
                field_type=TaskFieldType.NUMBER,
                label="Criteria Gradeable",
                description=(
                    "Ledger entries that reached a pass/fail verdict (honest "
                    "refusals excluded). The score is a fraction over these, so "
                    "a perfect score with few gradeable criteria is weak "
                    "evidence; the summary restates this as 'N of M criteria "
                    "gradeable'."
                ),
            ),
            TaskFieldSchema(
                field_id="critical_criteria_total",
                field_type=TaskFieldType.NUMBER,
                label="Critical Criteria Total",
                description=(
                    "Authored criteria marked critical. Present whenever "
                    "criterion_definitions were authored, on scored and "
                    "ungradeable rows alike."
                ),
            ),
            TaskFieldSchema(
                field_id="critical_criteria_met",
                field_type=TaskFieldType.NUMBER,
                label="Critical Criteria Met",
                description="Authored critical criteria the judge passed.",
            ),
            TaskFieldSchema(
                field_id="critical_criteria_unverifiable",
                field_type=TaskFieldType.NUMBER,
                label="Critical Criteria Unverifiable",
                description=(
                    "Authored critical criteria the judge could not verify. "
                    "Non-zero voids the grade (config_error) or scores 0.0 "
                    "when that cause is softened."
                ),
            ),
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.JSON,
                label="Criteria Ledger (critical-count contract)",
                description=(
                    "Authored-criteria outcomes in the shared critical-count "
                    "shape (boolean met per criterion_id). Present only when "
                    "criterion_definitions were authored and every one was "
                    "gradeable."
                ),
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="criterion_definitions",
                field_type=TaskFieldType.JSON,
                label="Criterion Definitions Used for This Grade",
                description=(
                    "Authored criterion IDs, text and criticality retained "
                    "with this result. Absent for free-form criteria."
                ),
                required=False,
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="had_reference",
                field_type=TaskFieldType.BOOLEAN,
                label="Had Reference",
                description="True when a ground-truth reference digest was in the prompt.",
            ),
            TaskFieldSchema(
                field_id="grading_model",
                field_type=TaskFieldType.TEXT,
                label="Grading Model",
                description="The judge model that produced this grade.",
            ),
            TaskFieldSchema(
                field_id="no_deliverable",
                field_type=TaskFieldType.BOOLEAN,
                label="No Deliverable",
                description=(
                    "True when no CAD file was found in the final snapshot. "
                    "This is a real 0.0 and not an error; keep these in score "
                    "averages."
                ),
            ),
            TaskFieldSchema(
                field_id="auto_fail_reason",
                field_type=TaskFieldType.TEXT,
                label="Auto Fail Reason",
                description="Machine-readable cause of an automatic 0.0 (no_cad_file).",
            ),
            TaskFieldSchema(
                field_id="reason",
                field_type=TaskFieldType.TEXT,
                label="Reason",
                description=(
                    "Human-readable detail for a no-deliverable or ungradeable row."
                ),
            ),
            TaskFieldSchema(
                field_id="ungradeable",
                field_type=TaskFieldType.BOOLEAN,
                label="Ungradeable",
                description=(
                    "True when the verifier reached no judgement (bad config, "
                    "unreadable snapshot, judge failure, every criterion "
                    "unverifiable, or an unverifiable critical criterion). "
                    "ERROR status unless the cause is listed in Ungradeable "
                    "Causes Scored As Zero."
                ),
            ),
            TaskFieldSchema(
                field_id="ungradeable_cause",
                field_type=TaskFieldType.TEXT,
                label="Ungradeable Cause",
                description="Machine-readable cause for an ungradeable row.",
            ),
        ],
    ),
    # cad_llm_judge's evidence and knobs on output_llm_weighted's row, spelled
    # out so neither entry changes; the eval's tests pin the copies equal.
    EvalIds.CAD_LLM_JUDGE_CRITERION: EvalDefn(
        verifier_export_fields=[
            "criteria_explanation",
            "criterion_type",
            "severity_level",
            "is_primary_objective",
            "tags",
        ],
        eval_id=EvalIds.CAD_LLM_JUDGE_CRITERION,
        eval_impl=cad_llm_judge_criterion_eval,
        reads_golden_snapshots=True,
        helper_dependencies=[],
        eval_types=[EvalType.LLM_JUDGE],
        eval_config_fields=[
            TaskFieldSchema(
                field_id="ungradeable_soft_causes",
                field_type=TaskFieldType.MULTISELECT,
                label="Ungradeable Causes Scored As Zero",
                description=(
                    "Causes this world will accept as a scored 0.0 rather than "
                    "a voided grading run. Empty by default, which keeps every "
                    "cause fatal. Most scoring methods refuse to score a run "
                    "containing an errored verifier, so one criterion that "
                    "reached no verdict discards every other verifier's grade "
                    "in the same rubric. List a cause here when failing that "
                    "one criterion is more honest than losing the whole grade."
                ),
                required=False,
                options=list(_CAD_LLM_JUDGE_UNGRADEABLE_CAUSES),
                default_value=[],
            ),
            TaskFieldSchema(
                field_id="max_files_in_prompt",
                field_type=TaskFieldType.NUMBER,
                label="Max CAD Files In Prompt",
                description=(
                    "How many discovered CAD files are digested into the judge "
                    "prompt. Files beyond the cap are listed to the judge as "
                    "skipped rather than silently dropped. Agent-authored files "
                    "sort ahead of files identical to the initial snapshot."
                ),
                default_value=_CAD_LLM_JUDGE_DEFAULT_MAX_FILES,
                required=False,
            ),
            TaskFieldSchema(
                field_id="planner_model",
                field_type=TaskFieldType.TEXT,
                label="Probe Planner Model",
                description=(
                    "Model for the probe-planning call (criteria + evidence "
                    "index → probe invocations from the fixed catalog). Unset "
                    "uses the judge model."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="probe_budget",
                field_type=TaskFieldType.NUMBER,
                label="Planned Probe Budget",
                description=(
                    "How many planner-requested probes may run on top of the "
                    "standard measurement battery. Requests beyond the budget "
                    "become visible failures rather than running."
                ),
                default_value=_CAD_LLM_JUDGE_DEFAULT_PROBE_BUDGET,
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_cad_files",
                field_type=TaskFieldType.JSON,
                label="Expected CAD Files",
                description=(
                    "Optional list of snapshot paths or globs (e.g. "
                    '["filesystem/exports/*.step"]) judged first, ahead of the '
                    "automatic discovery order."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_report_files",
                field_type=TaskFieldType.JSON,
                label="Expected Report Files",
                description=(
                    "Optional list of final-snapshot paths or globs (e.g. "
                    '["filesystem/exports/*.md", "filesystem/exports/*.png"]) '
                    "for reports and screenshots the agent wrote. Text files "
                    "(.md, .txt, .csv, .json, .log) reach the judge as agent "
                    "claims, PNGs as images within the image cap. Unset sends "
                    "none."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="cad_base_path",
                field_type=TaskFieldType.TEXT,
                label="CAD Base Path",
                description=(
                    "Optional snapshot directory searched for CAD files ahead "
                    "of the known FreeCAD/exports locations."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="render_views",
                field_type=TaskFieldType.SELECT,
                label="Rendered Views",
                description=(
                    "How many offscreen renders reach the judge: 'default' is "
                    "6 orthographic + 1 isometric view per file (color-keyed "
                    "when several solids exist), 'extended' adds extra "
                    "isometric angles and a golden side-by-side, 'off' sends "
                    "no images. Planner-requested section/view renders share "
                    "the same image budget."
                ),
                options=_CAD_LLM_JUDGE_RENDER_MODES,
                default_value="default",
                required=False,
            ),
            TaskFieldSchema(
                field_id="kicad_digest",
                field_type=TaskFieldType.BOOLEAN,
                label="KiCad Digest",
                description=(
                    "Also discovers and digests KiCad work: .kicad_sch/"
                    ".kicad_pcb/.kicad_pro under .apps_data/kicad_mcp/projects/, "
                    ".apps_data/pcb_design/projects/ and .apps_data/kicad/, "
                    "and the ERC/DRC/LVS JSON, netlist and BOM CSV under "
                    "filesystem/exports/{reports,netlist,bom}/, read ahead of "
                    "the other locations. Off keeps today's CAD-only evidence."
                ),
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="assembly_digest",
                field_type=TaskFieldType.BOOLEAN,
                label="Assembly Digest",
                description=(
                    "Measures each FreeCAD App::Link instance as a placed solid "
                    "(so interference covers linked parts) and adds a "
                    "joint_census row: assemblies, joints by type with their "
                    "references, grounded parts and link placements. Off keeps "
                    "link instances withheld as today."
                ),
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="report_units",
                field_type=TaskFieldType.BOOLEAN,
                label="Report Length Units",
                description=(
                    "Adds each STEP/IGES file's declared length unit (mm, inch, "
                    "m...) to its digest and states that FreeCAD documents are "
                    "millimetres. Off keeps the digests unchanged."
                ),
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="expected_units",
                field_type=TaskFieldType.SELECT,
                label="Expected Length Unit",
                description=(
                    "With Report Length Units on, adds a units_check row per CAD "
                    "file: whether its declared unit matches, and whether its "
                    "size is 25.4x off a reference (an inch/mm mix-up)."
                ),
                options=_CAD_LLM_JUDGE_UNIT_OPTIONS,
                required=False,
            ),
            TaskFieldSchema(
                field_id="orientation_tolerance_deg",
                field_type=TaskFieldType.NUMBER,
                label="Orientation Tolerance (degrees)",
                description=(
                    "Golden comparisons also report the Hausdorff distance with "
                    "no rotation, and orientation_ok: false when the best-fit "
                    "rotation exceeds this many degrees. Unset keeps the "
                    "rotation-invariant comparison only."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="max_interference_pairs",
                field_type=TaskFieldType.NUMBER,
                label="Max Interference Pairs",
                description=(
                    "How many visible part pairs get an interference/clearance "
                    "probe (default 16, at most 64). Raise it for assemblies "
                    "with many parts."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="density_g_cm3",
                field_type=TaskFieldType.NUMBER,
                label="Density (g/cm^3)",
                description=(
                    "Adds mass_g = volume x density to each solid in the B-rep "
                    "battery. A FreeCAD material Density on the part wins over "
                    "this value. Unset reports no mass unless Report Mass is on."
                ),
                required=False,
            ),
            TaskFieldSchema(
                field_id="report_mass",
                field_type=TaskFieldType.BOOLEAN,
                label="Report Mass",
                description=(
                    "Adds mass_g from each part's FreeCAD material Density, or "
                    "'density unknown' when none is declared and Density is unset."
                ),
                default_value=False,
                required=False,
            ),
            TaskFieldSchema(
                field_id="extended_probes",
                field_type=TaskFieldType.BOOLEAN,
                label="Extended Geometry Probes",
                description=(
                    "Lets the planner also request hole_pattern, edge_census, "
                    "draft_angle, wall_thickness_v2 and parting_line probes. "
                    "Off keeps the original probe catalog."
                ),
                default_value=False,
                required=False,
            ),
        ],
        verifier_config_fields=[
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria",
                description="What should be verified in the output?",
                required=True,
            ),
            TaskFieldSchema(
                field_id="criteria_explanation",
                field_type=TaskFieldType.TEXTAREA,
                label="Criteria Explanation",
                description="Additional context for the criteria",
                required=False,
            ),
            TaskFieldSchema(
                field_id="weight",
                field_type=TaskFieldType.NUMBER,
                label="Weight",
                description="Weight for scoring (default: 1.0)",
                default_value=1.0,
                required=False,
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="tags",
                field_type=TaskFieldType.MULTISELECT,
                label="Tags",
                description="What is being evaluated",
                default_value=["Statement"],
                options=[
                    "Statement",
                    "Reasoning (numerical)",
                    "Reasoning (qualitative)",
                    "Style / formatting",
                    "Editing an existing file",
                    "Editing an existing file - make no unrequested changes",
                    "Final Response",
                    "Tool Use",
                    "Extraction",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="criterion_type",
                field_type=TaskFieldType.SELECT,
                label="Criterion Type",
                description="Category of what this criterion evaluates",
                options=[
                    "Extraction",
                    "Reasoning",
                    "Process",
                    "Process/Extraction",
                    "Process/Reasoning",
                    "Style",
                ],
                required=False,
            ),
            TaskFieldSchema(
                field_id="severity_level",
                field_type=TaskFieldType.SELECT,
                label="Severity Level",
                description="Importance level for scoring (Critical: 8-10, Major: 4-7, Minor: 1-3)",
                options=["Critical", "Major", "Minor"],
                required=False,
            ),
            TaskFieldSchema(
                field_id="numerical_weight",
                field_type=TaskFieldType.NUMBER,
                label="Numerical Weight",
                description=(
                    "Weight for scoring (-10 to 10). A negative weight is a "
                    "penalty: it subtracts when the criterion is met."
                ),
                min_value=-10,
                max_value=10,
                required=False,
            ),
            TaskFieldSchema(
                field_id="is_primary_objective",
                field_type=TaskFieldType.BOOLEAN,
                label="Is this a primary criterion?",
                description="Designates the importance of the criterion for reporting purposes.",
                default_value=True,
                required=True,
            ),
            TaskFieldSchema(
                field_id="autogen_source",
                field_type=TaskFieldType.TEXT,
                label="Autogen Source",
                description="Source of auto-generated verifiers",
                required=False,
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="artifacts_to_reference",
                field_type=TaskFieldType.ARTIFACT_MULTISELECT,
                label="Reference Artifacts",
                description="Select files to provide as context for grading",
                required=False,
            ),
            TaskFieldSchema(
                field_id="hurdle",
                field_type=TaskFieldType.BOOLEAN,
                display_hidden=True,
                label="Hurdle",
                description=(
                    "When hurdle scoring is enabled, failing this criterion forces "
                    "the task score to zero. A negative-weight criterion fails "
                    "when the undesirable behavior occurs."
                ),
                default_value=False,
                required=False,
            ),
        ],
        verifier_output_fields=[
            TaskFieldSchema(
                field_id="met",
                field_type=TaskFieldType.BOOLEAN,
                label="Met",
                description="True when the judge found the statement true of the CAD deliverable.",
            ),
            TaskFieldSchema(
                field_id="judge_grade",
                field_type=TaskFieldType.TEXT,
                label="Judge Grade",
                description="Pass or fail grade from the CAD judge",
            ),
            TaskFieldSchema(
                field_id="criteria_ledger",
                field_type=TaskFieldType.JSON,
                label="Criteria Ledger",
                description="The CAD judge's one-row ledger: verdict, evidence, confidence.",
            ),
            TaskFieldSchema(
                field_id="score",
                field_type=TaskFieldType.NUMBER,
                label="Score",
                description=(
                    "Fraction of gradeable (non-unverifiable) ledger entries "
                    "that passed, or the weighted share of points for a "
                    "weighted rubric; a failed critical criterion zeroes it."
                ),
            ),
            TaskFieldSchema(
                field_id="score_100",
                field_type=TaskFieldType.NUMBER,
                label="Score (0-100)",
                description="The same judgement on a 0 to 100 scale (soft-zero rows).",
            ),
            TaskFieldSchema(
                field_id="tolerance_overrides",
                field_type=TaskFieldType.JSON,
                label="Tolerance Overrides",
                description=(
                    "Criteria decided by criterion_tolerances: the judge's "
                    "verdict, the measured verdict that replaced it, and the "
                    "measurement."
                ),
            ),
            TaskFieldSchema(
                field_id="grade_rationale",
                field_type=TaskFieldType.TEXTAREA,
                label="Rationale",
                description="Judge's reasoning behind the per-criterion verdicts.",
            ),
            TaskFieldSchema(
                field_id="summary",
                field_type=TaskFieldType.TEXTAREA,
                label="Summary",
                description="One or two judge sentences on the overall deliverable.",
            ),
            TaskFieldSchema(
                field_id="evaluated_files",
                field_type=TaskFieldType.JSON,
                label="Evaluated Files",
                description="CAD files digested into the prompt (path, format, bytes).",
            ),
            TaskFieldSchema(
                field_id="skipped_files",
                field_type=TaskFieldType.JSON,
                label="Skipped Files",
                description=(
                    "Discovered CAD files beyond the per-prompt cap; named to "
                    "the judge as not shown rather than silently dropped."
                ),
            ),
            TaskFieldSchema(
                field_id="report_files",
                field_type=TaskFieldType.JSON,
                label="Report Files",
                description=(
                    "Agent-written text reports from Expected Report Files shown "
                    "to the judge. Absent when the field is unset."
                ),
            ),
            TaskFieldSchema(
                field_id="report_screenshots",
                field_type=TaskFieldType.JSON,
                label="Report Screenshots",
                description=(
                    "Agent-saved PNG screenshots from Expected Report Files "
                    "attached as images. Absent when the field is unset."
                ),
            ),
            TaskFieldSchema(
                field_id="skipped_report_files",
                field_type=TaskFieldType.JSON,
                label="Skipped Report Files",
                description=(
                    "Matched report files not shown (over a cap, not a PNG, "
                    "unsupported type), each with its reason."
                ),
            ),
            TaskFieldSchema(
                field_id="parse_failures",
                field_type=TaskFieldType.JSON,
                label="Parse Failures",
                description=(
                    "Files whose digest is a parser error; the error text still "
                    "reaches the judge as evidence."
                ),
            ),
            TaskFieldSchema(
                field_id="kernel_only_aspects",
                field_type=TaskFieldType.JSON,
                label="Kernel-Only Aspects",
                description=(
                    "Criteria returned unverifiable, each with the closed "
                    "category permitting the refusal (kernel_recompute, "
                    "simulation, absent_metadata, out_of_scope, "
                    "evidence_omitted) and the specific reason."
                ),
            ),
            TaskFieldSchema(
                field_id="uncategorized_refusals",
                field_type=TaskFieldType.JSON,
                label="Uncategorized Refusals",
                description=(
                    "Unverifiable rows that never named a valid category even "
                    "after corrective retries; each scores 0 for its "
                    "criterion and is excluded from honest-refusal reporting."
                ),
            ),
            TaskFieldSchema(
                field_id="criterion_coverage",
                field_type=TaskFieldType.JSON,
                label="Criterion Coverage",
                description=(
                    "Per-criterion evidence coverage: the planner's mapping "
                    "(requested probes, battery/digest/renders, or an "
                    "expected-unverifiable category) with a deterministic "
                    "keyword fallback for criteria it left unmapped."
                ),
            ),
            TaskFieldSchema(
                field_id="probe_ledger",
                field_type=TaskFieldType.JSON,
                label="Probe Ledger",
                description=(
                    "Every measured-geometry probe that ran (standard battery "
                    "plus planner-requested), with target, provenance and "
                    "outcome; failures are text rows, never dropped."
                ),
            ),
            TaskFieldSchema(
                field_id="planned_probes",
                field_type=TaskFieldType.JSON,
                label="Planned Probes",
                description=(
                    "The planner's requested invocations after validation; a "
                    "rejected request carries the reason it did not run."
                ),
            ),
            TaskFieldSchema(
                field_id="probe_failures",
                field_type=TaskFieldType.JSON,
                label="Probe Failures",
                description="The probe-ledger rows that produced no measurement.",
            ),
            TaskFieldSchema(
                field_id="renders_used",
                field_type=TaskFieldType.JSON,
                label="Renders Used",
                description=(
                    "Labels of the rendered views attached to the judge prompt."
                ),
            ),
            TaskFieldSchema(
                field_id="criteria_total",
                field_type=TaskFieldType.NUMBER,
                label="Criteria Total",
                description=(
                    "Ledger entries the judge returned. With criteria_gradeable "
                    "it shows how much of the rubric the score covers."
                ),
            ),
            TaskFieldSchema(
                field_id="criteria_gradeable",
                field_type=TaskFieldType.NUMBER,
                label="Criteria Gradeable",
                description=(
                    "Ledger entries that reached a pass/fail verdict (honest "
                    "refusals excluded). The score is a fraction over these, so "
                    "a perfect score with few gradeable criteria is weak "
                    "evidence; the summary restates this as 'N of M criteria "
                    "gradeable'."
                ),
            ),
            TaskFieldSchema(
                field_id="critical_criteria_total",
                field_type=TaskFieldType.NUMBER,
                label="Critical Criteria Total",
                description=(
                    "Authored criteria marked critical. Present whenever "
                    "criterion_definitions were authored, on scored and "
                    "ungradeable rows alike."
                ),
            ),
            TaskFieldSchema(
                field_id="critical_criteria_met",
                field_type=TaskFieldType.NUMBER,
                label="Critical Criteria Met",
                description="Authored critical criteria the judge passed.",
            ),
            TaskFieldSchema(
                field_id="critical_criteria_unverifiable",
                field_type=TaskFieldType.NUMBER,
                label="Critical Criteria Unverifiable",
                description=(
                    "Authored critical criteria the judge could not verify. "
                    "Non-zero voids the grade (config_error) or scores 0.0 "
                    "when that cause is softened."
                ),
            ),
            TaskFieldSchema(
                field_id="criteria",
                field_type=TaskFieldType.JSON,
                label="Criteria Ledger (critical-count contract)",
                description=(
                    "Authored-criteria outcomes in the shared critical-count "
                    "shape (boolean met per criterion_id). Present only when "
                    "criterion_definitions were authored and every one was "
                    "gradeable."
                ),
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="criterion_definitions",
                field_type=TaskFieldType.JSON,
                label="Criterion Definitions Used for This Grade",
                description=(
                    "Authored criterion IDs, text and criticality retained "
                    "with this result. Absent for free-form criteria."
                ),
                required=False,
                display_hidden=True,
            ),
            TaskFieldSchema(
                field_id="had_reference",
                field_type=TaskFieldType.BOOLEAN,
                label="Had Reference",
                description="True when a ground-truth reference digest was in the prompt.",
            ),
            TaskFieldSchema(
                field_id="grading_model",
                field_type=TaskFieldType.TEXT,
                label="Grading Model",
                description="The judge model that produced this grade.",
            ),
            TaskFieldSchema(
                field_id="no_deliverable",
                field_type=TaskFieldType.BOOLEAN,
                label="No Deliverable",
                description=(
                    "True when no CAD file was found in the final snapshot. "
                    "This is a real 0.0 and not an error; keep these in score "
                    "averages."
                ),
            ),
            TaskFieldSchema(
                field_id="auto_fail_reason",
                field_type=TaskFieldType.TEXT,
                label="Auto Fail Reason",
                description="Machine-readable cause of an automatic 0.0 (no_cad_file).",
            ),
            TaskFieldSchema(
                field_id="reason",
                field_type=TaskFieldType.TEXT,
                label="Reason",
                description=(
                    "Human-readable detail for a no-deliverable or ungradeable row."
                ),
            ),
            TaskFieldSchema(
                field_id="ungradeable",
                field_type=TaskFieldType.BOOLEAN,
                label="Ungradeable",
                description=(
                    "True when the verifier reached no judgement (bad config, "
                    "unreadable snapshot, judge failure, every criterion "
                    "unverifiable, or an unverifiable critical criterion). "
                    "ERROR status unless the cause is listed in Ungradeable "
                    "Causes Scored As Zero."
                ),
            ),
            TaskFieldSchema(
                field_id="ungradeable_cause",
                field_type=TaskFieldType.TEXT,
                label="Ungradeable Cause",
                description="Machine-readable cause for an ungradeable row.",
            ),
        ],
        verifier_doc=(
            "One CAD criterion per rubric row. The CAD judge (digests, measured "
            "geometry probes and rendered views) answers whether the statement "
            "is true of the CAD deliverable: 1.0 if true, else 0.0. The row's "
            "numerical_weight is applied by the scoring method and never seen "
            "by the judge; CAD options are set once on the eval config."
        ),
    ),
}

