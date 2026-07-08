# -*- coding: utf-8 -*-
"""
Point d'entrée principal de l'application. 
Exécute les scénarios de démonstration requis pour la soutenance orale (§5.3).
"""

from core.models import Site, Routeur, Switch, Firewall, EtatEquipement
from core.exceptions import EquipementEnPanneError
from data.database import (
    initialiser_bdd, inserer_equipement, inserer_intervention,
    requete_equipements_en_panne, requete_compte_par_type, requete_interventions_jointure
)
from data.storage import sauvegarder_parc_json, exporter_incidents_csv
import logging

def main():
    print("=" * 60)
    print("      APPLICATION PARC RÉSEAU - L2 RI (ISI DAKAR)       ")
    print("=" * 60)
    
    # 1. Initialisation Base de Données
    initialiser_bdd()
    
    # 2. Instanciation des Équipements Réseau
    r1 = Routeur("Routeur-Principal", "192.168.1.1", EtatEquipement.ACTIF, nb_interfaces=8)
    s1 = Switch("Switch-Etage1", "192.168.1.2", EtatEquipement.ACTIF, nb_ports=48)
    f1 = Firewall("Firewall-DMZ", "10.0.0.254", EtatEquipement.ACTIF, regle_defaut="DROP ALL")
    
    # 3. Agrégation : Liaison au Site
    site_dakar = Site("Campus Dakar VDN")
    site_dakar.ajouter_equipement(r1)
    site_dakar.ajouter_equipement(s1)
    site_dakar.ajouter_equipement(f1)
    
    # 4. Composition & Gestion des Incidents
    # Déclaration d'un incident sur s1 (Le switch passe en état EN_PANNE)
    incident_desc = "Coupure de liaison sur le port uplink 24"
    s1.enregistrer_incident(incident_desc)
    
    # Synchronisation vers la Base de Données SQL
    inserer_equipement(r1.nom, r1.ip, "Routeur", r1.etat.value)
    inserer_equipement(s1.nom, s1.ip, "Switch", s1.etat.value)
    inserer_equipement(f1.nom, f1.ip, "Firewall", f1.etat.value)
    inserer_intervention(s1.nom, incident_desc)
    
    # Demonstration de la gestion rigoureuse des Exceptions (Contrainte §3.3)
    print("\n[TEST TRACE] Tentative d'accès sur un équipement critique...")
    try:
        if s1.etat == EtatEquipement.EN_PANNE:
            raise EquipementEnPanneError(f"Opération refusée : L'équipement '{s1.nom}' est hors-ligne !")
    except EquipementEnPanneError as e:
        print(f"❌ Exception Métier Capturée : {e}")
        logging.error(f"Erreur d'accès bloquée : {e}")

    # 5. Affichage des rapports d'état (Contrainte §4 Fonctionnalité 3)
    print("\n" + "-" * 40)
    print(f"📊 RAPPORT D'ÉTAT DU SITE : {site_dakar.nom_site}")
    print("-" * 40)
    for eq in site_dakar.equipements:
        print(f"• {eq.nom:<20} | IP: {eq.ip:<15} | État: {eq.etat.value}")
    print("-" * 40)

    # 6. Restitution des requêtes métiers complexes SQL (Contrainte §3.2)
    print("\n🔍 [SQL] Équipements actuellement identifiés en PANNE en base :")
    en_panne = requete_equipements_en_panne()
    for nom, ip in en_panne:
        print(f"   -> {nom} ({ip})")
        
    print("\n📈 [SQL] Répartition analytique des équipements par catégorie :")
    stats = requete_compte_par_type()
    for type_eq, total in stats:
        print(f"   - {type_eq}: {total}")
        
    print("\n🛠️ [SQL JOINTURE] Journal global des interventions en cours :")
    interventions = requete_interventions_jointure()
    for nom, type_eq, desc, date_inc in interventions:
        print(f"   [{date_inc}] {type_eq} {nom} : {desc}")
    
    # 7. Persistance Fichiers (JSON / CSV)
    # Structuration pour l'export JSON
    data_json = {
        "site": site_dakar.nom_site,
        "total_equipements": len(site_dakar.equipements),
        "equipements": [
            {"nom": eq.nom, "ip": eq.ip, "etat": eq.etat.value} for eq in site_dakar.equipements
        ]
    }
    sauvegarder_parc_json("data/etat_parc.json", data_json)
    
    # Préparation et export CSV des incidents
    incidents_csv = []
    for eq in site_dakar.equipements:
        for inc in eq.incidents:
            incidents_csv.append({
                "date_creation": inc.date_creation.strftime("%Y-%m-%d %H:%M:%S"),
                "equipement": eq.nom,
                "description": inc.description,
                "est_resolu": "Oui" if inc.est_resolu else "Non"
            })
    exporter_incidents_csv("data/incidents_export.csv", incidents_csv)
    
    print("\n" + "=" * 60)
    print("🎉 DÉMONSTRATION DU PARC TERMINÉE AVEC SUCCÈS !")
    print("Les fichiers 'etat_parc.json' et 'incidents_export.csv' ont été générés.")
    print("=" * 60)

if __name__ == "__main__":
    main()