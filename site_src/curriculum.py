"""Course structure: 10 modules, 100 lessons. Lesson data lives in lessons_*.py."""
from htmlkit import fmt

MODULES = [
    {
        "num": 1, "slug": "orientation", "title": "Orientation & First Contact", "range": (1, 10),
        "tagline": "Understand what Unix Vault is, meet the four tool types, map the repo, and activate the Vault for the first time in chat.",
        "outcome": "Activate, read and close the Vault from any conversation state, and name the files behind it.",
    },
    {
        "num": 2, "slug": "reading-screens", "title": "Reading Every Screen", "range": (11, 20),
        "tagline": "Learn the strict template contract and tour the S01–S16 starting screens line by line.",
        "outcome": "Recognise valid screen text, spot whitespace mistakes, and predict which screen follows each Main menu reply.",
    },
    {
        "num": 3, "slug": "manual-picking", "title": "Manual Picking & the Selected Loop", "range": (21, 30),
        "tagline": "Drive the picker by hand, toggle picks, search the catalog, and refine the Selected list until it is right.",
        "outcome": "Select, refine, remove and install a set of tools without using AI suggestions.",
    },
    {
        "num": 4, "slug": "ai-suggestions", "title": "AI Suggestions", "range": (31, 40),
        "tagline": "Pull apart the deterministic keyword ranker behind “AI will suggest” and learn to steer it.",
        "outcome": "Explain why any entry was suggested and write project descriptions that retrieve the right picks, including rule extras.",
    },
    {
        "num": 5, "slug": "installing-health", "title": "Installing & Health Checks", "range": (41, 50),
        "tagline": "Follow an install from source detection through downloads, registry files, keys, health checks and sessions.",
        "outcome": "Read an install report, locate every file it wrote, and diagnose any waiting or failed entry.",
    },
    {
        "num": 6, "slug": "catalog-packs", "title": "Customizing the Catalog & Packs", "range": (51, 60),
        "tagline": "Edit plugins.txt safely, grow packs with expansions, and use listing capacity and binding rules deliberately.",
        "outcome": "Add, remove, validate and bundle entries, then design an expansion pack with clear rules.",
    },
    {
        "num": 7, "slug": "sharing-backups", "title": "Sharing, Importing & Backups", "range": (61, 70),
        "tagline": "Move setups between machines, import MCP configurations, and use backup, restore and reset without losing work.",
        "outcome": "Export, import, back up, restore and reset the Vault confidently and safely.",
    },
    {
        "num": 8, "slug": "templates-api", "title": "Templates, Agents & Web API", "range": (71, 80),
        "tagline": "Scaffold new entries, read the integration layout, and exercise the /api/vault endpoints that power the web page.",
        "outcome": "Create entries from templates and explain how the web app and JSON API drive the same engine.",
    },
    {
        "num": 9, "slug": "workflows-troubleshooting", "title": "Power Workflows & Troubleshooting", "range": (81, 90),
        "tagline": "Assemble real stacks for design, games, research and repo work — then fix protocol, validation and install problems.",
        "outcome": "Run complete real-world workflows and resolve the error messages users hit most.",
    },
    {
        "num": 10, "slug": "capstone", "title": "Capstone & Maintenance", "range": (91, 100),
        "tagline": "Plan, install, document, customise, back up and audit a full project — then keep contributing to Unix Vault.",
        "outcome": "Complete an end-to-end Vault project from memory and keep the repo healthy afterwards.",
    },
]

for _m in MODULES:
    _m["lo"], _m["hi"] = _m["range"]
    _m["file"] = f"module-{_m['num']:02d}-{_m['slug']}.html"


def module_for(lesson_num):
    for m in MODULES:
        if m["lo"] <= lesson_num <= m["hi"]:
            return m
    raise ValueError(f"no module for lesson {lesson_num}")


def L(num, title, goal, steps, explain, how, check):
    """One authored lesson. Text fields accept `inline code` and **bold**."""
    return {
        "num": num, "title": title, "goal": goal, "steps": list(steps),
        "explain": explain, "how": how, "check": check,
    }


def load_lessons():
    """Import the five lesson data parts and validate the 1..100 sequence."""
    parts = []
    for name in ("lessons_a", "lessons_b", "lessons_c", "lessons_d", "lessons_e",
                 "lessons_f", "lessons_g", "lessons_h", "lessons_i", "lessons_j"):
        mod = __import__(name)
        parts.extend(mod.LESSONS)
    parts.sort(key=lambda x: x["num"])
    nums = [x["num"] for x in parts]
    if nums != list(range(1, 101)):
        missing = sorted(set(range(1, 101)) - set(nums))
        dupes = sorted({n for n in nums if nums.count(n) > 1})
        raise SystemExit(f"Lesson numbering broken. missing={missing} dupes={dupes} total={len(nums)}")
    for item in parts:
        m = module_for(item["num"])
        item["module"] = m
        if len(item["steps"]) < 3:
            raise SystemExit(f"Lesson {item['num']} needs at least 3 tutorial steps")
    return parts


def paragraphs(text):
    """Turn a `\\n\\n`-separated plain text field into formatted <p> blocks."""
    return "".join(f"<p>{fmt(p.strip())}</p>" for p in text.split("\n\n") if p.strip())
