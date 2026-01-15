import re
import os
import json
from datetime import datetime

FICHIER = "data.json"

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

# ================= INITIALISATION JSON =================
if not os.path.exists(FICHIER):
    with open(FICHIER, "w") as f:
        json.dump({
            "solde": 20000,
            "dernier_transfert": 0,
            "dernier_numero": "",
            "historique_transferts": []
        }, f, indent=4)

with open(FICHIER, "r") as f:
    data = json.load(f)

solde_client = data["solde"]
dernier_transfert = data.get("dernier_transfert", 0)
dernier_numero = data.get("dernier_numero", "")
historique_transferts = data.get("historique_transferts", [])

# ================= MENU =================
tableau_menu = []
Menu_principal = {
    1: "Menu Principal",
    2: "consulter le solde",
    3: "acheter du crédit",
    4: "effectuer un transfert",
    5: "achat forfait",
    7: "annuler transfert",
    8: "historique des transferts",
    0: "quitter"
}

# ================= SAUVEGARDE =================
def sauvegarder():
    with open(FICHIER, "w") as f:
        json.dump({
            "solde": solde_client,
            "dernier_transfert": dernier_transfert,
            "dernier_numero": dernier_numero,
            "historique_transferts": historique_transferts
        }, f, indent=4)

# ================= SECURITE =================
def verif_password():
    return input("Entrer le mot de passe : ") == "05432"

def confirmation():
    return input("Voulez-vous confirmer oui/non : ").lower() == "oui"

def quitter_acceuil():
    while True:
        print("0-quitter")
        print("9-acceuil")
        choix = input(" ")
        if choix == "0":
            exit()
        elif choix == "9":
            Fonction_Menu_principal()
        else:
            print("Choix invalide")

# ================= FONCTIONS =================
def consulter_solde():
    clear()
    if verif_password():
        print(f"Votre solde est : {solde_client} FCFA")
    else:
        print("Mot de passe incorrect")
    quitter_acceuil()

def effectuer_transfert():
    global solde_client, dernier_transfert, dernier_numero, historique_transferts
    clear()

    montant = input("Entrer le montant du transfert : ")
    if not montant.isdigit() or int(montant) <= 0:
        print("Montant invalide")
        return
    montant = int(montant)

    numero = input("Entrer le numero du destinataire : ")
    pattern = r'^(\d{9}|\d{2}\s\d{3}\s\d{2}\s\d{2})$'
    if not re.match(pattern, numero):
        print("Numero incorrect")
        return

    if solde_client < montant:
        print("Solde insuffisant")
        return

    if not verif_password():
        print("Mot de passe incorrect")
        return

    if not confirmation():
        print("Transaction annulée")
        return

    solde_client -= montant
    dernier_transfert = montant
    dernier_numero = numero

    historique_transferts.append({
        "id": len(historique_transferts) + 1,
        "numero": numero,
        "montant": montant,
        "date": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "statut": "envoyé"
    })

    sauvegarder()
    print("Transfert effectué avec succès")
    print(f"Nouveau solde : {solde_client} FCFA")
    quitter_acceuil()

def annuler_transfert():
    global solde_client, dernier_transfert, dernier_numero, historique_transferts

    clear()

    if dernier_transfert == 0:
        print("Aucun transfert à annuler")
        quitter_acceuil()
        return

    if not confirmation():
        quitter_acceuil()
        return

    if not verif_password():
        print("Mot de passe incorrect")
        quitter_acceuil()
        return

    solde_client += dernier_transfert

    # Mise à jour du statut dans l'historique
    if historique_transferts:
        historique_transferts[-1]["statut"] = "annulé"

    print(f"Transfert annulé : {dernier_transfert} FCFA vers {dernier_numero}")

    dernier_transfert = 0
    dernier_numero = ""

    sauvegarder()
    print(f"Nouveau solde : {solde_client} FCFA")
    quitter_acceuil()

def achat_credit():
    global solde_client
    clear()

    destinataire = input("1-pour vous / 2-pour un autre : ")
    if destinataire not in ["1", "2"]:
        print("Choix incorrect")
        return

    if destinataire == "2":
        numero = input("Entrer le numero : ")
        regex = r'^(77|78|76|75)\d{7}$'
        if not re.match(regex, numero):
            print("Numero incorrect")
            return

    montant = input("Entrer le montant : ")
    if not montant.isdigit() or int(montant) <= 0:
        print("Montant invalide")
        return
    montant = int(montant)

    if solde_client < montant:
        print("Solde insuffisant")
        return

    if not confirmation():
        return

    solde_client -= montant
    sauvegarder()

    print("Achat effectué")
    print(f"Nouveau solde : {solde_client} FCFA")
    quitter_acceuil()

def achat_de_forfait(montant, d, nature):
    global solde_client

    if not verif_password():
        return

    if solde_client < montant:
        print("Solde insuffisant")
        return

    if not confirmation():
        return

    solde_client -= montant
    sauvegarder()

    print(f"Forfait {d}{nature} acheté pour {montant} FCFA")
    print(f"Nouveau solde : {solde_client} FCFA")
    quitter_acceuil()

def choix_forfait():
    clear()
    print("1.Pass 100 Mo – 500 F")
    print("2.Pass 500 Mo – 1000 F")
    print("3.Pass 1 Go – 2000 F")
    choix = input("Choisir : ")

    if choix == "1":
        achat_de_forfait(500, 100, "Mo")
    elif choix == "2":
        achat_de_forfait(1000, 500, "Mo")
    elif choix == "3":
        achat_de_forfait(2000, 1, "Go")
    else:
        print("Choix invalide")

def afficher_historique():
    clear()
    print("--------- HISTORIQUE DES TRANSFERTS ---------")

    if not historique_transferts:
        print("Aucun transfert enregistré")
    else:
        for t in historique_transferts:
            print(
                f"ID: {t['id']} | "
                f"Numéro: {t['numero']} | "
                f"Montant: {t['montant']} FCFA | "
                f"Date: {t['date']} | "
                f"Statut: {t.get('statut', 'envoyé')}"
            )
    quitter_acceuil()

# ================= MENU =================
def Afficher_menu(n):
    for cle, value in tableau_menu[n].items():
        if cle == 1:
            print(f"************** {value} **************")
        else:
            print(f"{cle}-{value}")

def Fonction_Menu_principal():
    clear()
    Afficher_menu(0)
    while True:
        choix = input("Choisir : ")
        if choix == "2":
            consulter_solde()
        elif choix == "3":
            achat_credit()
        elif choix == "4":
            effectuer_transfert()
        elif choix == "5":
            choix_forfait()
        elif choix == "7":
            annuler_transfert()
        elif choix == "8":
            afficher_historique()
        elif choix == "0":
            exit()
        else:
            print("Choix invalide")

def menu_acceuil():
    clear()
    ussd = ""
    while ussd != "#144#":
        ussd = input("Entrer le USSD #144# : ")
    Fonction_Menu_principal()

tableau_menu.append(Menu_principal)
menu_acceuil()
