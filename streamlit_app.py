import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from io import BytesIO

# --------------------------------------------------
# 1. Configuration de la page
# --------------------------------------------------

st.set_page_config(
    page_title="Pizza Sales Data Analysis",
    page_icon="🍕",
    layout="wide"
)

st.title("🍕 Pizza Sales Data Analysis")
st.write("Tableau de bord pour analyser les ventes de pizzas.")

# --------------------------------------------------
# 2. Chargement automatique des fichiers depuis GitHub
# --------------------------------------------------

BASE_URL = (
    "https://raw.githubusercontent.com/"
    "AlexAlkhatib/pizza-sales-analysis/main/data/"
)

SALES_URL = BASE_URL + "pizza_sales.xlsx"
SIZE_URL = BASE_URL + "pizza_size.csv"
CATEGORY_URL = BASE_URL + "pizza_category.csv"
ANOTHER_SALES_URL = BASE_URL + "another_pizza_sales.xlsx"
VOUCHER_URL = BASE_URL + "pizza_sales_voucher.xlsx"


@st.cache_data
def load_excel(url):
    return pd.read_excel(url, engine="openpyxl")


@st.cache_data
def load_csv(url):
    return pd.read_csv(url)


try:
    pizza_sales_df = load_excel(SALES_URL)
    pizza_size_df = load_csv(SIZE_URL)
    pizza_category_df = load_csv(CATEGORY_URL)

    another_pizza_sales_df = load_excel(ANOTHER_SALES_URL)
    pizza_sales_voucher_df = load_excel(VOUCHER_URL)

    st.success("Les cinq fichiers ont été chargés automatiquement depuis GitHub.")

except Exception as e:
    st.error(f"Erreur lors du chargement des fichiers : {e}")
    st.info(
        "Vérifie que les cinq fichiers sont présents dans le dossier "
        "data de ton dépôt GitHub et que le dépôt est public."
    )
    st.stop()

# --------------------------------------------------
# 3. Vérification des colonnes
# --------------------------------------------------

required_sales_columns = [
    "order_id",
    "order_date",
    "quantity",
    "unit_price",
    "total_price",
    "pizza_name",
    "pizza_size_id",
    "pizza_category_id",
    "pizza_ingredients"
]

missing_sales = [
    col for col in required_sales_columns
    if col not in pizza_sales_df.columns
]

if missing_sales:
    st.error(
        "Colonnes manquantes dans pizza_sales.xlsx : "
        + ", ".join(missing_sales)
    )
    st.stop()

if "pizza_size_id" not in pizza_size_df.columns:
    st.error("La colonne pizza_size_id est absente de pizza_size.csv.")
    st.stop()

if not {"pizza_category_id", "category"}.issubset(
    pizza_category_df.columns
):
    st.error(
        "pizza_category.csv doit contenir "
        "pizza_category_id et category."
    )
    st.stop()

# Vérification des colonnes des fichiers complémentaires
if not set(pizza_sales_df.columns).issubset(
    set(another_pizza_sales_df.columns)
):
    st.warning(
        "Attention : another_pizza_sales.xlsx ne contient pas "
        "exactement les mêmes colonnes que pizza_sales.xlsx. "
        "La concaténation ajoutera des valeurs manquantes."
    )

# --------------------------------------------------
# 4. Nettoyage et préparation des données
# --------------------------------------------------

pizza_sales_df = pizza_sales_df.copy()

# Conversion des colonnes numériques
numeric_columns = [
    "quantity",
    "unit_price",
    "total_price"
]

for col in numeric_columns:
    pizza_sales_df[col] = pd.to_numeric(
        pizza_sales_df[col],
        errors="coerce"
    )

# Conversion de la date
pizza_sales_df["order_date"] = pd.to_datetime(
    pizza_sales_df["order_date"],
    errors="coerce"
)

# Nettoyage des espaces et du texte
pizza_sales_df["pizza_name"] = (
    pizza_sales_df["pizza_name"]
    .astype("string")
    .str.strip()
)

pizza_sales_df["pizza_ingredients"] = (
    pizza_sales_df["pizza_ingredients"]
    .astype("string")
    .str.title()
)

# Normalisation des clés de fusion
pizza_sales_df["pizza_size_id"] = (
    pizza_sales_df["pizza_size_id"].astype("string").str.strip()
)

pizza_size_df["pizza_size_id"] = (
    pizza_size_df["pizza_size_id"].astype("string").str.strip()
)

pizza_sales_df["pizza_category_id"] = (
    pizza_sales_df["pizza_category_id"].astype("string").str.strip()
)

pizza_category_df["pizza_category_id"] = (
    pizza_category_df["pizza_category_id"].astype("string").str.strip()
)

# Valeurs manquantes et doublons
null_count = pizza_sales_df.isnull().sum()
duplicated_rows = pizza_sales_df.duplicated().sum()

# Version sans lignes contenant des valeurs manquantes
pizza_sales_null_values_dropped = pizza_sales_df.dropna().copy()

# --------------------------------------------------
# 5. Présentation générale des données
# --------------------------------------------------

st.header("📋 Data Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Nombre de ventes", f"{len(pizza_sales_df):,}")

col2.metric(
    "Nombre de commandes",
    f"{pizza_sales_df['order_id'].nunique():,}"
)

col3.metric(
    "Valeurs manquantes",
    f"{null_count.sum():,}"
)

col4.metric("Doublons", f"{duplicated_rows:,}")

with st.expander("Afficher les premières lignes"):
    st.dataframe(pizza_sales_df.head(10), use_container_width=True)

with st.expander("Afficher les dernières lignes"):
    st.dataframe(pizza_sales_df.tail(10), use_container_width=True)

with st.expander("Statistiques descriptives"):
    st.dataframe(
        pizza_sales_df.describe(),
        use_container_width=True
    )

with st.expander("Valeurs manquantes par colonne"):
    missing_df = null_count.reset_index()
    missing_df.columns = ["Colonne", "Valeurs manquantes"]
    st.dataframe(missing_df, use_container_width=True)

# --------------------------------------------------
# 6. Indicateurs clés
# --------------------------------------------------

st.header("📊 Key Performance Indicators")

total_revenue = pizza_sales_df["total_price"].sum()
total_quantity = pizza_sales_df["quantity"].sum()
average_price = pizza_sales_df["unit_price"].mean()

col1, col2, col3 = st.columns(3)

col1.metric("Chiffre d'affaires", f"{total_revenue:,.2f}")
col2.metric("Quantité totale vendue", f"{total_quantity:,.0f}")
col3.metric("Prix moyen d'une pizza", f"{average_price:,.2f}")

# --------------------------------------------------
# 7. Filtrage des ventes
# --------------------------------------------------

st.header("🔎 Filtering Pizza Sales")

# Filtre sur le prix
st.subheader("Ventes avec un prix supérieur à 20")

filtered_rows = pizza_sales_df[
    pizza_sales_df["unit_price"] > 20
]

st.write(f"Nombre de résultats : {len(filtered_rows):,}")
st.dataframe(filtered_rows, use_container_width=True)

# Filtre sur la date
st.subheader("Ventes après le 15 décembre 2015")

date_target = pd.Timestamp("2015-12-15")

filtered_rows_by_date = pizza_sales_df[
    pizza_sales_df["order_date"] > date_target
]

st.write(f"Nombre de résultats : {len(filtered_rows_by_date):,}")
st.dataframe(filtered_rows_by_date, use_container_width=True)

# Filtre sur la pizza Barbecue Chicken
st.subheader("Barbecue Chicken Pizza avec un prix supérieur à 15")

bbq_chicken_rows = pizza_sales_df[
    (pizza_sales_df["unit_price"] > 15)
    & (
        pizza_sales_df["pizza_name"]
        == "The Barbecue Chicken Pizza"
    )
]

st.write(f"Nombre de résultats : {len(bbq_chicken_rows):,}")
st.dataframe(bbq_chicken_rows, use_container_width=True)

# Filtre avec une condition OU
st.subheader("Ventes avec un prix supérieur à 15 OU Barbecue Chicken")

bbq_chicken_rows_or = pizza_sales_df[
    (pizza_sales_df["unit_price"] > 15)
    | (
        pizza_sales_df["pizza_name"]
        == "The Barbecue Chicken Pizza"
    )
]

st.dataframe(bbq_chicken_rows_or, use_container_width=True)

# Filtre sur une plage de prix
st.subheader("Ventes entre 15 et 20")

high_sales = pizza_sales_df[
    (pizza_sales_df["unit_price"] > 15)
    & (pizza_sales_df["unit_price"] <= 20)
]

st.dataframe(high_sales, use_container_width=True)

# --------------------------------------------------
# 8. Gestion des valeurs manquantes
# --------------------------------------------------

st.header("🧹 Missing Data Management")

col1, col2 = st.columns(2)

col1.metric(
    "Lignes avant suppression",
    f"{len(pizza_sales_df):,}"
)

col2.metric(
    "Lignes après suppression des valeurs manquantes",
    f"{len(pizza_sales_null_values_dropped):,}"
)

st.write(
    "Données après suppression des lignes contenant "
    "des valeurs manquantes :"
)

st.dataframe(
    pizza_sales_null_values_dropped.head(10),
    use_container_width=True
)

# --------------------------------------------------
# 9. Tri des données
# --------------------------------------------------

st.header("🔃 Sorting Sales Data")

sorted_df = pizza_sales_df.sort_values(
    "total_price",
    ascending=False
)

st.write("Ventes classées du montant le plus élevé au plus faible :")

st.dataframe(sorted_df.head(20), use_container_width=True)

# --------------------------------------------------
# 10. Analyse des ventes par taille
# --------------------------------------------------

st.header("📏 Pizza Sales by Size")

grouped_df_pizza_size = (
    pizza_sales_df
    .groupby("pizza_size_id")
    .size()
    .reset_index(name="number_of_sales")
    .sort_values("number_of_sales", ascending=False)
)

st.subheader("Nombre de ventes par taille")

st.bar_chart(
    grouped_df_pizza_size,
    x="pizza_size_id",
    y="number_of_sales"
)

grouped_df_pizza_size_sales_quantity = (
    pizza_sales_df
    .groupby("pizza_size_id")[
        ["total_price", "quantity"]
    ]
    .sum()
    .reset_index()
)

st.subheader("Chiffre d'affaires et quantité par taille")

st.dataframe(
    grouped_df_pizza_size_sales_quantity,
    use_container_width=True
)

aggregated_data = (
    pizza_sales_df
    .groupby("pizza_size_id")
    .agg({
        "quantity": "sum",
        "total_price": "mean"
    })
    .reset_index()
)

st.subheader("Quantité totale et prix moyen par taille")

st.dataframe(aggregated_data, use_container_width=True)

# --------------------------------------------------
# 11. Fusion des fichiers
# --------------------------------------------------

st.header("🔗 Merging DataFrames")

# Fusion des ventes avec les tailles
merged_df = pd.merge(
    pizza_sales_df,
    pizza_size_df,
    on="pizza_size_id",
    how="inner"
)

# Ajouter les informations des catégories
merged_df = pd.merge(
    merged_df,
    pizza_category_df,
    on="pizza_category_id",
    how="inner"
)

st.metric("Nombre de lignes après fusion", f"{len(merged_df):,}")

with st.expander("Afficher les données fusionnées"):
    st.dataframe(merged_df.head(20), use_container_width=True)

# --------------------------------------------------
# 12. Box Plot : ventes par catégorie
# --------------------------------------------------

st.header("📦 Sales Distribution by Pizza Category")

if "category" in merged_df.columns and not merged_df.empty:

    boxplot_data = merged_df.dropna(
        subset=["category", "total_price"]
    )

    if not boxplot_data.empty:

        fig, ax = plt.subplots(figsize=(10, 5))

        boxplot_data.boxplot(
            column="total_price",
            by="category",
            ax=ax
        )

        ax.set_title("Distribution of Sales by Category")
        ax.set_xlabel("Pizza Category")
        ax.set_ylabel("Total Price")

        plt.suptitle("")
        plt.xticks(rotation=30)
        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

    else:
        st.warning("Pas assez de données pour afficher le graphique.")

else:
    st.warning("Aucune donnée disponible après la fusion.")

# --------------------------------------------------
# 13. Concaténation verticale
# --------------------------------------------------

st.header("➕ Vertical Concatenation")

concatenate_vertically = pd.concat(
    [
        pizza_sales_df,
        another_pizza_sales_df
    ],
    ignore_index=True
)

st.success("Les deux fichiers ont été concaténés verticalement.")

st.metric(
    "Nombre de lignes après concaténation",
    f"{len(concatenate_vertically):,}"
)

st.dataframe(
    concatenate_vertically.head(20),
    use_container_width=True
)

# --------------------------------------------------
# 14. Concaténation horizontale
# --------------------------------------------------

st.header("↔️ Horizontal Concatenation")

pizza_sales_voucher_df = pizza_sales_voucher_df.add_prefix(
    "voucher_"
)

pizza_sales_df_reset = pizza_sales_df.reset_index(drop=True)

pizza_sales_voucher_df_reset = (
    pizza_sales_voucher_df.reset_index(drop=True)
)

concatenate_horizontally = pd.concat(
    [
        pizza_sales_df_reset,
        pizza_sales_voucher_df_reset
    ],
    axis=1
)

st.success("Les deux fichiers ont été concaténés horizontalement.")

st.metric(
    "Nombre de lignes après concaténation horizontale",
    f"{len(concatenate_horizontally):,}"
)

st.dataframe(
    concatenate_horizontally.head(20),
    use_container_width=True
)

# --------------------------------------------------
# 15. Exportation des résultats Excel
# --------------------------------------------------

st.header("📥 Download Analysis Results")

output = BytesIO()

with pd.ExcelWriter(output, engine="openpyxl") as writer:

    # Données principales
    pizza_sales_df.to_excel(
        writer,
        sheet_name="Pizza Sales",
        index=False
    )

    # Données sans valeurs manquantes
    pizza_sales_null_values_dropped.to_excel(
        writer,
        sheet_name="Clean Sales",
        index=False
    )

    # Résultats des filtres
    filtered_rows.to_excel(
        writer,
        sheet_name="Price Above 20",
        index=False
    )

    filtered_rows_by_date.to_excel(
        writer,
        sheet_name="After Date Filter",
        index=False
    )

    bbq_chicken_rows.to_excel(
        writer,
        sheet_name="BBQ Chicken",
        index=False
    )

    bbq_chicken_rows_or.to_excel(
        writer,
        sheet_name="Price OR BBQ",
        index=False
    )

    high_sales.to_excel(
        writer,
        sheet_name="Sales Between 15 20",
        index=False
    )

    # Analyses par taille
    grouped_df_pizza_size.to_excel(
        writer,
        sheet_name="Sales by Size",
        index=False
    )

    grouped_df_pizza_size_sales_quantity.to_excel(
        writer,
        sheet_name="Size Revenue Quantity",
        index=False
    )

    aggregated_data.to_excel(
        writer,
        sheet_name="Size Aggregation",
        index=False
    )

    # Données fusionnées
    merged_df.to_excel(
        writer,
        sheet_name="Merged Data",
        index=False
    )

    # Concaténations
    concatenate_vertically.to_excel(
        writer,
        sheet_name="Vertical Concatenation",
        index=False
    )

    concatenate_horizontally.to_excel(
        writer,
        sheet_name="Horizontal Concatenation",
        index=False
    )

st.download_button(
    label="📥 Télécharger les résultats Excel",
    data=output.getvalue(),
    file_name="pizza_sales_analysis.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

st.success("🍕 Analyse des ventes terminée avec succès !")