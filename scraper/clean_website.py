#!/usr/bin/env python3
"""
Script pour nettoyer et corriger la colonne website dans le fichier CSV
- Supprime les emails de la colonne website
- Ajoute www. devant les domaines sans protocole
"""
import pandas as pd
import re
import sys
import os
from urllib.parse import urlparse
import logging
import requests
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# Configuration du logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def is_email(text):
    """
    Vérifie si le texte est un email
    """
    if not text or pd.isna(text):
        return False
    
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(email_pattern, str(text).strip()))

def is_only_numbers(text):
    """
    Vérifie si le texte contient uniquement des numéros
    """
    if not text or pd.isna(text):
        return False
    
    text = str(text).strip()
    # Pattern pour uniquement des numéros (avec ou sans espaces, points, tirets)
    number_pattern = r'^[\d\s\.\-\+\(\)]+$'
    return bool(re.match(number_pattern, text))

def is_valid_domain(text):
    """
    Vérifie si le texte ressemble à un domaine valide
    """
    if not text or pd.isna(text):
        return False
    
    text = str(text).strip()
    
    # Pattern pour un domaine valide (ex: example.com, subdomain.example.fr)
    domain_pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)*\.[a-zA-Z]{2,}$'
    
    return bool(re.match(domain_pattern, text))

def is_all_uppercase(text):
    """
    Vérifie si le texte est entièrement en majuscules
    """
    if not text or pd.isna(text):
        return False
    
    text = str(text).strip()
    return text.isupper() and any(c.isalpha() for c in text)

def clean_website(website):
    """
    Nettoie et corrige la valeur du website
    """
    if not website or pd.isna(website):
        return ""
    
    website = str(website).strip()
    
    # Si c'est un email, on vide la colonne
    if is_email(website):
        logger.info(f"Email détecté dans website: {website} -> vide")
        return ""
    
    # Si c'est uniquement des numéros, on vide la colonne
    if is_only_numbers(website):
        logger.info(f"Numéros uniquement détectés dans website: {website} -> vide")
        return ""
    
    # Si c'est vide ou juste des espaces
    if not website:
        return ""
    
    # Si le texte ne contient pas de ".", on vide la colonne
    if '.' not in website:
        logger.info(f"Pas de '.' détecté dans website: {website} -> vide")
        return ""
    
    # Si tout est en majuscules, on met en minuscules
    if is_all_uppercase(website):
        website = website.lower()
        logger.info(f"Majuscules converties en minuscules: {website}")
    
    # Si ça commence par plusieurs w (wwww, wwwww, etc.), on garde seulement www
    if re.match(r'^w{3,}', website):
        # Trouver où commence le vrai domaine après les w
        domain_start = 0
        for i, char in enumerate(website):
            if char != 'w':
                domain_start = i
                break
        
        if domain_start > 0:
            website = 'www' + website[domain_start:]
        else:
            website = 'www'
        logger.info(f"Plusieurs w détectés -> corrigé en www")
    
    # Si ça commence déjà par http:// ou https://, on garde tel quel
    if website.startswith(('http://', 'https://')):
        return website
    
    # Si ça commence par www., on ajoute https://
    if website.startswith('www.'):
        return f"https://{website}"
    
    # Si c'est un domaine valide, on ajoute www. et https://
    if is_valid_domain(website):
        return f"https://www.{website}"
    
    # Si ça contient des caractères suspects, on vide
    if any(char in website for char in [' ', '\t', '\n', '\r']):
        logger.warning(f"Caractères suspects dans website: {website} -> vide")
        return ""
    
    # Sinon, on essaie d'ajouter www. et https://
    return f"https://www.{website}"

def is_url_valid(url):
    """
    Vérifie si l'URL est valide et fonctionne
    """
    if not url or pd.isna(url) or url == "":
        return False
    
    try:
        # Vérifier d'abord la syntaxe de l'URL
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            return False
        
        # Tester si l'URL répond (avec timeout court)
        response = requests.head(url, timeout=3, allow_redirects=True)
        return response.status_code < 400
        
    except Exception as e:
        logger.debug(f"URL non valide: {url} - {e}")
        return False

def check_urls_parallel(urls, max_workers=10):
    """
    Vérifie les URLs en parallèle avec un nombre maximum de workers
    """
    results = {}
    
    def check_single_url(url):
        return url, is_url_valid(url)
    
    logger.info(f"Vérification de {len(urls)} URLs avec {max_workers} workers...")
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Soumettre toutes les tâches
        future_to_url = {executor.submit(check_single_url, url): url for url in urls}
        
        # Collecter les résultats au fur et à mesure
        completed = 0
        for future in as_completed(future_to_url):
            try:
                url, is_valid = future.result()
                results[url] = is_valid
                completed += 1
                
                # Afficher le progrès tous les 100 URLs
                if completed % 100 == 0:
                    logger.info(f"Progrès: {completed}/{len(urls)} URLs vérifiées")
                    
            except Exception as e:
                url = future_to_url[future]
                logger.error(f"Erreur lors de la vérification de {url}: {e}")
                results[url] = False
    
    logger.info(f"Vérification terminée: {completed}/{len(urls)} URLs traitées")
    return results

def process_csv(input_file, output_file=None):
    """
    Traite le fichier CSV pour nettoyer la colonne website
    """
    if output_file is None:
        # Créer le nom du fichier de sortie
        base_name = os.path.splitext(input_file)[0]
        output_file = f"{base_name}_cleaned.csv"
    
    logger.info(f"Lecture du fichier: {input_file}")
    
    try:
        # Lire le CSV avec virgule comme séparateur
        df = pd.read_csv(input_file)
        
        logger.info(f"Fichier lu: {len(df)} lignes, {len(df.columns)} colonnes")
        
        # Vérifier si la colonne website existe
        if 'website' not in df.columns:
            logger.error("Colonne 'website' non trouvée dans le fichier CSV")
            logger.info(f"Colonnes disponibles: {list(df.columns)}")
            return False
        
        # Statistiques avant traitement
        total_websites = len(df)
        non_empty_websites = df['website'].notna().sum()
        empty_websites = total_websites - non_empty_websites
        
        logger.info(f"Statistiques avant traitement:")
        logger.info(f"  - Total de lignes: {total_websites}")
        logger.info(f"  - Websites non vides: {non_empty_websites}")
        logger.info(f"  - Websites vides: {empty_websites}")
        
        # Créer une nouvelle colonne clean_website
        logger.info("Création de la colonne clean_website...")
        
        # Compter les changements
        emails_removed = 0
        numbers_removed = 0
        no_dot_removed = 0
        uppercase_converted = 0
        multiple_w_corrected = 0
        www_added = 0
        https_added = 0
        
        # Créer la nouvelle colonne clean_website
        df['clean_website'] = df['website'].apply(lambda x: clean_website(x))
        
        # Créer la colonne booléenne pour vérifier la validité des URLs en parallèle
        logger.info("Vérification de la validité des URLs en parallèle...")
        
        # Récupérer toutes les URLs uniques pour éviter les doublons
        unique_urls = df['clean_website'].dropna().unique().tolist()
        unique_urls = [url for url in unique_urls if url != ""]
        
        # Vérifier les URLs en parallèle avec plus de workers
        url_validation_results = check_urls_parallel(unique_urls, max_workers=50)
        
        # Appliquer les résultats à la colonne
        df['url_valid'] = df['clean_website'].map(url_validation_results).fillna(False)
        
        # Compter les changements
        for index, row in df.iterrows():
            original_website = row['website']
            cleaned_website = row['clean_website']
            
            if original_website != cleaned_website:
                if is_email(str(original_website)):
                    emails_removed += 1
                elif is_only_numbers(str(original_website)):
                    numbers_removed += 1
                elif '.' not in str(original_website):
                    no_dot_removed += 1
                elif is_all_uppercase(str(original_website)):
                    uppercase_converted += 1
                elif re.match(r'^w{3,}', str(original_website)):
                    multiple_w_corrected += 1
                elif not str(original_website).startswith(('http://', 'https://')):
                    if str(cleaned_website).startswith('https://www.'):
                        www_added += 1
                        https_added += 1
                    elif str(cleaned_website).startswith('https://'):
                        https_added += 1
        
        # Statistiques après traitement
        logger.info(f"Statistiques après traitement:")
        logger.info(f"  - Emails supprimés: {emails_removed}")
        logger.info(f"  - Numéros supprimés: {numbers_removed}")
        logger.info(f"  - Sans '.' supprimés: {no_dot_removed}")
        logger.info(f"  - Majuscules converties: {uppercase_converted}")
        logger.info(f"  - Multiples w corrigés: {multiple_w_corrected}")
        logger.info(f"  - www. ajouté: {www_added}")
        logger.info(f"  - https:// ajouté: {https_added}")
        
        # Statistiques de validité des URLs
        valid_urls = df['url_valid'].sum()
        total_urls = len(df)
        logger.info(f"Statistiques de validité des URLs:")
        logger.info(f"  - URLs valides: {valid_urls}")
        logger.info(f"  - URLs non valides: {total_urls - valid_urls}")
        logger.info(f"  - Pourcentage valide: {(valid_urls/total_urls)*100:.1f}%")
        
        # Sauvegarder le fichier nettoyé avec point-virgule comme séparateur
        logger.info(f"Sauvegarde du fichier nettoyé: {output_file}")
        df.to_csv(output_file, index=False, sep=';')
        
        logger.info("Traitement terminé avec succès!")
        return True
        
    except Exception as e:
        logger.error(f"Erreur lors du traitement: {e}")
        return False

def main():
    """
    Fonction principale
    """
    # Fichier CSV à traiter
    input_file = "results/scraping_results_20251001_111924.csv"
    output_file = "results/scraping_results_20251001_111924_cleaned.csv"
    
    if not os.path.exists(input_file):
        logger.error(f"Fichier d'entrée non trouvé: {input_file}")
        return False
    
    success = process_csv(input_file, output_file)
    
    if success:
        print(f"\n✅ Traitement réussi!")
        print(f"📁 Fichier de sortie: {output_file}")
    else:
        print(f"\n❌ Erreur lors du traitement")
    
    return success

if __name__ == "__main__":
    main()
