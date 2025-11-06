#!/usr/bin/env python3
"""
Script principal pour scraper des pages web à partir de numéros SIREN dans un CSV
Utilise le fichier config.py pour la configuration
"""
import logging
import sys
from pathlib import Path
import time
import random
from concurrent.futures import ThreadPoolExecutor, as_completed

from src.csv_reader import CSVReader
from src.web_scraper import WebScraper
from src.result_saver import ResultSaver
import src.config as config

# Configuration du logging (terminal seulement)
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def scrape_single_siren(siren: str) -> dict:
    """Scrape une page pour un SIREN"""
    scraper = WebScraper()
    try:
        url = scraper.build_url(siren, config.BASE_URL)
        result = scraper.scrape_page(url, siren)
        scraper.close()
        return result
    except Exception as e:
        logger.error(f"Erreur lors du scraping de {siren}: {e}")
        scraper.close()
        return {
            'siren': siren,
            'url': scraper.build_url(siren, config.BASE_URL),
            'error': str(e),
            'status': 'error'
        }

def main():
    """Fonction principale utilisant la configuration"""
    try:
        # Vérifier que le fichier CSV existe
        csv_path = Path(config.CSV_FILE)
        if not csv_path.exists():
            logger.error(f"Le fichier CSV {csv_path} n'existe pas")
            logger.error(f"Vérifiez le paramètre CSV_FILE dans config.py")
            sys.exit(1)
        
        logger.info("=== DÉBUT DU SCRAPING ===")
        logger.info(f"Fichier CSV: {csv_path}")
        logger.info(f"URL de base: {config.BASE_URL}")
        logger.info(f"Colonne SIREN: {config.SIREN_COLUMN}")
        logger.info("Utilisation de requests et BeautifulSoup")
        
        # Lire le CSV
        logger.info("Lecture du fichier CSV...")
        csv_reader = CSVReader(str(csv_path), config.SIREN_COLUMN)
        siren_list = csv_reader.get_valid_siren_list()
        
        if not siren_list:
            logger.error("Aucun SIREN valide trouvé dans le CSV")
            sys.exit(1)
        
        # Limiter le nombre si spécifié dans la config
        if config.LIMIT:
            siren_list = siren_list[:config.LIMIT]
            logger.info(f"Limitation à {config.LIMIT} SIREN (configuré dans config.py)")
        
        logger.info(f"Nombre de SIREN à traiter: {len(siren_list)}")
        
        # Initialiser le scraper
        scraper = WebScraper()
        
        # Initialiser le sauvegardeur
        saver = ResultSaver(config.OUTPUT_DIR)
        
        try:
            # Scraper les pages en parallèle
            logger.info("Début du scraping parallèle...")
            logger.info(f"Utilisation de {config.MAX_WORKERS} workers parallèles")
            
            start_time = time.time()
            results = []
            
            with ThreadPoolExecutor(max_workers=config.MAX_WORKERS) as executor:
                # Soumettre toutes les tâches
                future_to_siren = {
                    executor.submit(scrape_single_siren, siren): siren 
                    for siren in siren_list
                }
                
                # Traiter les résultats au fur et à mesure
                for future in as_completed(future_to_siren):
                    siren = future_to_siren[future]
                    try:
                        result = future.result()
                        results.append(result)
                        
                        status = result.get('status', 'unknown')
                        logger.info(f"SIREN {siren}: {status}")
                        
                    except Exception as e:
                        logger.error(f"SIREN {siren} a généré une exception: {e}")
                        results.append({
                            'siren': siren,
                            'url': f"{config.BASE_URL}/{siren}",
                            'error': str(e),
                            'status': 'error'
                        })
            
            end_time = time.time()
            total_time = end_time - start_time
            
            logger.info(f"Scraping terminé en {total_time:.2f} secondes")
            logger.info(f"Vitesse moyenne: {len(siren_list)/total_time:.2f} SIREN/seconde")
            
            # Sauvegarder les résultats
            logger.info("Sauvegarde des résultats...")
            if config.OUTPUT_FORMAT == 'csv':
                output_file = saver.save_to_csv(results)
                logger.info(f"Résultats sauvegardés dans: {output_file}")
            elif config.OUTPUT_FORMAT == 'json':
                output_file = saver.save_to_json(results)
                logger.info(f"Résultats sauvegardés dans: {output_file}")
            else:  # all
                files_created = saver.save_all_formats(results)
                logger.info("Fichiers créés:")
                for format_type, filepath in files_created.items():
                    logger.info(f"  {format_type}: {filepath}")
            
            # Statistiques finales
            success_count = len([r for r in results if r.get('status') == 'success'])
            error_count = len([r for r in results if r.get('status') == 'error'])
            
            logger.info("=== SCRAPING TERMINÉ ===")
            logger.info(f"Total traité: {len(results)}")
            logger.info(f"Succès: {success_count}")
            logger.info(f"Erreurs: {error_count}")
            logger.info(f"Taux de succès: {success_count/len(results)*100:.1f}%")
            
        finally:
            # Les scrapers sont fermés individuellement dans chaque thread
            pass
    
    except KeyboardInterrupt:
        logger.info("Scraping interrompu par l'utilisateur")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Erreur fatale: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
