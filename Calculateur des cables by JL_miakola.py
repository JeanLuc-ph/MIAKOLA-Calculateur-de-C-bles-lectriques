import math
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import streamlit as st

# ==========================================
# ⚙️ MODULE DE CALCULS ÉLECTRIQUES
# ==========================================

def calcul_courant(P_kW, U, cos_phi=0.9, phases=3):
    """Calcule le courant nominal (A)."""
    if phases == 3:
        return round((P_kW * 1000) / (math.sqrt(3) * U * cos_phi), 2)
    else:
        return round((P_kW * 1000) / (U * cos_phi), 2)

def choix_section(I, chute_max=3, U=400, L=30, rho=0.018):
    """Détermine la section normalisée du câble."""
    S = (math.sqrt(3) * rho * L * I) / (chute_max / 100 * U)
    sections = [1.5, 2.5, 4, 6, 10, 16, 25, 35, 50, 70, 95, 120, 150, 185]
    for s in sections:
        if S <= s:
            return s
    return sections[-1]

def calcul_disjoncteur(I):
    """Choisit le calibre du disjoncteur."""
    calibres = [6, 10, 16, 20, 25, 32, 40, 50, 63, 80, 100, 125]
    for c in calibres:
        if I <= c:
            return c
    return calibres[-1]

def tableau_calcul(charges, U=400):
    """Crée un tableau de synthèse des calculs électriques."""
    data = []
    for ch in charges:
        I = calcul_courant(ch["P"], U, ch["cosphi"])
        S = choix_section(I)
        Dj = calcul_disjoncteur(I)
        data.append([ch["name"], ch["P"], ch["cosphi"], I, S, Dj])
    df = pd.DataFrame(data, columns=["Nom", "Puissance (kW)", "cosφ", "Courant (A)", "Section (mm²)", "DJ (A)"])
    return df

# ==========================================
# 🎨 MODULE DE DESSIN DU SCHÉMA UNIFILAIRE
# ==========================================

def dessiner_schema(charges, main_panel="Tableau Principal"):
    fig, ax = plt.subplots(figsize=(10, 2 + len(charges)))

    # Tableau principal
    ax.add_patch(Rectangle((0, len(charges)*1.5), 2, 1, facecolor='#8FBBD9', edgecolor='black'))
    ax.text(1, len(charges)*1.5 + 0.5, main_panel, ha='center', va='center', fontsize=10, weight='bold')

    # Charges
    for idx, ch in enumerate(charges):
        y = len(charges) - idx

        # Ligne principale
        ax.plot([2, 3], [y*1.5 + 0.25, y*1.5 + 0.25], color='black', lw=1.5)

        # Disjoncteur
        ax.add_patch(Rectangle((3, y*1.5), 0.6, 0.5, facecolor='#F4A261', edgecolor='black'))
        ax.text(3.3, y*1.5 + 0.25, f"D{idx+1}", ha='center', va='center', fontsize=8)

        # Liaison disjoncteur -> charge
        ax.plot([3.6, 4.5], [y*1.5 + 0.25, y*1.5 + 0.25], color='black', lw=1)

        # Charge (symbole moteur)
        ax.add_patch(Circle((5.2, y*1.5 + 0.25), 0.25, facecolor='#90EE90', edgecolor='black'))
        ax.text(5.2, y*1.5 + 0.25, "M", ha='center', va='center', fontsize=8, weight='bold')

        # Nom + puissance
        label = f"{ch['name']} ({ch['P']} kW)"
        ax.text(6.2, y*1.5 + 0.25, label, ha='left', va='center', fontsize=8)

    ax.set_xlim(-1, 7)
    ax.set_ylim(0, len(charges)*1.5 + 2)
    ax.axis('off')
    return fig

# ==========================================
# 🚀 INTERFACE STREAMLIT PRINCIPALE
# ==========================================

st.set_page_config(page_title="Ecodial-Assistant Miakola", page_icon="⚡", layout="wide")

st.title("⚡ ECODIAL-ASSISTANT BY MIAKOLA")
st.markdown("### Outil de calcul et de schématisation électrique intelligent 🧠")

st.sidebar.header("🔌 Paramètres réseau")
U = st.sidebar.number_input("Tension (V)", 230, 400, 400)
phases = st.sidebar.radio("Type de réseau", ["Monophasé", "Triphasé"], index=1)
nb = st.sidebar.slider("Nombre de charges", 1, 6, 3)

charges = []
for i in range(nb):
    st.sidebar.subheader(f"⚙️ Charge {i+1}")
    name = st.sidebar.text_input(f"Nom charge {i+1}", f"Charge_{i+1}", key=f"name{i}")
    P = st.sidebar.number_input(f"Puissance (kW)", 0.1, 1000.0, 5.0, step=0.1, key=f"p{i}")
    cosphi = st.sidebar.slider(f"cosφ", 0.5, 1.0, 0.9, key=f"cp{i}")
    charges.append({"name": name, "P": P, "cosphi": cosphi})

if st.button("🧮 Calculer et générer le schéma"):
    st.success("Calcul terminé avec succès ✅")

    df = tableau_calcul(charges, U)
    st.subheader("📊 Tableau des résultats")
    st.dataframe(df, hide_index=True)

    st.subheader("📈 Schéma unifilaire généré")
    fig = dessiner_schema(charges)
    st.pyplot(fig)

    st.download_button(
        label="💾 Télécharger le tableau (Excel)",
        data=df.to_csv(index=False).encode('utf-8'),
        file_name="calculs_ecodial_miakola.csv",
        mime="text/csv"
    )

st.markdown("---")
st.caption("👨‍🔧 Développé par Jean-Luc Miakola | Powered by Streamlit & Python 🐍")
