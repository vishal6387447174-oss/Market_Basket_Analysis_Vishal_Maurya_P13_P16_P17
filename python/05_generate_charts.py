"""Generate publication-ready analytical charts for insights and demo presentation."""

from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "data" / "processed"
CHARTS_DIR = ROOT / "docs" / "charts"


def generate_charts() -> None:
    """Render Top-10 Lift, Top-10 Support, and Basket Size Distribution PNGs."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams["figure.facecolor"] = "#FFFFFF"
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"

    # 1. Top 10 Pairs by Lift
    lift_df = pd.read_csv(PROCESSED_DIR / "top10_pairs_by_lift.csv").copy()
    lift_df["pair"] = lift_df["item_a_name"] + " + " + lift_df["item_b_name"]
    lift_df = lift_df.sort_values("lift", ascending=True)

    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=160)
    bars = ax.barh(lift_df["pair"], lift_df["lift"], color="#0F766E")
    ax.axvline(1.0, color="#DC2626", linestyle="--", linewidth=1.2, label="Independence Baseline (Lift = 1.0)")
    for bar, cnt in zip(bars, lift_df["pair_basket_count"]):
        ax.text(bar.get_width() + 0.015, bar.get_y() + bar.get_height() / 2,
                f"{bar.get_width():.3f} (n={cnt})", va="center", fontsize=8.5, color="#0F172A")
    ax.set_xlim(0, 1.75)
    ax.set_xlabel("Lift")
    ax.set_title("Top 10 Item Pairs by Lift (Pair Count >= 30, Non-Rare Items)", fontweight="bold", pad=22)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.07), ncol=1, frameon=True)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "top10_pairs_lift.png", dpi=160)
    plt.close(fig)

    # 2. Top 10 Pairs by Support
    sup_df = pd.read_csv(PROCESSED_DIR / "top10_pairs_by_support.csv").copy()
    sup_df["pair"] = sup_df["item_a_name"] + " + " + sup_df["item_b_name"]
    sup_df = sup_df.sort_values("pair_basket_count", ascending=True)

    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=160)
    bars = ax.barh(sup_df["pair"], sup_df["pair_basket_count"], color="#1D4ED8")
    for bar, lift_val in zip(bars, sup_df["lift"]):
        ax.text(bar.get_width() + 3, bar.get_y() + bar.get_height() / 2,
                f"{int(bar.get_width())} (lift={lift_val:.2f})", va="center", fontsize=8.5, color="#0F172A")
    ax.set_xlim(0, 265)
    ax.set_xlabel("Co-occurring Baskets")
    ax.set_title("Top 10 Item Pairs by Co-Occurrence Volume (Support)", fontweight="bold")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "top10_pairs_support.png", dpi=160)
    plt.close(fig)

    # 3. Basket Size Distribution
    baskets_df = pd.read_csv(PROCESSED_DIR / "dim_baskets.csv")
    dist = baskets_df["basket_item_count"].value_counts().sort_index()

    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=160)
    bars = ax.bar(dist.index.astype(str), dist.values, color="#334155")
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 150, f"{int(h):,}", ha="center", fontsize=8.5, color="#0F172A")
    ax.set_ylim(0, max(dist.values) * 1.12)
    ax.set_xlabel("Unique Items in Basket")
    ax.set_ylabel("Number of Baskets")
    ax.set_title("Basket Size Distribution (N = 14,963 Baskets)", fontweight="bold")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "basket_size_distribution.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    generate_charts()
    print("Generated charts in docs/charts/")
