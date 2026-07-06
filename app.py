import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import os

# Configuration de la page avec un style moderne
st.set_page_config(page_title="StockMaster Pro", layout="wide", initial_sidebar_state="expanded")

# --- DESIGN CUSTOM (CSS) ---
st.markdown("""
    <style>
        /* Personnalisation générale */
        .main { background-color: #f8f9fa; }
        .stMetric {
            background-color: #ffffff;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.05);
            border-left: 5px solid #0066cc;
        }
        .stForm {
            background-color: #ffffff;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        }
        h1, h2, h3 { color: #1e293b; font-family: 'Helvetica Neue', sans-serif; }
        .alert-card {
            background-color: #ffe0e0;
            color: #cc0000;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 10px;
            border-left: 5px solid #cc0000;
            font-weight: bold;
        }
    </style>
""", unsafe_allow_html=True)

# --- INITIALISATION DES DONNÉES ---
USER_CREDENTIALS = {"admin": "admin123"}
CSV_FILE = "stock_data.csv"

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# Chargement du fichier CSV fourni ou initialisation
if "stock_data" not in st.session_state:
    if os.path.exists(CSV_FILE):
        st.session_state.stock_data = pd.read_csv(CSV_FILE)
    else:
        # Fallback au cas où
        st.session_state.stock_data = pd.DataFrame([
            {"ID": "PROD001", "Nom": "Ordinateur Portable Pro", "Catégorie": "Matériel", "Quantité": 15, "Seuil Alerte": 5, "Prix Unitaire (€)": 899.99}
        ])

if "historique" not in st.session_state:
    st.session_state.historique = pd.DataFrame(columns=["Date", "ID", "Nom", "Type", "Quantité", "Utilisateur"])

# --- PAGE DE CONNEXION ---
def login_page():
    st.markdown("<div style='text-align: center; margin-top: 50px;'>", unsafe_allow_html=True)
    st.markdown("<h1>🔐 StockMaster Pro</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #64748b;'>Connectez-vous pour gérer votre inventaire en temps réel</p>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        with st.form("login_form"):
            username = st.text_input("👤 Nom d'utilisateur")
            password = st.text_input("🔑 Mot de passe", type="password")
            submit = st.form_submit_button("Se connecter", use_container_width=True)
            
            if submit:
                if username in USER_CREDENTIALS and USER_CREDENTIALS[username] == password:
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.rerun()
                else:
                    st.error("Identifiants incorrects. Veuillez réessayer.")

def logout():
    st.session_state.logged_in = False
    st.rerun()

# --- INTERFACE PRINCIPALE ---
def main_app():
    # Barre latérale Premium
    st.sidebar.markdown(f"<h2 style='text-align: center; color: #0066cc;'>StockMaster Pro</h2>", unsafe_allow_html=True)
    st.sidebar.markdown(f"<p style='text-align: center; color: #64748b;'>Session active : <b>{st.session_state.username}</b></p>", unsafe_allow_html=True)
    st.sidebar.markdown("---")
    
    menu = st.sidebar.radio("Navigation Menu", [
        "📊 Tableau de Bord & Analytics", 
        "🔄 Mouvements de Stock (Entrées/Sorties)"
    ], label_visibility="collapsed")
    
    st.sidebar.markdown("---")
    if st.sidebar.button("🚪 Déconnexion", use_container_width=True):
        logout()

    df_stock = st.session_state.stock_data

    # --- EN-TÊTE ---
    st.markdown(f"<h1>📈 {menu}</h1>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    # --- MENU 1 : DASHBOARD ---
    if menu == "📊 Tableau de Bord & Analytics":
        # Calculs KPIs
        total_produits = len(df_stock)
        valeur_totale = (df_stock["Quantité"] * df_stock["Prix Unitaire (€)"]).sum()
        df_alertes = df_stock[df_stock["Quantité"] <= df_stock["Seuil Alerte"]]
        alertes_count = len(df_alertes)
        
        # Affichage KPIs
        kpi1, kpi2, kpi3 = st.columns(3)
        with kpi1:
            st.metric("Total Références", f"{total_produits} articles")
        with kpi2:
            st.metric("Valeur Estimée Stock", f"{valeur_totale:,.2f} €")
        with kpi3:
            st.metric("Alertes Rupture", f"{alertes_count} produit(s)", delta=f"-{alertes_count}" if alertes_count > 0 else "0", delta_color="inverse")
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Section d'affichage des alertes textuelles critiques
        if alertes_count > 0:
            st.markdown("### ⚠️ Alertes de Réapprovisionnement Immédiat")
            for _, row in df_alertes.iterrows():
                st.markdown(f"<div class='alert-card'>🚨 Le produit '{row['Nom']}' (ID: {row['ID']}) est sous le seuil d'alerte ! Restant : {row['Quantité']} (Seuil : {row['Seuil Alerte']})</div>", unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)

        # Grille Principale (Dataframe + Graphique)
        col_left, col_right = st.columns([1.4, 1])
        
        with col_left:
            st.markdown("### 📦 Vue Générale de l'Inventaire")
            def style_stock(row):
                return ['background-color: #ffcccc; color: #990000; font-weight: bold;' if row['Quantité'] <= row['Seuil Alerte'] else '' for _ in row]
            
            st.dataframe(
                df_stock.style.apply(style_stock, axis=1).format({"Prix Unitaire (€)": "{:,.2f} €"}), 
                use_container_width=True, 
                hide_index=True,
                height=400
            )
            
        with col_right:
            st.markdown("### 📊 Répartition Financière par Catégorie")
            df_stock['Valeur du Stock'] = df_stock['Quantité'] * df_stock['Prix Unitaire (€)']
            fig_pie = px.pie(
                df_stock, values='Valeur du Stock', names='Catégorie', 
                hole=0.4, color_discrete_sequence=px.colors.sequential.Plasma_r
            )
            fig_pie.update_layout(margin=dict(t=0, b=0, l=0, r=0), height=200)
            st.plotly_chart(fig_pie, use_container_width=True)

            st.markdown("### 📉 Niveaux de Stock vs Seuils Minimaux")
            fig_bar = px.bar(
                df_stock, x='Nom', y=['Quantité', 'Seuil Alerte'],
                barmode='group', color_discrete_sequence=['#0066cc', '#ff4d4d']
            )
            fig_bar.update_layout(margin=dict(t=20, b=0, l=0, r=0), height=220, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
            st.plotly_chart(fig_bar, use_container_width=True)

    # --- MENU 2 : ENTRÉES SORTIES ---
    elif menu == "🔄 Mouvements de Stock (Entrées/Sorties)":
        col_form, col_hist = st.columns([1, 1.5])
        
        with col_form:
            st.markdown("### 🪵 Enregistrer une Action")
            with st.form("mouvement_form", clear_on_submit=True):
                produit_nom = st.selectbox("Sélectionner l'article", df_stock["Nom"].tolist())
                type_mouv = st.radio("Nature du mouvement", ["📥 ENTRÉE (Réapprovisionnement)", "📤 SORTIE (Vente/Utilisation)"])
                quantite_mouv = st.number_input("Quantité concernée", min_value=1, step=1)
                
                submit = st.form_submit_button("Confirmer l'opération", use_container_width=True)
                
                if submit:
                    idx = df_stock[df_stock["Nom"] == producto_nom if 'producto_nom' in locals() else df_stock["Nom"] == produit_nom].index[0]
                    actual_qty = df_stock.loc[idx, "Quantité"]
                    prod_id = df_stock.loc[idx, "ID"]
                    is_sortie = "SORTIE" in type_mouv
                    
                    if is_sortie and actual_qty < quantite_mouv:
                        st.error(f"❌ Action Impossible : Stock insuffisant ({actual_qty} disponibles).")
                    else:
                        # Mutation des données
                        if is_sortie:
                            st.session_state.stock_data.loc[idx, "Quantité"] -= quantite_mouv
                            mouv_text = "Sortie"
                        else:
                            st.session_state.stock_data.loc[idx, "Quantité"] += quantite_mouv
                            mouv_text = "Entrée"
                        
                        # Sauvegarde CSV simulée
                        st.session_state.stock_data.to_csv(CSV_FILE, index=False)
                        
                        # Historique
                        new_log = {
                            "Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                            "ID": prod_id,
                            "Nom": produit_nom,
                            "Type": mouv_text,
                            "Quantité": quantite_mouv,
                            "Utilisateur": st.session_state.username
                        }
                        st.session_state.historique = pd.concat([pd.DataFrame([new_log]), st.session_state.historique], ignore_index=True)
                        st.success(f"✔️ Mouvement validé : {mouv_text} de {quantite_mouv} unité(s).")
                        st.rerun()
                        
        with col_hist:
            st.markdown("### 📜 Journal des Activités")
            if st.session_state.historique.empty:
                st.info("Aucun mouvement enregistré durant cette session.")
            else:
                st.dataframe(st.session_state.historique, use_container_width=True, hide_index=True)

# --- ROUTAGE ---
if st.session_state.logged_in:
    main_app()
else:
    login_page()
