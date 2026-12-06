"""Plain data shared by every module, and nothing else. Everything here can be saved as JSON
(serialize.py). Times are UTC.
"""
from dataclasses import dataclass, field
from datetime import datetime

from .times import require_aware

SCHEMA_VERSION = 1

TestId = str   # "<test file>::<name>"


@dataclass(kw_only=True)
class Data:
    schema_version: int = SCHEMA_VERSION


# Version control

@dataclass
class CommitInfo(Data):
    sha: str
    parents: list[str]
    date: datetime          # commit date
    message: str = ""


@dataclass
class Hunk(Data):
    """Changed lines, 1-based. A count of 0 means only the other side has lines."""
    old_start: int
    old_lines: int
    new_start: int
    new_lines: int


@dataclass
class FileDiff(Data):
    path: str               # new path; for a deleted file the old one
    status: str             # added | modified | deleted | renamed
    old_path: str | None = None
    hunks: list[Hunk] = field(default_factory=list)
    patch: str = ""         # unified diff with context, for the tagger


@dataclass
class Diff(Data):
    base: str               # "" = the empty tree
    head: str
    files: list[FileDiff] = field(default_factory=list)


@dataclass
class SourceFile(Data):
    path: str
    content: str
    content_hash: str       # of the bytes in the repository


@dataclass
class SourceTree(Data):
    commit: str
    files: list[SourceFile] = field(default_factory=list)


# Static analysis. An entity is identified by its key: name, for a function with its parameter
# types, for a static one with its file. Lines do not matter: entities are compared by hash.

@dataclass
class Entity(Data):
    key: str
    name: str
    kind: str                   # function | isr | macro | variable | type | macro_invocation | register
    file: str
    hash: str = ""              # of the token text; "" for a register, which has no text of its own
    static: bool = False
    params: int | None = None   # of a function or function-like macro
    variadic: bool = False
    register_block: bool = False                            # a macro through which registers are reached
    constants: list[str] = field(default_factory=list)      # of an enum
    indirect_calls: int = 0     # calls through a pointer or member: target unknown


@dataclass
class Mention(Data):
    """A name used by an entity, as one file shows it: not yet linked to anything."""
    source: str                 # key of the entity
    name: str
    usage: str                  # call | read | write | address | type
    args: int | None = None     # argument count of a call
    member: str | None = None   # "CTRL" in X->CTRL
    why: str = ""               # in CodeIndex.unresolved: why it could not be linked


@dataclass
class Reference(Data):
    """An edge of the graph: the source depends on the target."""
    source: str                 # entity keys
    target: str
    kind: str                   # calls | reads | writes | refers | uses_macro | uses_type


@dataclass
class FoundTest(Data):
    """A test case as it is in the code."""
    id: TestId
    name: str
    file: str
    uses: list[str] = field(default_factory=list)     # entity keys or names
    content_hash: str = ""


@dataclass
class FileList(Data):
    """The project files of one commit, paths relative to the repository."""
    sources: list[str] = field(default_factory=list)
    tests: list[str] = field(default_factory=list)


@dataclass
class FileFacts(Data):
    path: str
    entities: list[Entity] = field(default_factory=list)
    mentions: list[Mention] = field(default_factory=list)
    tests: list[FoundTest] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass
class CodeIndex(Data):
    entities: list[Entity] = field(default_factory=list)                       # one per key
    references: list[Reference] = field(default_factory=list)                  # the graph
    referenced_by: dict[str, list[str]] = field(default_factory=dict)          # the reverse graph
    test_map: dict[str, list[TestId]] = field(default_factory=dict)            # entity key -> tests using it
    unresolved: list[Mention] = field(default_factory=list)                    # calls with no target
    warnings: list[str] = field(default_factory=list)


# Tests and tags

# What a tag can name: an aspect that every project has; a feature of the project; one of its
# interfaces, structs or other named objects; hardware or platform.
TAG_CATEGORIES = ("general", "area", "object", "platform")


@dataclass
class Tag(Data):
    name: str
    description: str = ""
    group: str = ""         # the area it belongs to, e.g. a module; optional
    category: str = ""      # of TAG_CATEGORIES; optional


@dataclass
class TagSet(Data):
    tags: list[Tag] = field(default_factory=list)


@dataclass
class TestTags(Data):
    tags: list[str] = field(default_factory=list)          # names from the tag set
    suggested: list[Tag] = field(default_factory=list)     # not in the set, for a person to approve
    slight: list[str] = field(default_factory=list)        # of tags: only slightly touched (half)


@dataclass
class ChangeTags(Data):
    tags: list[str] = field(default_factory=list)          # every tag the change touches
    no_functional_change: bool = False
    slight: list[str] = field(default_factory=list)        # of tags: only slightly touched (half)


@dataclass
class ChangeLabels(Data):
    """What kind of change it is, from closed lists."""
    kinds: list[str] = field(default_factory=list)         # of CHANGE_KINDS
    behaviour: str = "unsure"                              # does the behaviour change: yes | no | unsure


CHANGE_KINDS = ("logic_fix", "new_behaviour", "refactor_no_behaviour", "constant_or_config",
                "error_or_validation", "timing_or_interrupt", "interface_change", "memory_or_resource",
                "build_or_preprocessor", "test_only", "comment_or_format_only", "other", "unsure")


@dataclass
class TestCase(Data):
    id: TestId
    name: str
    file: str
    tags: list[str] = field(default_factory=list)
    tagged_by: str = "llm"                  # llm | person
    requirements: list[str] = field(default_factory=list)
    spec: str = ""
    description: str = ""
    active: bool = True
    suggested_tags: list[Tag] = field(default_factory=list)    # wait for a developer's approval
    slight: list[str] = field(default_factory=list)         # of tags: only slightly touched (half)

    def __post_init__(self):
        if self.tagged_by not in ("llm", "person"):
            raise ValueError(f"{self.id}: tagged_by must be llm or person, not {self.tagged_by!r}")


@dataclass
class TestRun(Data):
    test: TestId
    commit: str
    date: datetime
    outcome: str                            # passed | failed
    duration_s: float | None = None
    source: str = "imported"                # imported | recorded
    selected_by_tool: bool = False
    full_run: bool = False                  # all tests of the commit ran
    provisional: bool = False               # not a commit of main

    def __post_init__(self):
        require_aware(self.date)
        if self.outcome not in ("passed", "failed"):
            raise ValueError(f"{self.test}: outcome must be passed or failed, not {self.outcome!r}")
        if self.source not in ("imported", "recorded"):
            raise ValueError(f"{self.test}: source must be imported or recorded, not {self.source!r}")


@dataclass
class CommitRecord(Data):
    """One commit of a history of old results."""
    commit: str
    date: datetime
    full_run: bool = False
    runs: list[TestRun] = field(default_factory=list)


@dataclass
class SimulatedChange(Data):
    """A change made to fail on purpose, for training only."""
    sha: str
    parent: str
    source_commit: str                      # the real commit it was made from
    runs: list[TestRun] = field(default_factory=list)


@dataclass
class CatalogChange(Data):
    changed: list[TestCase] = field(default_factory=list)     # new or updated entries
    inactive: list[TestId] = field(default_factory=list)      # no longer found


# Model inputs and results

@dataclass
class ChangeContext(Data):
    base: str
    head: CommitInfo
    diff: Diff
    changed: list[Entity] = field(default_factory=list)
    index: CodeIndex | None = None
    change_tags: ChangeTags | None = None   # None = tagger off
    runs: list[TestRun] = field(default_factory=list)     # older runs only
    commits: list[str] = field(default_factory=list)      # main commits in order, oldest first
    old_index: CodeIndex | None = None      # graph before the change, where removed entities are linked
    tag_groups: dict[str, str] = field(default_factory=dict)     # tag -> its group, where it has one
    change_labels: ChangeLabels | None = None                    # None = not asked
    tag_categories: dict[str, str] = field(default_factory=dict)  # tag -> its category, where it has one
    past_tags: dict[str, ChangeTags] = field(default_factory=dict)  # commit -> the tags it had (co-occurrence relevance)


@dataclass
class FeatureTable(Data):
    columns: list[str] = field(default_factory=list)
    tests: list[TestId] = field(default_factory=list)      # one per row; training rows may repeat a test
    values: list[list[float | None]] = field(default_factory=list)   # None = missing


@dataclass
class TrainingSet(Data):
    rows: FeatureTable = field(default_factory=FeatureTable)
    labels: list[bool] = field(default_factory=list)      # True = failed
    weights: list[float] = field(default_factory=list)


@dataclass
class ModelMeta(Data):
    module: str                             # risk module and its version
    module_version: str
    trained_on: str | None = None           # commit
    features: list[str] = field(default_factory=list)
    history_variant: str = ""
    input_transform: str = "none"           # applied to the rows it learned from, and to predict


@dataclass
class CampaignSettings(Data):
    theta_lo: float
    theta_hi: float
    target_share: float = 0.05      # average mode: average share of the suite time over the changes
    window: int = 100               # average mode: how many earlier changes tune the threshold
    cap_share: float = 0.0          # average mode: one change takes at most this many times the target; 0 = no cap
    gate_risk: float = 0.8          # a change flagged "no functional change" still runs tests with risk >= this (above 1 = none)
    explore_share: float = 0.0      # extra time for random tests the campaign did not choose, as a share of the budget; 0 = off
    explore_seed: int = 1           # with the commit, fixes which tests are drawn
    explore_max_weight: float = 20.0    # training weight of an explored run is 1 / pick probability, at most this


@dataclass
class CampaignItem(Data):
    test: TestId
    risk: float
    duration_s: float
    efficiency: float


@dataclass
class Campaign(Data):
    items: list[CampaignItem] = field(default_factory=list)   # in run order
    budget_s: float = 0.0


@dataclass
class Exploration(Data):
    """The random extra tests of a round: drawn from the tests the campaign did not choose, each with
    the same probability. A run of such a test weighs 1 / probability in training."""
    probability: float
    seed: int
    items: list[CampaignItem] = field(default_factory=list)   # the drawn tests (efficiency 0)


@dataclass
class Round(Data):
    """What the tool did for one change."""
    commit: str
    date: datetime                          # commit date
    budget_s: float | None = None
    changed: list[Entity] = field(default_factory=list)
    change_tags: ChangeTags | None = None
    features: FeatureTable | None = None
    risks: dict[str, float] = field(default_factory=dict)
    campaign: Campaign | None = None
    model_version: str | None = None
    theta_lo: float | None = None
    theta_hi: float | None = None
    modules: dict[str, str] = field(default_factory=dict)    # interface -> "name@version"
    recall: bool = False                    # recall mode: the campaign did not decide what ran
    exploration: Exploration | None = None  # random extra tests; None = none were drawn


@dataclass
class State(Data):
    last_analyzed_commit: str | None = None
    current_model: str | None = None        # the model in use


@dataclass
class Metrics(Data):
    """One campaign against what really happened. None = not defined."""
    caught: int                             # failures
    missed: int
    recall: float | None = None
    precision: float | None = None
    f1: float | None = None
    time_s: float = 0.0
    tests_run: int = 0                      # chosen tests that have a recorded outcome
    apfdc: float | None = None              # only for an order of all tests that ran


@dataclass
class ChangeResult(Data):
    """How one method did on one change."""
    commit: str
    overall: Metrics                        # all failures
    new: Metrics                            # only tests that did not fail the time before
    repeat: Metrics                         # only tests that did
    full_time_s: float                      # of all tests that ran
    apfdc: float | None = None
    tests_total: int = 0                    # tests with a recorded outcome


@dataclass
class MethodResult(Data):
    """One method or setting over the evaluated changes: one row of a report table."""
    table: str
    method: str
    changes: list[ChangeResult] = field(default_factory=list)
    repeats: int = 1                        # runs with different random seeds, all in `changes`
