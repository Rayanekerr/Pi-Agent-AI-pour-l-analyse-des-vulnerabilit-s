# PI² - Agent IA Génératif pour l'Analyse de Vulnérabilités

## 🎯 Description du Projet

Agent d'Intelligence Artificielle local pour l'analyse automatisée de vulnérabilités cybersécurité. 
Le système analyse les outputs d'outils de scan (Nmap, Nessus, OpenVAS) et génère des rapports 
d'analyse avec recommandations de remédiation.

## 👥 Équipe

| Pôle | Membres | Responsabilités |
|------|---------|-----------------|
| IA | Rayane (SM), Alexandre | Architecture modèles, benchmarks |
| Cyber | Sacha, Romain | Inputs métier, datasets, MITRE ATT&CK |
| Dev | Vekariya, Aymen | Pipeline technique, intégration |

## 🏗️ Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Outils Scan    │     │   Pipeline IA    │     │    Rapport      │
│  - Nmap         │ ──► │   - Parsing      │ ──► │  - Analyse      │
│  - Nessus       │     │   - Inférence    │     │  - Remédiation  │
│  - OpenVAS      │     │   - Post-traite  │     │  - Scoring      │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                               │
                               ▼
                        ┌──────────────────┐
                        │   LLM Local      │
                        │   (Ollama)       │
                        │   - Phi-4        │
                        │   - Mistral      │
                        │   - Qwen         │
                        └──────────────────┘
```

## 🛠️ Stack Technique

- **Runtime IA** : Ollama (modèles GGUF quantisés 4-bit)
- **Modèles** : Phi-4 (14B), Mistral Small 3 (24B), Qwen 2.5 Coder
- **Backend** : Python 3.11+
- **Parsing** : python-nmap, defusedxml

## 📋 Prérequis

### Matériel recommandé
- GPU : NVIDIA RTX série 30/40/50 (8+ Go VRAM)
- RAM : 16 Go minimum (32 Go recommandé)
- Stockage : 50 Go SSD pour les modèles

### Logiciels
- [Ollama](https://ollama.ai/) installé et fonctionnel
- Python 3.11+
- Git

## 🚀 Installation

### 1. Cloner le dépôt
```bash
git clone <url-repo>
cd pi2-cyber-ia
```

### 2. Installer Ollama et télécharger un modèle
```bash
# Télécharger Phi-4 (recommandé pour commencer)
ollama pull phi4

# Ou Mistral pour plus de puissance
ollama pull mistral-small
```

### 3. Créer l'environnement Python
```bash
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 4. Lancer le pipeline de test
```bash
python src/pipeline/inference.py
```

## 📁 Structure du Projet

```
pi2-cyber-ia/
├── README.md                 # Ce fichier
├── requirements.txt          # Dépendances Python
├── src/
│   ├── pipeline/
│   │   ├── __init__.py
│   │   ├── inference.py      # Moteur d'inférence Ollama
│   │   ├── parser.py         # Parseurs Nmap/Nessus
│   │   └── prompts.py        # Templates de prompts
│   └── utils/
│       └── __init__.py
├── data/
│   └── samples/              # Exemples de scans pour tests
│       ├── nmap_sample.xml
│       └── nessus_sample.json
├── models/                   # Config modèles (optionnel)
├── outputs/                  # Rapports générés
└── docs/
    └── architecture.md       # Documentation technique
```

## ⚠️ Disclaimer

**AVERTISSEMENT** : Cet outil d'IA est une **aide à la décision**. Les analyses 
et recommandations générées doivent être validées par un expert humain avant 
toute action. La responsabilité finale incombe à l'opérateur.

Principe **Human-in-the-Loop** : Toute décision critique doit être approuvée 
par un analyste cybersécurité qualifié.

## 📄 Licence

Projet académique - ESIEE Paris A5 2024-2025
