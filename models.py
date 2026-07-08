# -*- coding: utf-8 -*-
"""
Contient la logique métier (Classes, Héritage, Agrégation, Composition et Enums).
Conforme aux exigences techniques §3.1 et au Sujet A.
"""

from abc import ABC, abstractmethod
from enum import Enum
from datetime import datetime
from typing import List, Optional
import logging

# Configuration du logging globale (Contrainte §3.3)
logging.basicConfig(
    filename="logs/app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

# --- ENUMS (Contrainte §3.1 & Sujet A) ---
class TypeEquipement(Enum):
    ROUTEUR = "Routeur"
    SWITCH = "Switch"
    FIREWALL = "Firewall"
    POINT_ACCES = "Point d'Accès"

class EtatEquipement(Enum):
    ACTIF = "ACTIF"
    INACTIF = "INACTIF"
    EN_PANNE = "EN_PANNE"
    MAINTENANCE = "MAINTENANCE"


# --- COMPOSITION (Sujet A : Equipement crée et possède ses Incidents) ---
class Incident:
    """Classe gérée exclusivement en relation de COMPOSITION par EquipementBase."""
    def __init__(self, description: str) -> None:
        self.date_creation: datetime = datetime.now()
        self.description: str = description
        self.est_resolu: bool = False
        self.date_resolution: Optional[datetime] = None

    def resoudre(self) -> None:
        """Clôture l'incident avec marquage temporel."""
        self.est_resolu = True
        self.date_resolution = datetime.now()


# --- CLASSE ABSTRAITE (Contrainte §3.1) ---
class EquipementBase(ABC):
    """Classe Abstraite (ABC) imposant le contrat ping() et configurer()."""
    
    def __init__(self, nom: str, ip: str, etat: EtatEquipement) -> None:
        self.nom: str = nom
        self.ip: str = ip
        self.etat: EtatEquipement = etat
        # COMPOSITION : Cycle de vie lié à l'équipement
        self.incidents: List[Incident] = []

    @abstractmethod
    def ping(self) -> bool:
        """Simule une requête ICMP 'ping' vers l'équipement."""
        pass

    @abstractmethod
    def configurer(self, commande: str) -> None:
        """Applique un changement de configuration ciblé."""
        pass

    def enregistrer_incident(self, description: str) -> None:
        """Crée et s'approprie un nouvel incident (Composition)."""
        nouvel_incident = Incident(description)
        self.incidents.append(nouvel_incident)
        self.etat = EtatEquipement.EN_PANNE
        logging.warning(f"Incident déclaré sur {self.nom} ({self.ip}) : {description}")


# --- CLASSES FILLES CONCRÈTES (Contrainte §3.1) ---
class Routeur(EquipementBase):
    def __init__(self, nom: str, ip: str, etat: EtatEquipement, nb_interfaces: int) -> None:
        super().__init__(nom, ip, etat)
        self.nb_interfaces: int = nb_interfaces

    def ping(self) -> bool:
        return self.etat == EtatEquipement.ACTIF

    def configurer(self, commande: str) -> None:
        logging.info(f"Routeur {self.nom} : Application de la table de routage -> {commande}")


class Switch(EquipementBase):
    def __init__(self, nom: str, ip: str, etat: EtatEquipement, nb_ports: int) -> None:
        super().__init__(nom, ip, etat)
        self.nb_ports: int = nb_ports

    def ping(self) -> bool:
        return self.etat == EtatEquipement.ACTIF

    def configurer(self, commande: str) -> None:
        logging.info(f"Switch {self.nom} : Configuration des ports VLAN -> {commande}")


class Firewall(EquipementBase):
    def __init__(self, nom: str, ip: str, etat: EtatEquipement, regle_defaut: str) -> None:
        super().__init__(nom, ip, etat)
        self.regle_defaut: str = regle_defaut

    def ping(self) -> bool:
        return self.etat == EtatEquipement.ACTIF

    def configurer(self, commande: str) -> None:
        logging.info(f"Firewall {self.nom} : Blocage/Autorisation IP -> {commande}")


# --- AGRÉGATION (Sujet A : Le Site contient des équipements créés à l'extérieur) ---
class Site:
    """Classe conteneur appliquant la relation d'AGRÉGATION."""
    def __init__(self, nom_site: str) -> None:
        self.nom_site: str = nom_site
        # AGRÉGATION : La suppression du Site ne détruit pas les objets EquipementBase
        self.equipements: List[EquipementBase] = []

    def ajouter_equipement(self, equipement: EquipementBase) -> None:
        """Ajoute un équipement préexistant au site."""
        self.equipements.append(equipement)
        logging.info(f"Équipement {equipement.nom} rattaché au site : {self.nom_site}")