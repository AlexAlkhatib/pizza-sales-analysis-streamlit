# 🍕 Pizza Sales Analysis (Streamlit)

Tableau de bord Streamlit pour analyser les ventes de pizzas : indicateurs clés, filtres, ventes par taille et par catégorie, fusion et concaténation des fichiers, box plot et export Excel des résultats.

Les datasets (`pizza_sales.xlsx`, `pizza_size.csv`, `pizza_category.csv`, `another_pizza_sales.xlsx`, `pizza_sales_voucher.xlsx`) sont chargés automatiquement depuis GitHub (dépôt `AlexAlkhatib/pizza-sales-analysis`, dossier `data`). Aucune clé API n'est nécessaire.

## Lancer l'application en local

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Dépendances : `streamlit`, `pandas`, `openpyxl`, `matplotlib` (voir `requirements.txt`).

## Déployer sur Streamlit Community Cloud

1. Pousser le projet sur GitHub.
2. Sur Streamlit Community Cloud, créer une application avec `streamlit_app.py` comme fichier principal.
3. Streamlit installe les dépendances depuis `requirements.txt`.
