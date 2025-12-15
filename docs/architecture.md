# Architecture Technique - PI² Agent IA Cyber

## 1. Vue d'Ensemble

```
┌─────────────────────────────────────────────────────────────────┐
│                        PI² - Architecture                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │   Sources    │    │   Pipeline   │    │   Outputs    │      │
│  │              │    │              │    │              │      │
│  │  • Nmap      │───►│  • Parser    │───►│  • Rapport   │      │
│  │  • Nessus    │    │  • Prompt    │    │  • JSON      │      │
│  │  • OpenVAS   │    │  • Inférence │    │  • Dashboard │      │
│  │              │    │              │    │              │      │
│  └──────────────┘    └──────┬───────┘    └──────────────┘      │
│                             │                                    │
│                             ▼                                    │
│                    ┌──────────────┐                             │
│                    │   Ollama     │                             │
│                    │   (Local)    │                             │
│                    │              │                             │
│                    │  • Phi-4     │                             │
│                    │  • Mistral   │                             │
│                    │  • Qwen      │                             │
│                    └──────────────┘                             │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## 2. Composants Principaux

### 2.1 Couche d'Entrée (Input Layer)

| Composant | Format | Description |
|-----------|--------|-------------|
| Nmap | XML | Scans de ports et services |
| Nessus | JSON/XML | Rapports de vulnérabilités |
| OpenVAS | XML | Scans de vulnérabilités open-source |
| Logs | TXT/JSON | Logs système/applicatifs |

### 2.2 Pipeline de Traitement

```python
# Flux de données simplifié
Input (XML/JSON) 
    → Parser (Extraction données structurées)
    → Prompt Builder (Construction du contexte)
    → LLM Inference (Ollama)
    → Post-Processing (Formatage)
    → Output (Rapport MD/JSON)
```

### 2.3 Moteur d'Inférence (Ollama)

**Configuration matérielle cible :**
- GPU : NVIDIA RTX (8+ Go VRAM)
- RAM : 16-48 Go
- Format modèles : GGUF (quantisation 4-bit)

**Modèles supportés :**

| Modèle | Paramètres | VRAM | Usage |
|--------|------------|------|-------|
| Phi-4 | 14B | ~8 Go | Analyse générale |
| Mistral Small | 24B | ~14 Go | Analyse complexe |
| Qwen 2.5 Coder | 7B | ~4 Go | Analyse de code |
| Qwen 2.5 | 1.5B | ~1 Go | Tâches simples |

## 3. Flow de Données Détaillé

```
┌─────────────────────────────────────────────────────────────┐
│                      FLOW DE DONNÉES                         │
└─────────────────────────────────────────────────────────────┘

1. ACQUISITION
   ┌─────────┐
   │ Scanner │ ──► Fichier XML/JSON
   └─────────┘

2. PARSING
   ┌─────────────────────────────────────────────┐
   │ Parser                                       │
   │ • Extraction des ports/services              │
   │ • Identification des CVE                     │
   │ • Structuration en format unifié             │
   └─────────────────────────────────────────────┘

3. CONSTRUCTION DU PROMPT
   ┌─────────────────────────────────────────────┐
   │ Prompt Builder                               │
   │ • System prompt (rôle expert cyber)          │
   │ • Contexte (données du scan)                 │
   │ • Instructions (format de sortie attendu)    │
   └─────────────────────────────────────────────┘

4. INFÉRENCE
   ┌─────────────────────────────────────────────┐
   │ Ollama API                                   │
   │ • Chargement du modèle en VRAM               │
   │ • Génération token par token                 │
   │ • Paramètres : temp=0.3, max_tokens=2048     │
   └─────────────────────────────────────────────┘

5. POST-TRAITEMENT
   ┌─────────────────────────────────────────────┐
   │ Output Processor                             │
   │ • Parsing de la réponse IA                   │
   │ • Validation du format                       │
   │ • Ajout du disclaimer                        │
   └─────────────────────────────────────────────┘

6. SORTIE
   ┌─────────┐
   │ Rapport │ ──► Markdown / JSON / PDF
   └─────────┘
```

## 4. API Ollama

### Endpoint principal
```python
import ollama

response = ollama.chat(
    model="phi4",
    messages=[
        {"role": "system", "content": "Tu es un expert cyber..."},
        {"role": "user", "content": "Analyse ce scan: ..."}
    ],
    options={
        "temperature": 0.3,    # Réponses déterministes
        "num_predict": 2048,   # Tokens max
        "num_ctx": 4096,       # Taille du contexte
    }
)
```

### Gestion des modèles
```bash
# Lister les modèles
ollama list

# Télécharger un modèle
ollama pull phi4

# Informations sur un modèle
ollama show phi4

# Supprimer un modèle
ollama rm phi4
```

## 5. Sécurité et Contraintes

### 5.1 Principes de Sécurité

1. **Exécution 100% locale** : Aucune donnée ne quitte la machine
2. **Pas d'API externe** : Pas de dépendance cloud
3. **Human-in-the-Loop** : Validation humaine obligatoire

### 5.2 Limitations Connues

| Limitation | Impact | Mitigation |
|------------|--------|------------|
| Hallucinations IA | Fausses vulnérabilités | Validation humaine |
| Contexte limité | Scans volumineux tronqués | Chunking intelligent |
| Latence | ~10-30s par analyse | Acceptable pour le cas d'usage |

## 6. Évolutions Futures (Roadmap)

### Sprint 3-4
- [ ] Parser Nmap complet (XML → JSON structuré)
- [ ] Parser Nessus (.nessus → JSON)
- [ ] Interface CLI avancée

### Sprint 5-6
- [ ] Interface Web (Streamlit/Gradio)
- [ ] Historique des analyses
- [ ] Export PDF

### Post-MVP
- [ ] RAG avec base MITRE ATT&CK
- [ ] Multi-modèles (routing intelligent)
- [ ] Intégration SIEM

## 7. Références

- [Ollama Documentation](https://ollama.ai/docs)
- [MITRE ATT&CK Framework](https://attack.mitre.org/)
- [Nmap XML Output](https://nmap.org/book/output-formats-xml-output.html)
- [Nessus File Format](https://docs.tenable.com/)
