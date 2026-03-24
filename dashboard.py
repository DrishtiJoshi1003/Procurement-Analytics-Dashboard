"""
dashboard.py
Procurement Analytics Dashboard — 6-panel visual report.
Extends the NALCO lead-time ML project with business intelligence.

Run:
    python generate_data.py   # first time only
    python dashboard.py
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch
import warnings
warnings.filterwarnings("ignore")

CSV = "procurement_data.csv"

def load():
    df = pd.read_csv(CSV, parse_dates=["order_date", "delivery_date"])
    df["lead_time_variance"] = df["actual_lead_days"] - df["expected_lead_days"]
    df["order_month"] = df["order_date"].dt.to_period("M").astype(str)
    return df

def kpi_box(ax, value, label, color, prefix="", suffix=""):
    ax.set_facecolor(color)
    ax.set_xticks([]); ax.set_yticks([])
    for spine in ax.spines.values(): spine.set_visible(False)
    ax.text(0.5, 0.62, f"{prefix}{value}{suffix}", transform=ax.transAxes,
            ha="center", va="center", fontsize=22, fontweight="bold", color="white")
    ax.text(0.5, 0.28, label, transform=ax.transAxes,
            ha="center", va="center", fontsize=9, color="white", alpha=0.85)

def main():
    df = load()
    print(f"📦 Loaded {len(df)} procurement records\n")

    # ── KPIs ─────────────────────────────────────────────────
    avg_lead     = round(df["actual_lead_days"].mean(), 1)
    otd_rate     = round(df["on_time_delivery"].mean() * 100, 1)
    total_spend  = round(df["total_cost"].sum() / 1e7, 2)   # crores
    top_supplier = df.groupby("supplier_name")["total_cost"].sum().idxmax()
    n_suppliers  = df["supplier_name"].nunique()
    cost_var     = round(df["lead_time_variance"].std(), 1)

    # ── Figure layout ─────────────────────────────────────────
    fig = plt.figure(figsize=(18, 13), facecolor="#1a1a2e")
    gs  = gridspec.GridSpec(3, 4, figure=fig, hspace=0.45, wspace=0.35,
                            left=0.05, right=0.97, top=0.93, bottom=0.06)

    fig.suptitle("Procurement Analytics Dashboard",
                 fontsize=20, fontweight="bold", color="white", y=0.97)

    KPI_COLORS = ["#16213e", "#0f3460", "#533483", "#1a1a2e"]

    # ── Row 0: KPI tiles ──────────────────────────────────────
    kpi_ax0 = fig.add_subplot(gs[0, 0]); kpi_box(kpi_ax0, avg_lead,  "Avg Lead Time (days)", "#2980b9", suffix=" d")
    kpi_ax1 = fig.add_subplot(gs[0, 1]); kpi_box(kpi_ax1, f"{otd_rate}%", "On-Time Delivery Rate", "#27ae60")
    kpi_ax2 = fig.add_subplot(gs[0, 2]); kpi_box(kpi_ax2, f"₹{total_spend}Cr", "Total Procurement Spend", "#8e44ad")
    kpi_ax3 = fig.add_subplot(gs[0, 3]); kpi_box(kpi_ax3, n_suppliers, "Active Suppliers", "#c0392b")

    # ── Panel 1: Lead time by category (box plot) ─────────────
    ax1 = fig.add_subplot(gs[1, :2])
    cats = df["material_category"].unique()
    data = [df[df["material_category"] == c]["actual_lead_days"].values for c in cats]
    bp = ax1.boxplot(data, patch_artist=True, notch=False,
                     medianprops=dict(color="white", linewidth=2))
    BOX_COLORS = ["#3498db", "#e74c3c", "#f39c12", "#2ecc71"]
    for patch, color in zip(bp["boxes"], BOX_COLORS):
        patch.set_facecolor(color); patch.set_alpha(0.8)
    ax1.set_xticks(range(1, len(cats)+1)); ax1.set_xticklabels(cats, color="white", fontsize=9)
    ax1.set_title("Lead Time Distribution by Category", color="white", fontsize=11, pad=8)
    ax1.set_ylabel("Lead Days", color="white", fontsize=9)
    ax1.set_facecolor("#16213e"); ax1.tick_params(colors="white")
    for spine in ax1.spines.values(): spine.set_color("#444")

    # ── Panel 2: Supplier OTD ranking ─────────────────────────
    ax2 = fig.add_subplot(gs[1, 2:])
    sup_otd = (df.groupby("supplier_name")["on_time_delivery"]
               .mean().mul(100).round(1).sort_values())
    colors = ["#e74c3c" if v < 60 else "#f39c12" if v < 80 else "#2ecc71"
              for v in sup_otd.values]
    bars = ax2.barh(sup_otd.index, sup_otd.values, color=colors, height=0.6)
    ax2.axvline(80, color="white", linestyle="--", linewidth=1, alpha=0.5, label="80% target")
    for bar, val in zip(bars, sup_otd.values):
        ax2.text(val + 0.5, bar.get_y() + bar.get_height()/2,
                 f"{val}%", va="center", color="white", fontsize=8)
    ax2.set_title("Supplier On-Time Delivery Rate (%)", color="white", fontsize=11, pad=8)
    ax2.set_xlabel("OTD %", color="white", fontsize=9)
    ax2.set_facecolor("#16213e"); ax2.tick_params(colors="white", labelsize=8)
    ax2.legend(fontsize=8, facecolor="#333", labelcolor="white")
    for spine in ax2.spines.values(): spine.set_color("#444")

    # ── Panel 3: Monthly spend trend ──────────────────────────
    ax3 = fig.add_subplot(gs[2, :2])
    monthly = df.groupby("order_month")["total_cost"].sum().reset_index()
    monthly = monthly.tail(12)
    ax3.fill_between(range(len(monthly)), monthly["total_cost"]/1e5,
                     alpha=0.3, color="#3498db")
    ax3.plot(range(len(monthly)), monthly["total_cost"]/1e5,
             color="#3498db", linewidth=2, marker="o", markersize=5)
    ax3.set_xticks(range(len(monthly)))
    ax3.set_xticklabels(monthly["order_month"], rotation=45, ha="right",
                        color="white", fontsize=7)
    ax3.set_title("Monthly Procurement Spend (₹ Lakhs)", color="white", fontsize=11, pad=8)
    ax3.set_ylabel("₹ Lakhs", color="white", fontsize=9)
    ax3.set_facecolor("#16213e"); ax3.tick_params(colors="white")
    for spine in ax3.spines.values(): spine.set_color("#444")

    # ── Panel 4: Lead time variance heatmap ───────────────────
    ax4 = fig.add_subplot(gs[2, 2:])
    pivot = df.pivot_table(values="lead_time_variance",
                           index="material_category",
                           columns="plant", aggfunc="mean").round(1)
    im = ax4.imshow(pivot.values, cmap="RdYlGn_r", aspect="auto",
                    vmin=-10, vmax=15)
    ax4.set_xticks(range(len(pivot.columns)))
    ax4.set_xticklabels(pivot.columns, color="white", fontsize=9)
    ax4.set_yticks(range(len(pivot.index)))
    ax4.set_yticklabels(pivot.index, color="white", fontsize=9)
    for i in range(len(pivot.index)):
        for j in range(len(pivot.columns)):
            val = pivot.values[i, j]
            if not np.isnan(val):
                ax4.text(j, i, f"{val:.0f}d", ha="center", va="center",
                         color="white", fontsize=9, fontweight="bold")
    plt.colorbar(im, ax=ax4, label="Days Variance", labelpad=6).ax.yaxis.label.set_color("white")
    ax4.set_title("Lead Time Variance: Category × Plant (days)", color="white", fontsize=11, pad=8)
    ax4.set_facecolor("#16213e")

    out = "procurement_dashboard.png"
    plt.savefig(out, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    print(f"✅ Dashboard saved to {out}")
    plt.show()

    # ── Print summary stats ────────────────────────────────────
    print("\n" + "="*55)
    print("  PROCUREMENT KPI SUMMARY")
    print("="*55)
    print(f"  Avg Lead Time       : {avg_lead} days")
    print(f"  On-Time Delivery    : {otd_rate}%")
    print(f"  Total Spend         : ₹{total_spend} Crore")
    print(f"  Active Suppliers    : {n_suppliers}")
    print(f"  Lead Time Std Dev   : {cost_var} days")
    print(f"  Top Supplier (spend): {top_supplier}")

    cat_summary = df.groupby("material_category").agg(
        avg_lead=("actual_lead_days", "mean"),
        otd_pct=("on_time_delivery", lambda x: round(x.mean()*100, 1)),
        total_spend=("total_cost", "sum")
    ).round(1)
    print("\n📦 By Material Category:")
    print(cat_summary.to_string())

if __name__ == "__main__":
    main()
