"""Generate star_schema_diagram.png and notebooks/market_basket_analysis.ipynb."""

from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import nbformat as nbf

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
NB_DIR = ROOT / "notebooks"


def draw_star_schema() -> None:
    """Render a clean Star Schema ER diagram as PNG."""
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(14, 9), dpi=160)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 9)
    ax.axis("off")
    fig.patch.set_facecolor("#F8FAFC")

    def draw_box(x: float, y: float, w: float, h: float, title: str, fields: list[str], header_color: str) -> None:
        box = patches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.06,rounding_size=0.12",
            linewidth=1.5, edgecolor="#334155", facecolor="#FFFFFF"
        )
        ax.add_patch(box)
        header_h = 0.48
        header = patches.FancyBboxPatch(
            (x, y + h - header_h), w, header_h, boxstyle="round,pad=0.06,rounding_size=0.12",
            linewidth=1.2, edgecolor="#334155", facecolor=header_color
        )
        ax.add_patch(header)
        ax.text(x + w / 2, y + h - header_h / 2, title, ha="center", va="center",
                color="#FFFFFF", fontsize=11, fontweight="bold", family="DejaVu Sans")
        line_y = y + h - header_h - 0.25
        for f in fields:
            ax.text(x + 0.16, line_y, f, ha="left", va="center", color="#0F172A", fontsize=9.2, family="DejaVu Sans")
            line_y -= 0.28

    # Central Fact Table
    draw_box(
        4.7, 3.1, 4.6, 2.7,
        "FACT_BASKET_LINES (Fact)",
        [
            "PK  line_key (INT)",
            "FK  basket_key -> DIM_BASKETS",
            "FK  customer_key -> DIM_CUSTOMERS",
            "FK  date_key -> DIM_DATE",
            "FK  item_key -> DIM_ITEMS",
            "    quantity (INT = 1)",
            "    raw_occurrences (INT)",
        ],
        "#1D4ED8",
    )

    # Dimension Tables
    draw_box(
        0.4, 5.7, 3.6, 2.7,
        "DIM_DATE (Date Table)",
        [
            "PK  date_key (YYYYMMDD)",
            "    full_date (DATE, unique)",
            "    year, quarter, quarter_label",
            "    month_num, month_name",
            "    year_month",
            "    day_of_week_name, is_weekend",
        ],
        "#0F766E",
    )

    draw_box(
        10.0, 5.7, 3.6, 2.5,
        "DIM_CUSTOMERS",
        [
            "PK  customer_key (INT)",
            "    total_baskets",
            "    total_unique_items",
            "    first_purchase_date",
            "    last_purchase_date",
            "    customer_segment",
        ],
        "#0F766E",
    )

    draw_box(
        0.4, 0.5, 3.6, 2.7,
        "DIM_ITEMS",
        [
            "PK  item_key (INT)",
            "    item_name, item_display_name",
            "    item_category",
            "    basket_frequency",
            "    item_support",
            "    is_rare_item_lt10, lt5",
        ],
        "#0F766E",
    )

    draw_box(
        10.0, 0.5, 3.6, 2.7,
        "DIM_BASKETS",
        [
            "PK  basket_key (INT)",
            "    basket_id (Member_Date)",
            "FK  customer_key, date_key",
            "    basket_item_count",
            "    raw_line_count",
            "    is_single_item_basket, tier",
        ],
        "#0F766E",
    )

    # Analytical Rules Output Table (for Power BI Pair Matrix)
    draw_box(
        4.7, 0.25, 4.6, 1.9,
        "ITEM_PAIR_RULES_ALL (Aggregated)",
        [
            "PK  pair_key (INT)",
            "    item_a_key, item_b_key",
            "    pair_basket_count, pair_support",
            "    confidence_a_to_b, confidence_b_to_a",
            "    lift, jaccard, meets_min_30",
        ],
        "#7C3AED",
    )

    # Connector arrows (1-to-Many from Dim -> Fact)
    arrow_kw = dict(arrowstyle="-|>", lw=1.8, color="#475569", mutation_scale=14)
    ax.annotate("", xy=(4.7, 5.1), xytext=(4.0, 6.4), arrowprops=arrow_kw)
    ax.text(4.05, 5.95, "1 : *", fontsize=9.5, fontweight="bold", color="#334155")

    ax.annotate("", xy=(9.3, 5.1), xytext=(10.0, 6.4), arrowprops=arrow_kw)
    ax.text(9.45, 5.95, "1 : *", fontsize=9.5, fontweight="bold", color="#334155")

    ax.annotate("", xy=(4.7, 3.7), xytext=(4.0, 2.3), arrowprops=arrow_kw)
    ax.text(4.05, 3.1, "1 : *", fontsize=9.5, fontweight="bold", color="#334155")

    ax.annotate("", xy=(9.3, 3.7), xytext=(10.0, 2.3), arrowprops=arrow_kw)
    ax.text(9.45, 3.1, "1 : *", fontsize=9.5, fontweight="bold", color="#334155")

    ax.annotate("", xy=(7.0, 2.15), xytext=(7.0, 3.1), arrowprops=dict(arrowstyle="<->", lw=1.4, ls="--", color="#7C3AED"))
    ax.text(7.15, 2.55, "Self-Join Pair Rules", fontsize=9, color="#6D28D9", fontweight="bold")

    ax.text(
        7.0, 8.75,
        "Market Basket Analysis — Star Schema & Analytical Pair Layer",
        ha="center", va="center", fontsize=14, fontweight="bold", color="#0F172A"
    )
    plt.tight_layout()
    plt.savefig(DOCS_DIR / "star_schema_diagram.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def build_notebook() -> None:
    """Create a clean, runnable Jupyter notebook covering the full MBA workflow."""
    NB_DIR.mkdir(parents=True, exist_ok=True)
    nb = nbf.v4.new_notebook()
    cells = [
        nbf.v4.new_markdown_cell(
            "# Market Basket Analysis — Retail Grocery Transactions\n"
            "End-to-end workflow: data profiling, edge-case cleaning (duplicate lines, single-item baskets, rare items), "
            "star-schema generation, association rule mining (support, confidence, lift), and SQL vs Python parity validation."
        ),
        nbf.v4.new_code_cell(
            "import json\n"
            "from pathlib import Path\n"
            "import pandas as pd\n"
            "import sys\n\n"
            "ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()\n"
            "sys.path.insert(0, str(ROOT / 'python'))\n"
            "print('Workspace root:', ROOT)"
        ),
        nbf.v4.new_code_cell(
            "import importlib\n"
            "clean_mod = importlib.import_module('01_clean_and_prepare')\n"
            "rules_mod = importlib.import_module('02_association_rules')\n"
            "val_mod = importlib.import_module('03_validate_sql_vs_python')\n\n"
            "cleaning_log = clean_mod.build_star_schema()\n"
            "kpis = rules_mod.compute_association_rules()\n"
            "validation = val_mod.validate_sql_vs_python()\n"
            "print(json.dumps({'kpis': kpis, 'validation': validation}, indent=2))"
        ),
        nbf.v4.new_code_cell(
            "top10_lift = pd.read_csv(ROOT / 'data' / 'processed' / 'top10_pairs_by_lift.csv')\n"
            "top10_support = pd.read_csv(ROOT / 'data' / 'processed' / 'top10_pairs_by_support.csv')\n"
            "print('Top 10 Pairs by Lift (pair_basket_count >= 30):')\n"
            "display(top10_lift[['item_a_name', 'item_b_name', 'pair_basket_count', 'pair_support', 'confidence_a_to_b', 'confidence_b_to_a', 'lift']])\n"
            "print('Top 10 Pairs by Support:')\n"
            "display(top10_support[['item_a_name', 'item_b_name', 'pair_basket_count', 'pair_support', 'confidence_a_to_b', 'confidence_b_to_a', 'lift']])"
        ),
    ]
    nb["cells"] = cells
    with open(NB_DIR / "market_basket_analysis.ipynb", "w", encoding="utf-8") as fh:
        nbf.write(nb, fh)


if __name__ == "__main__":
    draw_star_schema()
    build_notebook()
    print("Generated star_schema_diagram.png and market_basket_analysis.ipynb")
