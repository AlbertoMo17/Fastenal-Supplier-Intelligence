
# ============================================================
# FASTENAL | SUPPLIER INTELLIGENCE & OPTIMIZATION SYSTEM
# Supplier ranking, tariff analysis and Incoterm comparison
# ============================================================

import pandas as pd
import ipywidgets as widgets
from IPython.display import display, HTML, clear_output

# ============================================================
# 1. SUPPLIER DATABASE - SIMULATED DATA
# All values are illustrative and expressed in USD.
# ============================================================

suppliers = pd.DataFrame([

    {
        "Supplier": "Supplier A", "Country": "USA",
        "SKU": "SKU01", "Price": 970,
        "Incoterm": "FCA", "Tariff": 0,
        "Freight": 70, "Insurance": 10,
        "Other": 35, "Quality": 98, "Delivery": 5
    },
    {
        "Supplier": "Supplier B", "Country": "USA",
        "SKU": "SKU01", "Price": 1030,
        "Incoterm": "DAP", "Tariff": 0,
        "Freight": 0, "Insurance": 0,
        "Other": 35, "Quality": 97, "Delivery": 6
    },
    {
        "Supplier": "Supplier C", "Country": "USA",
        "SKU": "SKU01", "Price": 900,
        "Incoterm": "EXW", "Tariff": 0,
        "Freight": 110, "Insurance": 12,
        "Other": 100, "Quality": 96, "Delivery": 8
    },
    {
        "Supplier": "Supplier D", "Country": "USA",
        "SKU": "SKU01", "Price": 1100,
        "Incoterm": "DDP", "Tariff": 0,
        "Freight": 0, "Insurance": 0,
        "Other": 0, "Quality": 99, "Delivery": 5
    },
    {
        "Supplier": "Supplier E", "Country": "China",
        "SKU": "SKU01", "Price": 780,
        "Incoterm": "CIF", "Tariff": 15,
        "Freight": 0, "Insurance": 0,
        "Other": 75, "Quality": 91, "Delivery": 25
    },
    {
        "Supplier": "Supplier F", "Country": "USA",
        "SKU": "SKU01", "Price": 1000,
        "Incoterm": "CIP", "Tariff": 0,
        "Freight": 0, "Insurance": 0,
        "Other": 75, "Quality": 98, "Delivery": 7
    },
    {
        "Supplier": "Supplier G", "Country": "USA",
        "SKU": "SKU02", "Price": 650,
        "Incoterm": "FCA", "Tariff": 0,
        "Freight": 55, "Insurance": 8,
        "Other": 30, "Quality": 98, "Delivery": 4
    },
    {
        "Supplier": "Supplier H", "Country": "USA",
        "SKU": "SKU02", "Price": 700,
        "Incoterm": "DAP", "Tariff": 0,
        "Freight": 0, "Insurance": 0,
        "Other": 30, "Quality": 97, "Delivery": 5
    },
    {
        "Supplier": "Supplier I", "Country": "China",
        "SKU": "SKU02", "Price": 500,
        "Incoterm": "CIF", "Tariff": 20,
        "Freight": 0, "Insurance": 0,
        "Other": 65, "Quality": 90, "Delivery": 22
    }
])

# ============================================================
# 2. WEIGHT CONFIGURATION
# ============================================================

weights = {
    "Cost Score": 0.40,
    "Tariff Score": 0.20,
    "Incoterm Score": 0.15,
    "Quality Score": 0.15,
    "Delivery Score": 0.10
}

# Incoterm convenience score for Fastenal
incoterm_scores = {
    "EXW": 50,
    "FCA": 75,
    "FOB": 70,
    "CPT": 80,
    "CIP": 85,
    "CIF": 80,
    "DAP": 95,
    "DPU": 95,
    "DDP": 100
}

incoterm_descriptions = {
    "EXW": "Buyer assumes most transportation responsibilities.",
    "FCA": "Seller delivers goods to the agreed carrier.",
    "FOB": "Seller delivers goods on board the vessel.",
    "CPT": "Seller pays carriage to the agreed destination.",
    "CIP": "Seller pays carriage and insurance.",
    "CIF": "Seller pays maritime freight and insurance.",
    "DAP": "Seller transports goods to destination; buyer handles import.",
    "DPU": "Seller transports and unloads goods at destination.",
    "DDP": "Seller assumes import clearance and duties."
}

# ============================================================
# 3. LANDED COST CALCULATION
# ============================================================

def calculate_cost(row):

    # Illustrative buyer-paid costs based on the Incoterm
    logistics = (
        row["Freight"] +
        row["Insurance"] +
        row["Other"]
    )

    # Simplified customs valuation base
    customs_base = (
        row["Price"] +
        row["Freight"] +
        row["Insurance"]
    )

    estimated_tariff = (
        customs_base * row["Tariff"] / 100
    )

    # DDP quotation is assumed to include import duties
    tariff_added = (
        0 if row["Incoterm"] == "DDP"
        else estimated_tariff
    )

    landed_cost = (
        row["Price"] +
        logistics +
        tariff_added
    )

    return pd.Series({
        "Logistics Cost": logistics,
        "Estimated Tariff Cost": estimated_tariff,
        "Tariff Added": tariff_added,
        "Landed Cost": landed_cost
    })


costs = suppliers.apply(calculate_cost, axis=1)
suppliers = pd.concat([suppliers, costs], axis=1)

# ============================================================
# 4. SUPPLIER RANKING
# ============================================================

def calculate_ranking(data):

    data = data.copy()

    # Lower total cost = better score
    minimum_cost = data["Landed Cost"].min()

    data["Cost Score"] = (
        minimum_cost / data["Landed Cost"] * 100
    )

    # Lower tariff = better score
    minimum_tariff = data["Tariff"].min()

    if minimum_tariff == 0:
        data["Tariff Score"] = (
            100 - data["Tariff"] * 100 / 100
        ).clip(0, 100)
    else:
        data["Tariff Score"] = (
            minimum_tariff / data["Tariff"] * 100
        )

    # Incoterm score
    data["Incoterm Score"] = (
        data["Incoterm"].map(incoterm_scores)
    )

    # Higher quality = better score
    data["Quality Score"] = data["Quality"]

    # Faster delivery = better score
    minimum_delivery = data["Delivery"].min()

    data["Delivery Score"] = (
        minimum_delivery / data["Delivery"] * 100
    )

    # Weighted final score
    data["Final Score"] = (
        data["Cost Score"] * weights["Cost Score"] +
        data["Tariff Score"] * weights["Tariff Score"] +
        data["Incoterm Score"] * weights["Incoterm Score"] +
        data["Quality Score"] * weights["Quality Score"] +
        data["Delivery Score"] * weights["Delivery Score"]
    )

    # Rank from BEST to WORST
    data = data.sort_values(
        "Final Score",
        ascending=False
    ).reset_index(drop=True)

    data.insert(0, "Ranking", range(1, len(data) + 1))

    return data


# ============================================================
# 5. HTML RESULT COMPONENTS
# ============================================================

def show_best_supplier(best, sku):

    display(HTML(f"""
    <div style="
        background:#eaf5ed;
        border-left:6px solid #25834b;
        padding:22px;
        border-radius:10px;
        font-family:Arial;
        margin:15px 0;">

        <h2 style="color:#176b3a;margin-top:0;">
        BEST SUPPLIER RECOMMENDATION
        </h2>

        <h1 style="color:#176b3a;font-size:30px;">
        {best['Supplier']}
        </h1>

        <h2>${best['Landed Cost']:,.2f} USD</h2>

        <p><b>SKU:</b> {sku}</p>
        <p><b>Country:</b> {best['Country']}</p>
        <p><b>Final Weighted Score:</b>
        {best['Final Score']:.2f}/100</p>

        <hr>

        <p><b>Incoterm:</b> {best['Incoterm']}</p>
        <p><b>Tariff:</b> {best['Tariff']}%</p>
        <p><b>Estimated Tariff Cost:</b>
        ${best['Estimated Tariff Cost']:,.2f}</p>
        <p><b>Logistics Cost:</b>
        ${best['Logistics Cost']:,.2f}</p>
        <p><b>Quality:</b> {best['Quality']}%</p>
        <p><b>Delivery:</b> {best['Delivery']} days</p>

        <hr>

        <b>Why is this supplier recommended?</b>
        <p>
        {incoterm_descriptions[best['Incoterm']]}
        The supplier achieved the highest weighted score
        among the evaluated alternatives.
        </p>

    </div>
    """))


# ============================================================
# 6. BEST SUPPLIER + COMPLETE RANKING
# ============================================================

def recommend_supplier(sku):

    data = suppliers[
        suppliers["SKU"] == sku
    ].copy()

    ranking = calculate_ranking(data)

    # FIRST: show the best supplier
    best = ranking.iloc[0]

    show_best_supplier(best, sku)

    # SECOND: show ranking
    print("SUPPLIER RANKING | BEST TO WORST")

    display(
        ranking[[
            "Ranking",
            "Supplier",
            "Country",
            "Incoterm",
            "Landed Cost",
            "Tariff",
            "Quality",
            "Delivery",
            "Final Score"
        ]].style.format({
            "Landed Cost": "${:,.2f}",
            "Tariff": "{:.1f}%",
            "Quality": "{:.1f}%",
            "Final Score": "{:.2f}"
        }).background_gradient(
            subset=["Final Score"],
            cmap="RdYlGn"
        )
    )

    # THIRD: indicator comparison
    print("\nWEIGHTED EVALUATION")

    print("Landed Cost: 40%")
    print("Tariff: 20%")
    print("Incoterm: 15%")
    print("Quality: 15%")
    print("Delivery Time: 10%")

    # FOURTH: detailed comparison
    print("\nDETAILED COST COMPARISON")

    display(
        ranking[[
            "Supplier",
            "Price",
            "Logistics Cost",
            "Estimated Tariff Cost",
            "Landed Cost",
            "Incoterm"
        ]].style.format({
            "Price": "${:,.2f}",
            "Logistics Cost": "${:,.2f}",
            "Estimated Tariff Cost": "${:,.2f}",
            "Landed Cost": "${:,.2f}"
        })
    )


# ============================================================
# 7. SUPPLIER DIRECTORY
# ============================================================

def show_directory():

    print("FASTENAL | COMPLETE SUPPLIER DIRECTORY")

    display(
        suppliers[[
            "Supplier",
            "Country",
            "SKU",
            "Price",
            "Incoterm",
            "Tariff",
            "Quality",
            "Delivery"
        ]].style.format({
            "Price": "${:,.2f}",
            "Tariff": "{:.1f}%"
        })
    )

    print("\nTotal suppliers:", len(suppliers))
    print(
        "USA suppliers:",
        len(suppliers[suppliers["Country"] == "USA"])
    )


# ============================================================
# 8. INCOTERM COMPARISON
# ============================================================

def compare_incoterms(sku):

    data = suppliers[
        suppliers["SKU"] == sku
    ].copy()

    ranking = calculate_ranking(data)

    print(f"INCOTERM COMPARISON | {sku}")

    display(
        ranking[[
            "Ranking",
            "Supplier",
            "Incoterm",
            "Price",
            "Logistics Cost",
            "Estimated Tariff Cost",
            "Landed Cost",
            "Final Score"
        ]].style.format({
            "Price": "${:,.2f}",
            "Logistics Cost": "${:,.2f}",
            "Estimated Tariff Cost": "${:,.2f}",
            "Landed Cost": "${:,.2f}",
            "Final Score": "{:.2f}"
        })
    )

    print("\nINCOTERM DEFINITIONS")

    for term in ranking["Incoterm"].unique():
        print(f"\n{term}: {incoterm_descriptions[term]}")


# ============================================================
# 9. USER QUERY PROCESSOR
# ============================================================

def process_query(question, selected_sku):

    q = question.lower().strip()

    # SKU can be detected in the written query
    if "sku02" in q or "spacer" in q:
        sku = "SKU02"
    elif "sku01" in q or "screw" in q or "tornillo" in q:
        sku = "SKU01"
    else:
        sku = selected_sku

    # Supplier directory
    if any(word in q for word in [
        "listado", "lista de proveedores",
        "directorio", "todos los proveedores",
        "muéstrame los proveedores",
        "muestrame los proveedores",
        "supplier list", "all suppliers"
    ]):
        show_directory()

    # Incoterm comparison
    elif any(word in q for word in [
        "incoterm", "comparar", "comparativa",
        "compare", "comparison"
    ]):
        compare_incoterms(sku)

    # Best supplier recommendation
    elif any(word in q for word in [
        "mejor", "conviene", "recomienda",
        "recomendación", "recomendacion",
        "best supplier", "recommend",
        "ranking", "proveedor para"
    ]):
        recommend_supplier(sku)

    else:
        print("Please select a valid query.")
        print("Examples:")
        print("- ¿Qué proveedor me conviene más?")
        print("- Dame el listado de proveedores")
        print("- Compara los Incoterms")
        print("- Mejor proveedor para SKU01")


# ============================================================
# 10. INTERACTIVE USER INTERFACE
# ============================================================

header = widgets.HTML("""
<div style="
    background:#003B71;
    color:white;
    padding:22px;
    border-radius:10px;
    font-family:Arial;">

    <h1 style="margin:0;">FASTENAL</h1>

    <h3>SUPPLIER INTELLIGENCE & OPTIMIZATION</h3>

    <p>
    Supplier Directory | Tariff Analysis |
    Incoterm Comparison | Supplier Ranking
    </p>

</div>
""")

description = widgets.HTML("""
<h3 style="color:#003B71;">
Supplier Consultation Center
</h3>

<p>
Select the product SKU and enter your question
to identify the most convenient supplier.
</p>
""")

sku_selector = widgets.Dropdown(
    options=[
        ("SKU01 - Screw", "SKU01"),
        ("SKU02 - Spacer", "SKU02")
    ],
    value="SKU01",
    description="Product:",
    layout=widgets.Layout(width="350px")
)

question = widgets.Text(
    placeholder="Example: ¿Qué proveedor me conviene más?",
    description="Query:",
    layout=widgets.Layout(width="90%")
)

button = widgets.Button(
    description="ANALYZE SUPPLIERS",
    button_style="primary",
    icon="search",
    layout=widgets.Layout(width="220px", height="40px")
)

output = widgets.Output()

def on_click(b):

    with output:

        clear_output(wait=True)

        if question.value.strip():

            process_query(
                question.value,
                sku_selector.value
            )

        else:
            print("Please enter a question.")

button.on_click(on_click)

# DISPLAY INTERFACE

display(header)
display(description)

display(HTML("<b>Select product:</b>"))
display(sku_selector)

display(HTML("<b>Ask your question:</b>"))
display(question)

display(button)
display(output)

display(HTML("""
<hr>
<p style="color:gray;font-size:12px;">
FASTENAL | Supplier Evaluation Prototype |
All supplier data is simulated for demonstration purposes.
</p>
"""))

print("SYSTEM READY - SUPPLIER INTELLIGENCE")
