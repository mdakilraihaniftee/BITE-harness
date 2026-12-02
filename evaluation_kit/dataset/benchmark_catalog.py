"""Explicit PARSEC-VL benchmark catalog for the OpenVLHarness evaluation suite.

The registry in ``evaluation_kit.dataset`` maps names to loader classes; it does not
say which names the paper evaluated, which split a name refers to, how a split is
scored, or which services it needs. This module records those facts once so the CLI,
the batch runner, the evaluator bridge and the Studio read the same metadata.

Nothing here loads a dataset or touches the network. Splits are recorded explicitly
(``ODinW13_bbox_val_qwen3`` is the *val* split; ``qwen3`` names the prompt variant),
never inferred from the last underscore-separated token.

Sources: OpenVLHarness paper (arXiv 2610.26860) Table 1 and Appendices B.4, B.5, D;
the release card of ``uclanlp/OpenVLHarness-Evaluation-Datasets``.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

# Hugging Face revision of the official release used to prepare local data.
RELEASE_REPO = "uclanlp/OpenVLHarness-Evaluation-Datasets"
RELEASE_REVISION = "112b13bb35ae8c792b4252395a569711573ff09c"

TIERS = {
    "TABLE1": "Tier 1: OpenVLHarness Table 1 benchmark",
    "EXTENDED": "Tier 2: published appendix or additional supported benchmark",
    "SUBSET": "Tier 3: official subset alias or alternate evaluation variant",
    "INHERITED": "Tier 4: inherited, legacy, custom, or experimental loader",
}
DOMAINS = {
    "perception": "Grounded Perception",
    "search": "Visual Search and Deep Research",
    "vqa": "General VQA and Hallucination",
    "spatial": "Spatial Reasoning",
    "additional": "Additional Registered Datasets",
}
# Capability names follow the paper's nine-capability toolkit.
SEARCH_CAPS = ("text_search", "image_search", "web_visit")
VISUAL_CAPS = ("grounding", "ocr", "zoom")
SPATIAL_CAPS = ("grounding", "depth", "camera_pose", "zoom")


@dataclass(frozen=True)
class BenchmarkSpec:
    dataset_id: str
    display_name: str
    tier: str
    domain: str
    task_type: str
    official_split: str
    answer_format: str
    evaluation_method: str
    official_metrics: str
    judge_requirement: str
    required_capabilities: tuple[str, ...]
    optional_capabilities: tuple[str, ...]
    supports_multiple_images: bool
    release_tsv: str | None
    image_archive: str | None
    dataset_source: str
    license_information: str
    parent: str | None = None
    subtype_column: str | None = None
    group_rule: str | None = None
    preparation: str = "official_release"
    notes: str = ""
    # Column holding the official reference (evaluator-only); most loaders use "answer".
    reference_column: str = "answer"
    # Columns other than the generic public fields (index, question, image, options,
    # hint) that the loader's own prompt builder legitimately reads.
    public_fields: tuple[str, ...] = field(default=())

    @property
    def supports_text_only_inputs(self) -> bool:
        return False

    def to_dict(self) -> dict:
        record = asdict(self)
        record["supports_text_only_inputs"] = self.supports_text_only_inputs
        record["domain_label"] = DOMAINS[self.domain]
        record["tier_label"] = TIERS[self.tier]
        return record


_FSC = "FSC-147 (Ranjan et al., CVPR 2021); research use per original release"
_FSCD = "FSCD-147/FSCD-LVIS (Nguyen et al., ECCV 2022); LVIS/COCO images follow COCO terms of use"
_ODINW = "ODinW-13 (GLIP/ELEVATER); Roboflow and PASCAL VOC domains under their own licenses"
_RELEASE = "Packaging MIT (OpenVLHarness release); questions, answers and images keep original licenses"


def _spec(*args, **kwargs) -> BenchmarkSpec:
    return BenchmarkSpec(*args, **kwargs)


BENCHMARKS: dict[str, BenchmarkSpec] = {s.dataset_id: s for s in [
    # ---------------- Tier 1: Grounded perception ----------------
    _spec("FSC147_val", "FSC-147", "TABLE1", "perception", "counting", "val", "integer_count",
          "FSC147Dataset.evaluate (strict count parse)", "exact match, MAE, RMSE", "none",
          (), VISUAL_CAPS, False, "FSC147_val.tsv", "images/FSC147.zip",
          "uclanlp/OpenVLHarness-Evaluation-Datasets (FSC147 val)", _FSC),
    _spec("CountQA", "CountQA", "TABLE1", "perception", "counting", "test", "integer_count",
          "CountQA.evaluate (strict count parse)", "exact match, MAE, RMSE, RA@5%/10%", "none",
          (), VISUAL_CAPS, False, "CountQA.tsv", "images/CountQA.zip",
          "Jayant-Sravan/CountQA test split, packaged in the OpenVLHarness release", "CC BY 4.0",
          subtype_column="is_focused"),
    _spec("FSCD_147_bbox_val", "FSCD-147", "TABLE1", "perception", "detection", "val", "bounding_boxes",
          "FSCD147BBoxDataset.evaluate (COCO AP via pycocotools)", "box AP, AP50, AP75", "none",
          ("grounding",), ("zoom",), False, "FSCD_147_bbox_val.tsv", "images/FSC147.zip",
          "uclanlp/OpenVLHarness-Evaluation-Datasets (FSCD-147 val)", _FSCD,
          public_fields=("category_name", "image_width", "image_height")),
    _spec("FSCD_LVIS_bbox_val", "FSCD-LVIS", "TABLE1", "perception", "detection", "val", "bounding_boxes",
          "FSCDLVISBBoxDataset.evaluate (COCO AP via pycocotools)", "box AP, AP50, AP75", "none",
          ("grounding",), ("zoom",), False, "FSCD_LVIS_bbox_val.tsv", "images/LVIS.zip",
          "uclanlp/OpenVLHarness-Evaluation-Datasets (FSCD-LVIS val)", _FSCD,
          public_fields=("category_name", "image_width", "image_height")),
    _spec("ODinW13_bbox_val_qwen3", "ODinW-13-All", "TABLE1", "perception", "multi_category_grounding", "val",
          "category_labeled_boxes", "ODinWBBoxDataset.evaluate (per-domain COCO AP on GLIP GT)",
          "per-domain box AP; mean over 13 domains", "none", ("grounding",), ("zoom",), False,
          "ODinW13_bbox_val_qwen3.tsv", "images/ODinW.zip",
          "uclanlp/OpenVLHarness-Evaluation-Datasets (ODinW-13 val, Qwen3 prompt variant) + GLIP.zip GT", _ODINW,
          subtype_column="domain",
          notes="Suffix qwen3 is the prompt variant; the split is val.",
          public_fields=("domain", "dataset_classes", "image_width", "image_height")),
    # ---------------- Tier 1: Visual search and deep research ----------------
    _spec("MMSearch", "MMSearch", "TABLE1", "search", "visual_search", "end2end", "short_text",
          "MMSearchEnd2End.evaluate (LLM judge)", "judged accuracy", "required",
          (), SEARCH_CAPS + VISUAL_CAPS, False, "MMSearch.tsv", "images/MMSearch.zip",
          "MMSearch end-to-end subset with images, OpenVLHarness release", _RELEASE, subtype_column="area"),
    _spec("MMSearchPlus", "MMSearch-Plus", "TABLE1", "search", "visual_search", "test", "short_text",
          "MMSearchPlus.evaluate (LLM judge)", "judged accuracy", "required",
          (), SEARCH_CAPS + VISUAL_CAPS, True, "MMSearchPlus.tsv", "images/MMSearchPlus.zip",
          "MMSearch-Plus (encrypted release; decrypted locally by the loader)",
          _RELEASE + "; authors ask that decrypted text is not published", subtype_column="category"),
    _spec("RealXBench", "RealX-Bench", "TABLE1", "search", "visual_search", "test", "short_text",
          "RealXBench.evaluate (LLM judge)", "judged accuracy", "required",
          (), SEARCH_CAPS + VISUAL_CAPS, False, "RealXBench.tsv", "images/RealXBench.zip",
          "RealX-Bench, OpenVLHarness release", _RELEASE, subtype_column="perception|search|reason"),
    _spec("FVQA_test", "FVQA", "TABLE1", "search", "visual_search", "test", "short_text",
          "ImageShortQADataset.evaluate (LLM judge, accepted-answer list)", "judged accuracy", "required",
          (), SEARCH_CAPS + VISUAL_CAPS, False, "FVQA_test.tsv", "images/FVQA.zip",
          "lmms-lab/FVQA test (MMSearch-R1)", "Apache-2.0"),
    _spec("hle", "HLE-VL", "TABLE1", "search", "deep_research", "test", "short_text",
          "ImageShortQADataset.evaluate (LLM judge)", "judged accuracy", "required",
          (), SEARCH_CAPS + VISUAL_CAPS, False, "hle.tsv", "images/HLE.zip",
          "cais/hle multimodal subset (330 rows) via OpenVLHarness release",
          "HLE terms: do not redistribute or train; canary retained", subtype_column="category"),
    _spec("BrowseCompVL", "BrowseComp-VL", "TABLE1", "search", "deep_research", "test", "short_text",
          "BrowseCompVLDataset.evaluate (LLM judge)", "judged accuracy", "required",
          (), SEARCH_CAPS + VISUAL_CAPS, False, "BrowseCompVL.tsv", "images/BrowseCompVL.zip",
          "BrowseComp-VL, OpenVLHarness release", _RELEASE, subtype_column="category"),
    # ---------------- Tier 1: General VQA and hallucination ----------------
    _spec("RealWorldQA", "RealWorldQA", "TABLE1", "vqa", "multiple_choice", "test", "multiple_choice",
          "ImageMCQDataset.evaluate (option extraction; judge fallback optional)", "option accuracy",
          "optional_fallback", (), VISUAL_CAPS, False, "RealWorldQA.tsv", None,
          "RealWorldQA (xAI) embedded-image TSV, OpenVLHarness release", "CC BY-ND 4.0 (RealWorldQA)"),
    _spec("SimpleVQA", "SimpleVQA", "TABLE1", "vqa", "free_form", "test", "short_text",
          "SimpleVQA.evaluate (LLM judge)", "judged accuracy", "required",
          (), VISUAL_CAPS + SEARCH_CAPS, False, "SimpleVQA.tsv", "images/SimpleVQA.zip",
          "SimpleVQA (2,025 questions), OpenVLHarness release", _RELEASE, subtype_column="language"),
    _spec("HallusionBench", "HallusionBench", "TABLE1", "vqa", "yes_no", "test", "yes_no",
          "ImageYORNDataset.evaluate + Hallusion_rating", "aAcc, fAcc, qAcc (grouped)", "optional_fallback",
          (), VISUAL_CAPS, False, "HallusionBench.tsv", None,
          "HallusionBench embedded-image TSV, OpenVLHarness release", "BSD-3-Clause (HallusionBench)",
          subtype_column="category", group_rule="hallusion_set"),
    _spec("FREAK_VQA", "FREAK-VQA", "TABLE1", "vqa", "free_form", "test", "short_text",
          "FREAKVQADataset.evaluate (LLM judge)", "judged accuracy", "required",
          (), VISUAL_CAPS, False, "FREAK_VQA.tsv", "images/FREAK.zip",
          "FREAK, OpenVLHarness release", _RELEASE, subtype_column="category", public_fields=("prompt",),
          reference_column="GT"),
    _spec("FREAK_MCQ", "FREAK-MCQ", "TABLE1", "vqa", "multiple_choice", "test", "multiple_choice",
          "FREAKMCQDataset.evaluate (option extraction; judge fallback optional)", "option accuracy",
          "optional_fallback", (), VISUAL_CAPS, False, "FREAK_MCQ.tsv", "images/FREAK.zip",
          "FREAK, OpenVLHarness release", _RELEASE, public_fields=("prompt", "choices"),
          reference_column="mcq_GT"),
    _spec("VStarBench", "V*", "TABLE1", "vqa", "multiple_choice", "test", "multiple_choice",
          "ImageMCQDataset.evaluate (option extraction; judge fallback optional)", "option accuracy",
          "optional_fallback", (), VISUAL_CAPS, False, "VStarBench.tsv", None,
          "V* Bench embedded-image TSV, OpenVLHarness release", _RELEASE, subtype_column="category"),
    # ---------------- Tier 1: Spatial reasoning ----------------
    _spec("MMSIBench_wo_circular", "MMSI-Bench", "TABLE1", "spatial", "multi_image_spatial", "test",
          "multiple_choice", "MMSIBench.evaluate (option extraction)", "option accuracy", "optional_fallback",
          (), SPATIAL_CAPS, True, "MMSIBench_wo_circular.tsv", None,
          "MMSI-Bench without circular evaluation, OpenVLHarness release", _RELEASE, subtype_column="category"),
    _spec("ERQA", "ERQA", "TABLE1", "spatial", "multi_image_spatial", "test", "multiple_choice",
          "ERQABench.evaluate (option extraction)", "option accuracy", "optional_fallback",
          (), SPATIAL_CAPS, True, "ERQA.tsv", None, "ERQA (Google DeepMind), OpenVLHarness release",
          "Apache-2.0 (ERQA)", subtype_column="question_type", public_fields=("visual_indices",)),
    _spec("EmbSpatialBench", "EmbSpatial-Bench", "TABLE1", "spatial", "egocentric_spatial", "test",
          "multiple_choice", "EmbSpatialBench.evaluate (option extraction)", "option accuracy", "optional_fallback",
          (), SPATIAL_CAPS, False, "EmbSpatialBench.tsv", None, "EmbSpatial-Bench, OpenVLHarness release",
          _RELEASE, subtype_column="relation", public_fields=("options",)),
    _spec("SparBench_tiny", "SparBench", "TABLE1", "spatial", "numerical_spatial", "tiny", "mixed",
          "SparBench.evaluate (choice accuracy and mean relative accuracy per task)", "task accuracy / MRA",
          "none", (), SPATIAL_CAPS + ("coding",), True, "SparBench_tiny.tsv", None,
          "SPAR-Bench tiny subset, OpenVLHarness release", _RELEASE, parent="SparBench",
          subtype_column="task", public_fields=("task", "img_type", "format_type")),
    _spec("MindCubeBench_tiny_raw_qa", "MindCube", "TABLE1", "spatial", "multi_image_spatial", "tiny",
          "multiple_choice", "MindCubeBench.evaluate (option extraction)", "option accuracy", "optional_fallback",
          (), SPATIAL_CAPS, True, "MindCubeBench_tiny_raw_qa.tsv", "images/MindCube.zip",
          "MindCube tiny raw-QA, OpenVLHarness release", _RELEASE, parent="MindCubeBench_raw_qa",
          subtype_column="category", public_fields=("input_prompt",)),
    # ---------------- Tier 2: Appendix B.5 extended search ----------------
    _spec("MMBrowseComp", "MM-BrowseComp", "EXTENDED", "search", "deep_research", "test", "short_text",
          "MMBrowseCompDataset.evaluate (LLM judge, checklist)", "judged accuracy", "required",
          (), SEARCH_CAPS + VISUAL_CAPS, True, "MMBrowseComp.tsv", "images/MMBrowseComp.zip",
          "MM-BrowseComp (encrypted release; decrypted locally)",
          _RELEASE + "; authors ask that decrypted text is not displayed on the open internet",
          subtype_column="category"),
    _spec("VDRBench", "VDR-Bench", "EXTENDED", "search", "deep_research", "test", "short_text",
          "VDRBench.evaluate (LLM judge)", "judged accuracy", "required",
          (), SEARCH_CAPS + VISUAL_CAPS, False, "VDRBench.tsv", "images/VDRBench.zip",
          "VDR-Bench, OpenVLHarness release", "CC BY-NC-SA 4.0", subtype_column="category"),
    _spec("VisBrowseBench", "VisBrowse-Bench", "EXTENDED", "search", "deep_research", "test", "short_text",
          "VisBrowseBenchDataset.evaluate (LLM judge)", "judged accuracy", "required",
          (), SEARCH_CAPS + VISUAL_CAPS, True, "VisBrowseBench.tsv", "images/VisBrowseBench.zip",
          "VisBrowse-Bench (encrypted release; decrypted locally)", _RELEASE, subtype_column="category"),
    _spec("Infoseek_GDM_test", "InfoSeek", "EXTENDED", "search", "visual_search", "test", "short_text",
          "ImageShortQADataset.evaluate (LLM judge, accepted-answer list)", "judged accuracy", "required",
          (), SEARCH_CAPS + VISUAL_CAPS, False, "Infoseek_GDM_test.tsv", "images/Infoseek_GDM.zip",
          "InfoSeek labeled test subset (MMSearch-R1)", "Apache-2.0", subtype_column="area"),
    _spec("EncyclopedicVQA_test", "Encyclopedic-VQA", "EXTENDED", "search", "visual_search", "test",
          "short_text", "ImageShortQADataset.evaluate (LLM judge, accepted-answer list)", "judged accuracy",
          "required", (), SEARCH_CAPS + VISUAL_CAPS, False, "EncyclopedicVQA_test.tsv",
          "images/EncyclopedicVQA.zip", "Encyclopedic-VQA test (Mensink et al., ICCV 2023)", "CC BY 4.0",
          subtype_column="area"),
    # ---------------- Tier 2: Appendix B.4 additional grounded perception ----------------
    _spec("PixmoCount_val", "PixmoCount", "EXTENDED", "perception", "counting", "val", "integer_count",
          "PixmoCount.evaluate (strict count parse)", "exact match, MAE, RMSE", "none",
          (), VISUAL_CAPS, False, "PixmoCount_val.tsv", "images/PixmoCount.zip",
          "allenai/pixmo-count validation (Flickr images; fixed downloadable subset)", "ODC-BY; images per Flickr license"),
    _spec("LVIS_bbox_val_federated", "LVIS (federated)", "EXTENDED", "perception", "detection", "val",
          "bounding_boxes", "LVISBBoxDataset.evaluate (federated COCO AP restricted to evaluated pairs)",
          "box AP, AP50, AP75 (federated)", "none", ("grounding",), ("zoom",), False, None, None,
          "LVIS v1 val annotations (lvis_v1_val.json) + COCO 2017 images", "LVIS: CC BY 4.0; COCO images per Flickr terms",
          subtype_column="is_positive", preparation="lvis_federated",
          notes="Not in the OpenVLHarness release; built with prepare_lvis_federated from the LVIS annotations.",
          public_fields=("category_name", "image_width", "image_height")),
    # ---------------- Tier 3: Official subset aliases ----------------
    _spec("FVQA_test_300", "FVQA-300", "SUBSET", "search", "visual_search", "test_300", "short_text",
          "ImageShortQADataset.evaluate (LLM judge, accepted-answer list)", "judged accuracy", "required",
          (), SEARCH_CAPS + VISUAL_CAPS, False, "FVQA_test_300.tsv", "images/FVQA.zip",
          "Fixed 300-row sample of FVQA_test (random_state=42)", "Apache-2.0", parent="FVQA_test"),
    _spec("Infoseek_GDM_test_300", "InfoSeek-300", "SUBSET", "search", "visual_search", "test_300",
          "short_text", "ImageShortQADataset.evaluate (LLM judge, accepted-answer list)", "judged accuracy",
          "required", (), SEARCH_CAPS + VISUAL_CAPS, False, "Infoseek_GDM_test_300.tsv", "images/Infoseek_GDM.zip",
          "Fixed 300-row sample of Infoseek_GDM_test", "Apache-2.0", parent="Infoseek_GDM_test"),
    _spec("EncyclopedicVQA_test_300", "Encyclopedic-VQA-300", "SUBSET", "search", "visual_search", "test_300",
          "short_text", "ImageShortQADataset.evaluate (LLM judge, accepted-answer list)", "judged accuracy",
          "required", (), SEARCH_CAPS + VISUAL_CAPS, False, "EncyclopedicVQA_test_300.tsv",
          "images/EncyclopedicVQA.zip", "Fixed 300-row sample of EncyclopedicVQA_test", "CC BY 4.0",
          parent="EncyclopedicVQA_test"),
    _spec("SimpleVQA_300", "SimpleVQA-300", "SUBSET", "vqa", "free_form", "test_300", "short_text",
          "SimpleVQA_300.evaluate (LLM judge)", "judged accuracy", "required",
          (), VISUAL_CAPS + SEARCH_CAPS, False, "SimpleVQA_300.tsv", "images/SimpleVQA.zip",
          "300 English SimpleVQA questions evaluated by WebWatcher", _RELEASE, parent="SimpleVQA"),
]}

SUITES = {
    "table1": [name for name, spec in BENCHMARKS.items() if spec.tier == "TABLE1"],
    "extended": [name for name, spec in BENCHMARKS.items() if spec.tier == "EXTENDED"],
    "subsets": [name for name, spec in BENCHMARKS.items() if spec.tier == "SUBSET"],
}
SUITES["primary"] = SUITES["table1"] + SUITES["extended"]
SUITES["all"] = SUITES["primary"] + SUITES["subsets"]

# Release splits with no registered loader (recorded in the inventory, never run).
RELEASE_ONLY = {"WorldVQA_300": "images/WorldVQA.zip"}

# Search benchmarks run with the search profile; everything else with local visual tools.
SEARCH_PROFILE = "configs/benchmarks/search_tools.yaml"
VISUAL_PROFILE = "configs/benchmarks/visual_tools.yaml"


def spec(name: str) -> BenchmarkSpec | None:
    return BENCHMARKS.get(name)


def tool_profile(name: str) -> str:
    item = BENCHMARKS.get(name)
    return SEARCH_PROFILE if item is not None and item.domain == "search" else VISUAL_PROFILE
