"""
Module pour scraper des pages web à partir de numéros SIREN
"""
import requests
from bs4 import BeautifulSoup
import time
import logging
from typing import Dict, Optional, List
import random

logger = logging.getLogger(__name__)

class WebScraper:
    """Classe pour scraper des pages web avec gestion des erreurs et anti-détection"""
    
    def __init__(self):
        """
        Initialise le scraper avec requests et BeautifulSoup
        """
        self.session = None
        
        # Configuration des headers pour éviter la détection
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'fr-FR,fr;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        
        self._setup_session()
    
    def _setup_session(self):
        """Configure la session requests"""
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
    def build_url(self, siren: str, base_url: str) -> str:
        """
        Construit l'URL à partir du SIREN
        
        Args:
            siren: Numéro SIREN
            base_url: URL de base du site à scraper
            
        Returns:
            URL complète
        """
        # Exemple d'URL - à adapter selon le site cible
        return f"{base_url}/{siren}"
    
    def scrape_page(self, url: str, siren: str) -> Dict[str, any]:
        """
        Scrape une page web avec requests et BeautifulSoup
        
        Args:
            url: URL à scraper
            siren: Numéro SIREN associé
            
        Returns:
            Dictionnaire contenant les données extraites
        """
        try:
            return self._scrape_with_requests(url, siren)
                
        except Exception as e:
            logger.error(f"Erreur lors du scraping de {url}: {e}")
            return {
                'siren': siren,
                'url': url,
                'error': str(e),
                'status': 'error'
            }
    
    def _scrape_with_requests(self, url: str, siren: str) -> Dict[str, any]:
        """Scrape avec requests et BeautifulSoup"""
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extraire les données - à adapter selon le site
            data = {
                'siren': siren,
                'url': url,
                'status': 'success',
                'company_name': self._extract_company_name(soup),
                'num_orias': self._extract_num_orias(soup),
                'etat_inscription': self._extract_etat_inscription(soup),
                'code_naf': self._extract_code_naf(soup),
                'rcs': self._extract_rcs(soup),
                'address': self._extract_address(soup),
                'phone': self._extract_phone(soup),
                'email': self._extract_email(soup),
                'website': self._extract_website(soup),
                'siren_from_page': self._extract_siren_from_page(soup),
            }
            
            logger.info(f"Scraping réussi pour SIREN {siren}")
            return data
            
        except requests.RequestException as e:
            logger.error(f"Erreur de requête pour {url}: {e}")
            return {
                'siren': siren,
                'url': url,
                'error': str(e),
                'status': 'error'
            }
    
    def _extract_company_name(self, soup: BeautifulSoup) -> str:
        """Extrait le nom de l'entreprise"""
        # Chercher dans le titre principal
        title_element = soup.select_one('.searchComponent h1.bigTitle')
        if title_element:
            return title_element.get_text().strip()
        
        # Chercher dans la liste des critères
        li_element = soup.select_one('li:has(.label:contains("Sigle, Enseigne, Nom commercial"))')
        if li_element:
            value_span = li_element.select_one('span:not(.label)')
            if value_span:
                return value_span.get_text().strip()
        
        return ''
    
    def _extract_etat_inscription(self, soup: BeautifulSoup) -> str:
        """Extrait l'état d'inscription"""
        li_element = soup.select_one('li:has(.label:contains("Etat & Inscriptions"))')
        if li_element:
            spans = li_element.select('span:not(.label)')
            if spans:
                return spans[0].get_text().strip()
        return ''
    
    def  _extract_num_orias(self, soup: BeautifulSoup) -> str:
        """Extrait le numéro ORIAS"""
        li_element = soup.select_one('li:has(.label:contains("N° Orias"))')
        if li_element:
            value_span = li_element.select_one('span:not(.label)')
            if value_span:
                return value_span.get_text().strip()
        return ''
    
    def _extract_code_naf(self, soup: BeautifulSoup) -> str:
        """Extrait le code NAF"""
        li_element = soup.select_one('li:has(.label:contains("Code NAF"))')
        if li_element:
            value_span = li_element.select_one('span:not(.label)')
            if value_span:
                return value_span.get_text().strip()
        return ''
    
    def _extract_rcs(self, soup: BeautifulSoup) -> str:
        """Extrait le RCS"""
        li_element = soup.select_one('li:has(.label:contains("RCS"))')
        if li_element:
            value_span = li_element.select_one('span:not(.label)')
            if value_span:
                return value_span.get_text().strip()
        return ''
    
    def _extract_address(self, soup: BeautifulSoup) -> str:
        """Extrait l'adresse"""
        li_element = soup.select_one('li:has(.label:contains("Adresse"))')
        if li_element:
            value_span = li_element.select_one('span:not(.label)')
            if value_span:
                return value_span.get_text().strip()
        return ''
    
    def _extract_phone(self, soup: BeautifulSoup) -> str:
        """Extrait le téléphone"""
        li_element = soup.select_one('li:has(.label:contains("Téléphone public"))')
        if li_element:
            value_span = li_element.select_one('span:not(.label)')
            if value_span:
                return value_span.get_text().strip()
        return ''
    
    def _extract_email(self, soup: BeautifulSoup) -> str:
        """Extrait l'email"""
        li_element = soup.select_one('li:has(.label:contains("Email public"))')
        if li_element:
            value_span = li_element.select_one('span:not(.label)')
            if value_span:
                return value_span.get_text().strip()
        return ''
    
    def _extract_siren_from_page(self, soup: BeautifulSoup) -> str:
        """Extrait le numéro SIREN depuis la page"""
        li_element = soup.select_one('li:has(.label:contains("N° SIREN"))')
        if li_element:
            value_span = li_element.select_one('span:not(.label)')
            if value_span:
                return value_span.get_text().strip()
        return ''
    
    def _extract_website(self, soup: BeautifulSoup) -> str:
        """Extrait le site internet"""
        li_element = soup.select_one('li:has(.label:contains("Site internet"))')
        if li_element:
            # Chercher d'abord dans le lien <a>
            link_element = li_element.select_one('a')
            if link_element:
                return link_element.get_text().strip()
            # Sinon chercher dans le span
            value_span = li_element.select_one('span:not(.label)')
            if value_span:
                return value_span.get_text().strip()
        return ''

    def close(self):
        """Ferme la session requests"""
        if self.session:
            self.session.close()
