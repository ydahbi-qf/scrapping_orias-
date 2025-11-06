"""
Module pour sauvegarder les résultats du scraping
"""
import pandas as pd
import json
import logging
from typing import List, Dict, Any
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)

class ResultSaver:
    """Classe pour sauvegarder les résultats du scraping"""
    
    def __init__(self, output_dir: str = "results"):
        """
        Initialise le sauvegardeur de résultats
        
        Args:
            output_dir: Répertoire de sortie pour les fichiers
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
    def save_to_csv(self, results: List[Dict[str, Any]], filename: str = None) -> str:
        """
        Sauvegarde les résultats en CSV
        
        Args:
            results: Liste des résultats à sauvegarder
            filename: Nom du fichier (optionnel)
            
        Returns:
            Chemin du fichier créé
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"scraping_results_{timestamp}.csv"
        
        filepath = self.output_dir / filename
        
        try:
            df = pd.DataFrame(results)
            df.to_csv(filepath, index=False, encoding='utf-8')
            
            logger.info(f"Résultats sauvegardés dans {filepath}")
            logger.info(f"Nombre d'enregistrements: {len(results)}")
            
            # Statistiques
            success_count = len([r for r in results if r.get('status') == 'success'])
            error_count = len([r for r in results if r.get('status') == 'error'])
            
            logger.info(f"Succès: {success_count}, Erreurs: {error_count}")
            
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde CSV: {e}")
            raise
    
    def save_to_json(self, results: List[Dict[str, Any]], filename: str = None) -> str:
        """
        Sauvegarde les résultats en JSON
        
        Args:
            results: Liste des résultats à sauvegarder
            filename: Nom du fichier (optionnel)
            
        Returns:
            Chemin du fichier créé
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"scraping_results_{timestamp}.json"
        
        filepath = self.output_dir / filename
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Résultats sauvegardés dans {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde JSON: {e}")
            raise
    
    def save_summary_report(self, results: List[Dict[str, Any]], filename: str = None) -> str:
        """
        Crée un rapport de synthèse
        
        Args:
            results: Liste des résultats
            filename: Nom du fichier (optionnel)
            
        Returns:
            Chemin du fichier créé
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"scraping_summary_{timestamp}.txt"
        
        filepath = self.output_dir / filename
        
        try:
            total_count = len(results)
            success_count = len([r for r in results if r.get('status') == 'success'])
            error_count = len([r for r in results if r.get('status') == 'error'])
            
            # Compter les erreurs par type
            error_types = {}
            for result in results:
                if result.get('status') == 'error':
                    error_msg = result.get('error', 'Unknown error')
                    error_type = error_msg.split(':')[0] if ':' in error_msg else error_msg
                    error_types[error_type] = error_types.get(error_type, 0) + 1
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("=== RAPPORT DE SCRAPING ===\n\n")
                f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total des SIREN traités: {total_count}\n")
                f.write(f"Succès: {success_count} ({success_count/total_count*100:.1f}%)\n")
                f.write(f"Erreurs: {error_count} ({error_count/total_count*100:.1f}%)\n\n")
                
                if error_types:
                    f.write("=== TYPES D'ERREURS ===\n")
                    for error_type, count in error_types.items():
                        f.write(f"- {error_type}: {count}\n")
                    f.write("\n")
                
                f.write("=== DÉTAIL DES ERREURS ===\n")
                for result in results:
                    if result.get('status') == 'error':
                        f.write(f"SIREN {result.get('siren', 'N/A')}: {result.get('error', 'Unknown error')}\n")
            
            logger.info(f"Rapport de synthèse créé: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Erreur lors de la création du rapport: {e}")
            raise
    
    def save_all_formats(self, results: List[Dict[str, Any]], base_filename: str = None) -> Dict[str, str]:
        """
        Sauvegarde dans tous les formats
        
        Args:
            results: Liste des résultats
            base_filename: Nom de base pour les fichiers
            
        Returns:
            Dictionnaire avec les chemins des fichiers créés
        """
        if not base_filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_filename = f"scraping_results_{timestamp}"
        
        files_created = {}
        
        try:
            # CSV
            csv_file = self.save_to_csv(results, f"{base_filename}.csv")
            files_created['csv'] = csv_file
            
            # JSON
            json_file = self.save_to_json(results, f"{base_filename}.json")
            files_created['json'] = json_file
            
            # Rapport
            report_file = self.save_summary_report(results, f"{base_filename}_summary.txt")
            files_created['report'] = report_file
            
            logger.info("Sauvegarde complète terminée")
            return files_created
            
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde complète: {e}")
            raise
