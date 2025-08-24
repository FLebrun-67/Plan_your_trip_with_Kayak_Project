# 🌟 Projet Kayak - Recommandation de Destinations de Vacances

## 📋 Description du Projet

Ce projet vise à créer un système de recommandation intelligent pour aider les utilisateurs à choisir leurs destinations de vacances idéales en croisant des données météorologiques et hôtelières. L'objectif est de fournir des recommandations basées sur des critères objectifs : météo optimale et qualité d'hébergement.

## 🎯 Objectifs

- **70% des utilisateurs** souhaitent plus d'informations sur leurs destinations
- Créer un système de recommandation basé sur des **données réelles**
- Combiner **météo** et **hôtels** pour des suggestions optimales
- Fournir des visualisations interactives sur carte

## 🛠️ Architecture Technique

### Stack Technologique
- **Python** : Traitement des données et APIs
- **AWS RDS (PostgreSQL)** : Base de données relationnelle
- **AWS S3** : Stockage des données (Data Lake)
- **Plotly** : Visualisations cartographiques interactives
- **Pandas/NumPy** : Analyse et manipulation des données

### APIs Utilisées
- **API Géolocalisation** : Récupération des coordonnées des destinations
- **API Météo** : Données météorologiques sur 7 jours (température, précipitations, vent)
- **Web Scraping Booking.com** : Données hôtelières (scores, prix, descriptions)

## 🔄 Pipeline ETL

### 1. **Extract (Extraction)**
```python
# Récupération des coordonnées via API géolocalisation
coordinates_api → coordinates.csv

# Données météorologiques via API météo
weather_api → previsions_meteo.csv (35 villes, 31 colonnes)

# Scraping des hôtels Booking.com
booking_scraper → hotels.csv (900 hôtels, 7 colonnes)
```

### 2. **Transform (Transformation)**
```python
# Nettoyage et harmonisation des données
- Standardisation des noms de colonnes
- Conversion des types de données
- Calcul des scores météorologiques combinés
- Score global = (Température×0.4) + (Précipitations×0.35) + (Vent×0.25)
```

### 3. **Load (Chargement)**
```python
# Stockage S3 (Data Lake)
├── hotels.csv
└── previsions_meteo.csv

# Base de données PostgreSQL (Data Warehouse)
├── Table hotels (900 entrées)
└── Table previsions_meteo (35 entrées)
```

## 📊 Structure des Données

### Table `previsions_meteo` (35 villes)
| Colonne | Type | Description |
|---------|------|-------------|
| `city` | String | Nom de la ville |
| `latitude/longitude` | Float | Coordonnées GPS |
| `temperature_jour_1-7` | Float | Températures sur 7 jours |
| `precipitation_jour_1-7` | Float | Précipitations sur 7 jours |
| `vitesse_vent_jour_1-7` | Float | Vitesse du vent sur 7 jours |
| `humidite_jour_1-7` | Integer | Humidité sur 7 jours |

### Table `hotels` (900 hôtels)
| Colonne | Type | Description |
|---------|------|-------------|
| `hotel_name` | String | Nom de l'hôtel |
| `city` | String | Ville de l'hôtel |
| `score` | Float | Note sur 10 |
| `latitude/longitude` | Float | Coordonnées GPS |
| `hotel_url` | String | Lien Booking.com |
| `description` | Text | Description de l'hôtel |

## 🧮 Algorithme de Recommandation

### Score Météorologique Combiné
```python
score_temperature = max(0, min(10, temperature_moyenne - 10))
score_precipitation = max(0, min(10, 10 - precipitation_moyenne))  
score_vent = max(0, min(10, 10 - vitesse_vent_moyenne))

score_meteo_global = (score_temperature × 0.4) + 
                     (score_precipitation × 0.35) + 
                     (score_vent × 0.25)
```

### Score Final Combiné
```python
score_final = (score_hotel + score_meteo_global) / 2
```

## 🏆 Résultats Obtenus

### Top 5 Destinations Météo Optimale

| Rang | Ville | Score Météo | Température | Précipitations | Vent | Hôtels Disponibles |
|------|-------|-------------|-------------|-----------------|------|-------------------|
| 🥇 | **Grenoble** | **9.1/10** | 28.4°C | 0.7mm | 2.6km/h | 50 hôtels |
| 🥇 | **Paris** | **9.1/10** | 24.9°C | 0.0mm | 3.7km/h | 49 hôtels |
| 🥉 | **Annecy** | **8.8/10** | 24.9°C | 1.2mm | 3.1km/h | 50 hôtels |
| 4️⃣ | **Rouen** | **8.8/10** | 25.3°C | 0.0mm | 4.8km/h | 49 hôtels |
| 5️⃣ | **Lyon** | **8.4/10** | 26.3°C | 1.6mm | 4.4km/h | 48 hôtels |

### Statistiques Globales
- ✅ **246 hôtels** avec coordonnées valides
- ✅ **5 villes** avec correspondance météo/hôtels
- ✅ **Score moyen** : 8.8/10 pour la météo
- ✅ **Température moyenne** : 25.9°C
- ✅ **Précipitations moyennes** : 0.7mm
- ✅ **Vent moyen** : 3.7km/h

## 📈 Visualisations Créées

### 1. Carte des Villes à Météo Optimale
- **Marqueurs colorés** selon le score météorologique
- **Hover interactif** : température, précipitations, vent
- **Taille proportionnelle** au score

### 2. Carte des Hôtels Recommandés
- **246 hôtels** dans les 5 meilleures destinations
- **Groupement par ville** avec couleurs distinctes
- **Taille des marqueurs** proportionnelle au score hôtel
- **Informations détaillées** : scores combinés, météo, hôtel

## 🗂️ Structure du Projet

```
Project_KAYAK/
├── 📁 data/
│   ├── 📄 coordinates_df.csv
│   ├── 📄 hotels.csv (900 hôtels)
│   ├── 📄 previsions_meteo.csv (35 villes)
│   └── 📄 scrapped_hotels.json
├── 📄 booking_scrapping.py
├── 📄 kayak_project.ipynb
├── 📄 .gitignore
└── 📄 README.md
```

## ☁️ Infrastructure AWS

### AWS RDS PostgreSQL
```sql
-- Base de données : kayak-hotels-db
-- Instance : db.t3.micro
-- Région : eu-central-1
-- Tables : hotels, previsions_meteo
```

### AWS S3 Data Lake
```
s3://kayak-hotels-weather-data/
├── hotels.csv (603.5 KB)
└── previsions_meteo.csv (6.0 KB)
```

## 🔍 Requêtes SQL Principales

### Villes avec Météo Optimale
```sql
SELECT 
    m.city,
    (m.temperature_jour_1 + ... + m.temperature_jour_5)/5.0 as temp_moyenne,
    (m.precipitation_jour_1 + ... + m.precipitation_jour_5)/5.0 as precip_moyenne,
    (m.vitesse_vent_jour_1 + ... + m.vitesse_vent_jour_5)/5.0 as vent_moyenne
FROM previsions_meteo m
WHERE m.city IN (SELECT DISTINCT h.city FROM hotels h)
ORDER BY temp_moyenne DESC, precip_moyenne ASC, vent_moyenne ASC;
```

### Top Hôtels par Destination
```sql
SELECT h.hotel_name, h.score, h.city, m.temperature_moyenne
FROM hotels h
JOIN previsions_meteo m ON h.city = m.city
WHERE h.city IN ('Grenoble', 'Paris', 'Annecy', 'Rouen', 'Lyon')
ORDER BY m.score_meteo_global DESC, h.score DESC;
```

## 📊 Métriques de Performance

- **🎯 Précision** : 5/35 villes avec correspondance météo-hôtels (14%)
- **📈 Qualité des données** : 246/250 hôtels avec coordonnées valides (98.4%)
- **🚀 Performance** : Traitement de 900 hôtels et 35 destinations
- **💡 Intelligence** : Score multicritère pondéré (3 variables météo)

## 🚀 Utilisation

1. **Installation des dépendances**
```bash
pip install pandas plotly sqlalchemy psycopg2 numpy requests beautifulsoup4
```

2. **Configuration de la base de données**
```python
# Fichier .env
DB_HOST=your-rds-endpoint
DB_USER=your-username  
DB_PASSWORD=your-password
DB_NAME=kayak-hotels-db
```

3. **Exécution du pipeline**
```bash
python booking_scrapping.py  # Scraping des hôtels
jupyter notebook kayak_project.ipynb  # Analyse et visualisations
```

## 🔮 Améliorations Futures

- [ ] **Machine Learning** : Modèle prédictif de satisfaction client
- [ ] **API en temps réel** : Météo mise à jour quotidiennement
- [ ] **Plus de critères** : Prix, activités locales, transport
- [ ] **Interface web** : Dashboard interactif pour les utilisateurs
- [ ] **Notifications** : Alertes météo pour les destinations favorites

