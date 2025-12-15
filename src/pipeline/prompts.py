"""
PI² - Templates de Prompts pour l'Analyse de Vulnérabilités
============================================================

Ce module contient les prompts système et utilisateur pour guider
le LLM dans l'analyse des scans de sécurité.
"""

# Prompt système définissant le rôle de l'IA
SYSTEM_PROMPT = """Tu es un expert en cybersécurité spécialisé dans l'analyse de vulnérabilités.
Tu analyses les résultats de scans de sécurité (Nmap, Nessus, OpenVAS) et tu fournis :

1. Une synthèse claire des vulnérabilités détectées
2. Une évaluation du niveau de risque (Critique/Élevé/Moyen/Faible)
3. Des recommandations de remédiation concrètes
4. Les références CVE et MITRE ATT&CK pertinentes si disponibles

Tu réponds toujours en français et de manière structurée.
Tu précises toujours que ton analyse doit être validée par un expert humain."""

# Template pour l'analyse de scan Nmap
NMAP_ANALYSIS_PROMPT = """Analyse le résultat de scan Nmap suivant et fournis un rapport de sécurité :

```
{scan_data}
```

Structure ton analyse ainsi :
## 🎯 Synthèse
[Résumé en 2-3 phrases]

## 🔍 Services Détectés
[Liste des ports/services avec leur niveau de risque]

## ⚠️ Vulnérabilités Potentielles
[Vulnérabilités identifiées basées sur les versions des services]

## 🛡️ Recommandations
[Actions concrètes à mettre en place]

## 📊 Score de Risque Global
[Critique/Élevé/Moyen/Faible avec justification]
"""

# Template pour l'analyse de scan Nessus
NESSUS_ANALYSIS_PROMPT = """Analyse le rapport de vulnérabilités Nessus suivant :

```json
{scan_data}
```

Fournis une analyse structurée avec :
## 🎯 Synthèse Exécutive
[Résumé pour décideurs]

## 🔴 Vulnérabilités Critiques
[Détail des CVE critiques avec impact]

## 🟠 Vulnérabilités Importantes  
[Vulnérabilités à traiter rapidement]

## 🛡️ Plan de Remédiation Priorisé
[Actions ordonnées par urgence]

## 📋 Références MITRE ATT&CK
[Techniques d'attaque associées si pertinent]
"""

# Template générique pour analyse libre
GENERIC_ANALYSIS_PROMPT = """En tant qu'expert cybersécurité, analyse les données suivantes :

```
{data}
```

Fournis ton analyse experte avec les vulnérabilités identifiées et tes recommandations.
"""
