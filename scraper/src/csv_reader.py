"""
Module pour lire et traiter les fichiers CSV contenant les numéros SIREN
"""
import pandas as pd
import logging
from typing import List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

class CSVReader:
    """Classe pour lire et valider les fichiers CSV contenant des SIREN"""
    
    def __init__(self, csv_path: str, siren_column: str = "siren"):
        """
        Initialise le lecteur CSV
        
        Args:
            csv_path: Chemin vers le fichier CSV
            siren_column: Nom de la colonne contenant les SIREN
        """
        self.csv_path = Path(csv_path)
        self.siren_column = siren_column
        self.data = None
        
    def read_csv(self) -> pd.DataFrame:
        """
        Lit le fichier CSV et retourne un DataFrame
        
        Returns:
            DataFrame contenant les données du CSV
            
        Raises:
            FileNotFoundError: Si le fichier CSV n'existe pas
            ValueError: Si la colonne SIREN n'existe pas
        """
        if not self.csv_path.exists():
            raise FileNotFoundError(f"Le fichier CSV {self.csv_path} n'existe pas")
            
        try:
            self.data = pd.read_csv(self.csv_path, sep=";")
            logger.info(f"CSV lu avec succès: {len(self.data)} lignes")
            
            # Vérifier que la colonne SIREN existe
            if self.siren_column not in self.data.columns:
                available_columns = ", ".join(self.data.columns)
                raise ValueError(f"Colonne '{self.siren_column}' non trouvée. Colonnes disponibles: {available_columns}")
                
            return self.data
            
        except Exception as e:
            logger.error(f"Erreur lors de la lecture du CSV: {e}")
            raise
    
    def get_siren_list(self) -> List[str]:
        """
        Retourne la liste des numéros SIREN
        
        Returns:
            Liste des SIREN sous forme de chaînes
        """
        if self.data is None:
            self.read_csv()
            
        # Nettoyer et valider les SIREN
        siren_list = self.data[self.siren_column].astype(str).str.strip()
        
        # Filtrer les valeurs vides et invalides
        siren_list = siren_list[siren_list != '']
        siren_list = siren_list[siren_list != 'nan']
        
        # Convertir en liste et supprimer les doublons
        unique_siren = list(siren_list.unique())
        
        logger.info(f"{len(unique_siren)} SIREN uniques trouvés")
        return unique_siren
    
    def validate_siren(self, siren: str) -> bool:
        """
        Valide le format d'un numéro SIREN
        
        Args:
            siren: Numéro SIREN à valider
            
        Returns:
            True si le SIREN est valide, False sinon
        """
        # Un SIREN doit contenir exactement 9 chiffres
        return siren.isdigit() and len(siren) == 9
    
    def get_valid_siren_list(self) -> List[str]:
        """
        Retourne la liste des SIREN valides uniquement
        
        Returns:
            Liste des SIREN valides
        """
        siren_list = self.get_siren_list()
        valid_siren = [siren for siren in siren_list if self.validate_siren(siren)]
        
        invalid_count = len(siren_list) - len(valid_siren)
        if invalid_count > 0:
            logger.warning(f"{invalid_count} SIREN invalides ignorés")
            
        logger.info(f"{len(valid_siren)} SIREN valides trouvés")
        return valid_siren
