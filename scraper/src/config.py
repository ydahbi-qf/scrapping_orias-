# Configuration du scraper ORIAS
# Modifiez les valeurs ci-dessous selon vos besoins

# =============================================================================
# CONFIGURATION DU CSV
# =============================================================================
CSV_FILE = "orias_cgp.csv"  # Chemin vers le fichier CSV contenant les SIREN
SIREN_COLUMN = "SIREN"       # Nom de la colonne contenant les SIREN

# =============================================================================
# CONFIGURATION DU SCRAPING
# =============================================================================
# URL de base ORIAS
BASE_URL = "https://www.orias.fr/home/showIntermediaire"

# Configuration du parallélisme
MAX_WORKERS = 8             # Nombre de threads parallèles (recommandé: 3-10)

# Limitation pour les tests (None = pas de limite)
LIMIT = None              # Exemple: LIMIT = 10 pour tester avec 10 SIREN

# =============================================================================
# CONFIGURATION DE LA SAUVEGARDE
# =============================================================================
OUTPUT_DIR = "results"       # Répertoire de sortie
OUTPUT_FORMAT = "csv"        # Format de sortie: "csv", "json", ou "all"

# =============================================================================
# CONFIGURATION DU LOGGING
# =============================================================================
LOG_LEVEL = "INFO"          # Niveau de log: "DEBUG", "INFO", "WARNING", "ERROR"
LOG_FILE = "orias_scraper.log"  # Fichier de log

# =============================================================================
# CONFIGURATION DES DÉLAIS (optionnel)
# =============================================================================
# Délais entre les requêtes (en secondes)
DELAY_MIN = 1.0             # Délai minimum
DELAY_MAX = 3.0             # Délai maximum

# =============================================================================
# CONFIGURATION DES HEADERS (optionnel)
# =============================================================================
# Headers personnalisés pour les requêtes
CUSTOM_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'fr-FR,fr;q=0.9,en;q=0.8',
    'Accept-Encoding': 'gzip, deflate',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
}

# =============================================================================
# CONFIGURATION DES TIMEOUTS
# =============================================================================
REQUEST_TIMEOUT = 30         # Timeout des requêtes en secondes
CONNECTION_TIMEOUT = 10      # Timeout de connexion en secondes

# =============================================================================
# CONFIGURATION DES EXTRACTIONS ORIAS
# =============================================================================
# Patterns regex pour l'extraction des données ORIAS
ORIAS_PATTERNS = {
    'numero_orias': r'N° Orias\s+(\d+)',
    'numero_siren': r'N° SIREN\s+(\d{3}\s+\d{3}\s+\d{3})',
    'statut': r'Statut\s+([^\n]+)',
    'etat_inscriptions': r'Etat & Inscriptions\s+([^\n]+)',
    'forme_juridique': r'Forme juridique\s+([^\n]+)',
    'code_naf': r'Code NAF\s+([^\n]+)',
    'rcs': r'RCS\s+([^\n]+)',
    'adresse': r'Adresse\s+([^\n]+(?:\n[^\n]+)*?)(?=\n[A-Z])',
    'telephone_public': r'Téléphone public\s+([^\n]+)',
    'email_public': r'Email public\s+([^\n]+)',
    'site_internet': r'Site internet\s+([^\n]+)',
}

# =============================================================================
# CONFIGURATION DES FICHIERS DE TEST
# =============================================================================
# Fichiers pour les tests
TEST_CSV_FILE = "orias_test.csv"  # Fichier CSV de test
TEST_SIREN = "011079748"          # SIREN de test (Sonia Bonneau Finances)

# =============================================================================
# CONFIGURATION DES NOTIFICATIONS (optionnel)
# =============================================================================
# Configuration pour les notifications (email, webhook, etc.)
NOTIFICATIONS = {
    'enabled': False,        # Activer les notifications
    'email': {
        'smtp_server': 'smtp.gmail.com',
        'smtp_port': 587,
        'username': '',
        'password': '',
        'to_email': '',
    },
    'webhook': {
        'url': '',
        'headers': {},
    }
}

# =============================================================================
# CONFIGURATION DU CACHE (optionnel)
# =============================================================================
# Configuration du cache pour éviter les requêtes répétées
CACHE = {
    'enabled': False,        # Activer le cache
    'cache_dir': 'cache',   # Répertoire du cache
    'ttl': 3600,           # Durée de vie du cache en secondes
}

# =============================================================================
# CONFIGURATION DES PROXIES (optionnel)
# =============================================================================
# Configuration des proxies pour le scraping
PROXIES = {
    'enabled': False,        # Activer les proxies
    'list': [               # Liste des proxies
        # 'http://proxy1:port',
        # 'http://proxy2:port',
    ],
    'rotation': True,       # Rotation des proxies
}

# =============================================================================
# CONFIGURATION DES RETRY (optionnel)
# =============================================================================
# Configuration des tentatives en cas d'échec
RETRY = {
    'enabled': True,        # Activer les retry
    'max_attempts': 3,      # Nombre maximum de tentatives
    'delay': 2.0,          # Délai entre les tentatives en secondes
    'backoff_factor': 2.0,  # Facteur d'augmentation du délai
}
