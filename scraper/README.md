# Scraper Web basé sur SIREN

Ce projet permet de scraper des pages web à partir de numéros SIREN contenus dans un fichier CSV.

## 🚀 Fonctionnalités

- **Lecture CSV** : Lecture et validation des numéros SIREN depuis un fichier CSV
- **Scraping simple** : Utilise requests et BeautifulSoup pour un scraping efficace
- **Anti-détection** : Délais aléatoires, headers réalistes, rotation d'user agents
- **Gestion d'erreurs** : Gestion robuste des erreurs avec logging détaillé
- **Sauvegarde multiple** : Export en CSV, JSON et rapport de synthèse
- **Configuration flexible** : Paramètres configurables via ligne de commande

## 📋 Prérequis

- Python 3.8+

## 🛠️ Installation

1. **Cloner ou télécharger le projet**
```bash
cd /home/ydahbi/scraper
```

2. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

3. **Configurer l'environnement (optionnel)**
```bash
cp .env.example .env
# Modifier .env selon vos besoins
```

## 📊 Format du fichier CSV

Votre fichier CSV doit contenir une colonne avec les numéros SIREN. Par défaut, la colonne s'appelle `siren`, mais vous pouvez spécifier un autre nom.

**Exemple de fichier CSV :**
```csv
siren,company_name,notes
123456789,Entreprise Test 1,Note pour test
987654321,Entreprise Test 2,Autre note
111222333,Entreprise Test 3,Troisième entreprise
```

## 🎯 Utilisation

### Utilisation basique
```bash
python main.py input.csv https://example.com
```

### Utilisation avancée
```bash
python main.py input.csv https://example.com \
    --siren-column "numero_siren" \
    --use-selenium \
    --delay-min 2.0 \
    --delay-max 5.0 \
    --limit 10 \
    --output-dir "mes_resultats"
```

### Paramètres disponibles

| Paramètre | Description | Défaut |
|-----------|-------------|---------|
| `csv_file` | Chemin vers le fichier CSV | Obligatoire |
| `base_url` | URL de base du site à scraper | Obligatoire |
| `--siren-column` | Nom de la colonne SIREN | `siren` |
| `--delay-min` | Délai minimum entre requêtes (s) | `1.0` |
| `--delay-max` | Délai maximum entre requêtes (s) | `3.0` |
| `--output-dir` | Répertoire de sortie | `results` |
| `--limit` | Limiter le nombre de SIREN | Aucune limite |
| `--output-format` | Format de sortie (csv/json/all) | `all` |

## 📁 Structure du projet

```
scraper/
├── main.py              # Script principal
├── csv_reader.py        # Lecteur de CSV
├── web_scraper.py       # Scraper web
├── result_saver.py      # Sauvegardeur de résultats
├── requirements.txt     # Dépendances Python
├── .env.example         # Exemple de configuration
├── example_siren.csv    # Exemple de fichier CSV
├── README.md            # Ce fichier
└── results/             # Répertoire de sortie (créé automatiquement)
```

## 🔧 Personnalisation

### Adapter l'extraction de données

Modifiez les méthodes d'extraction dans `web_scraper.py` :

```python
def _extract_company_name(self, soup: BeautifulSoup) -> str:
    # Ajoutez vos sélecteurs CSS spécifiques
    selectors = [
        'h1.company-name',      # Votre sélecteur
        '.entreprise-nom',      # Autre sélecteur
        '[data-testid="company-name"]'
    ]
    # ... reste du code
```

### Changer l'URL de construction

Modifiez la méthode `build_url` dans `web_scraper.py` :

```python
def build_url(self, siren: str, base_url: str) -> str:
    # Adaptez selon le site cible
    return f"{base_url}/entreprise/{siren}"
    # ou
    return f"{base_url}/search?siren={siren}"
```

## 📈 Résultats

Le scraper génère plusieurs fichiers :

- **CSV** : Données structurées pour analyse
- **JSON** : Données complètes avec métadonnées
- **Rapport** : Synthèse avec statistiques et erreurs

### Exemple de sortie CSV
```csv
siren,url,status,title,company_name,address,phone,email,website,activity
123456789,https://example.com/entreprise/123456789,success,Page Entreprise,Entreprise Test,123 Rue Test,0123456789,contact@test.com,https://test.com,Informatique
```

## 🚨 Gestion des erreurs

Le scraper gère automatiquement :
- **Erreurs réseau** : Timeouts, connexions refusées
- **Pages introuvables** : 404, 403, etc.
- **SIREN invalides** : Validation du format
- **Rate limiting** : Délais automatiques entre requêtes

## 📝 Logs

Les logs sont sauvegardés dans :
- `scraper.log` : Fichier de log détaillé
- Console : Affichage en temps réel

## ⚠️ Considérations légales

- Respectez les `robots.txt` du site cible
- Utilisez des délais appropriés entre requêtes
- Vérifiez les conditions d'utilisation du site
- Ne surchargez pas les serveurs

## 🐛 Dépannage

### Erreur "ChromeDriver not found"
```bash
# Installer Chrome/Chromium
sudo apt-get install chromium-browser
# ou
sudo apt-get install google-chrome-stable
```

### Erreur de permissions
```bash
chmod +x main.py
```

### Problèmes de mémoire
- Utilisez `--limit` pour tester avec moins de données
- Augmentez les délais avec `--delay-min` et `--delay-max`

## 📞 Support

Pour toute question ou problème :
1. Vérifiez les logs dans `scraper.log`
2. Testez avec `--limit 5` pour isoler le problème
3. Vérifiez que votre CSV est au bon format

## 🔄 Exemples d'utilisation

### Test rapide
```bash
python main.py example_siren.csv https://example.com --limit 3
```

### Scraping complet
```bash
python main.py data.csv https://site-cible.com --delay-min 2 --delay-max 4
```

### Export JSON uniquement
```bash
python main.py data.csv https://site-cible.com --output-format json
```
