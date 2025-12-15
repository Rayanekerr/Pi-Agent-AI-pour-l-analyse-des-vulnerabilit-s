"""
PI² - Dispatcher (AI Router)
==============================

Module de routage intelligent pour sélectionner le modèle optimal
selon le type de tâche, la complexité et les contraintes de sécurité.

Architecture :
    Requête Utilisateur
           ↓
    Analyse (Coût, Complexité, Sécurité)
           ↓
    Sélection (LLM / SLM / Local)
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class TaskComplexity(Enum):
    """Niveau de complexité de la tâche"""
    SIMPLE = "simple"       # Parsing, extraction basique
    MEDIUM = "medium"       # Analyse standard
    COMPLEX = "complex"     # Analyse approfondie, corrélation


class SecurityLevel(Enum):
    """Niveau de sensibilité des données"""
    PUBLIC = "public"           # Données non sensibles
    INTERNAL = "internal"       # Données internes
    CONFIDENTIAL = "confidential"  # Données sensibles → Local obligatoire


@dataclass
class ModelConfig:
    """Configuration d'un modèle"""
    name: str
    size: str           # Taille du modèle
    vram_required: int  # Go de VRAM nécessaires
    speed: str          # fast / medium / slow
    strength: str       # Spécialité du modèle
    quantized: bool     # Si le modèle est quantisé (INT4/INT8)


# Catalogue des modèles disponibles (format Ollama)
# Modèles présélectionnés pour le projet PI²
AVAILABLE_MODELS = {
    # 1. Phi-4 (Microsoft) - Recommandé pour commencer
    "phi4": ModelConfig(
        name="phi4",
        size="14B",
        vram_required=10,  # ~9.5 Go VRAM
        speed="medium",
        strength="Raisonnement, analyse cyber, bon compromis",
        quantized=True  # GGUF Q4
    ),
    
    # 2. Mistral Small 3 (Mistral AI) - Plus puissant
    "mistral-small": ModelConfig(
        name="mistral-small",
        size="24B",
        vram_required=16,  # ~16 Go VRAM
        speed="slow",
        strength="Analyse approfondie, corrélation CVE complexe",
        quantized=True
    ),
    
    # 3. Qwen 2.5 Coder 32B Instruct - Spécialisé code
    "qwen2.5-coder:32b": ModelConfig(
        name="qwen2.5-coder:32b",
        size="30.5B/3.3B actifs",
        vram_required=22,  # ~20-22 Go VRAM
        speed="slow",
        strength="Analyse de code, scripts, MoE architecture",
        quantized=True
    ),
    
    # 4. GPT-OSS 20B - Alternative open-weight
    "gpt-oss:20b": ModelConfig(
        name="gpt-oss:20b",
        size="20B/3.6B actifs",
        vram_required=16,  # ~16 Go VRAM
        speed="medium",
        strength="Polyvalent, bonne performance générale, MoE",
        quantized=True
    ),
    
    # Modèles légers pour tâches simples (fallback)
    "qwen2.5:7b": ModelConfig(
        name="qwen2.5:7b",
        size="7B",
        vram_required=5,
        speed="fast",
        strength="Tâches simples, parsing, extraction",
        quantized=True
    ),
}

# Modèle par défaut si aucun n'est disponible
DEFAULT_MODEL = "phi4"


class Dispatcher:
    """
    AI Router - Sélection automatique du modèle optimal.
    
    Critères d'aiguillage :
    - Sécurité : Donnée sensible = Modèle Local obligatoire
    - Complexité : Tâche simple (SLM) vs Analyse profonde (LLM)
    - Coût/Vitesse : Optimiser la consommation de tokens
    """
    
    def __init__(self, available_vram: int = 8, installed_models: list = None):
        """
        Args:
            available_vram: VRAM disponible en Go
            installed_models: Liste des modèles installés via Ollama
        """
        self.available_vram = available_vram
        self.installed_models = installed_models or [DEFAULT_MODEL]
        
    def analyze_task(self, task_type: str, data_size: int = 0) -> TaskComplexity:
        """
        Analyse la complexité de la tâche.
        
        Args:
            task_type: Type de tâche (nmap, nessus, log, correlation)
            data_size: Taille des données en Ko
        """
        # Tâches simples
        if task_type in ["parse", "extract", "format"]:
            return TaskComplexity.SIMPLE
            
        # Tâches moyennes
        if task_type in ["nmap", "nessus", "log_analysis"]:
            if data_size < 100:  # Petit scan
                return TaskComplexity.MEDIUM
            return TaskComplexity.COMPLEX
            
        # Tâches complexes
        if task_type in ["correlation", "threat_hunting", "incident_response"]:
            return TaskComplexity.COMPLEX
            
        return TaskComplexity.MEDIUM
    
    def select_model(
        self,
        task_type: str = "nmap",
        complexity: TaskComplexity = None,
        security_level: SecurityLevel = SecurityLevel.CONFIDENTIAL,
        prefer_speed: bool = False,
        data_size: int = 0
    ) -> str:
        """
        Sélectionne le modèle optimal selon les critères.
        
        Args:
            task_type: Type de tâche
            complexity: Complexité (auto-détectée si None)
            security_level: Niveau de sensibilité des données
            prefer_speed: Privilégier la vitesse sur la qualité
            data_size: Taille des données
            
        Returns:
            Nom du modèle Ollama à utiliser
        """
        # Auto-détection de la complexité si non spécifiée
        if complexity is None:
            complexity = self.analyze_task(task_type, data_size)
        
        # Sécurité : Toujours local pour données sensibles
        # (Dans notre cas, tout est local avec Ollama, donc OK)
        
        # Sélection selon complexité
        if complexity == TaskComplexity.SIMPLE:
            # Tâches simples : modèle léger ou Phi-4
            candidates = ["qwen2.5:7b", "phi4"]
        elif complexity == TaskComplexity.MEDIUM:
            # Tâches moyennes : Phi-4 ou GPT-OSS
            candidates = ["phi4", "gpt-oss:20b", "mistral-small"]
        else:  # COMPLEX
            # Tâches complexes : Mistral ou Qwen Coder pour code
            candidates = ["mistral-small", "qwen2.5-coder:32b", "gpt-oss:20b", "phi4"]
        
        # Si on privilégie la vitesse, inverser l'ordre (petits modèles d'abord)
        if prefer_speed:
            candidates = sorted(
                candidates,
                key=lambda m: AVAILABLE_MODELS.get(m, ModelConfig("", "", 99, "", "", False)).vram_required
            )
        
        # Filtrer par modèles installés et VRAM disponible
        for model_name in candidates:
            if model_name in self.installed_models:
                model = AVAILABLE_MODELS.get(model_name)
                if model and model.vram_required <= self.available_vram:
                    return model_name
        
        # Fallback sur le modèle par défaut
        if DEFAULT_MODEL in self.installed_models:
            return DEFAULT_MODEL
            
        # Dernier recours : premier modèle installé
        return self.installed_models[0] if self.installed_models else DEFAULT_MODEL
    
    def get_model_info(self, model_name: str) -> Optional[ModelConfig]:
        """Retourne les informations d'un modèle."""
        return AVAILABLE_MODELS.get(model_name)
    
    def explain_selection(
        self,
        task_type: str,
        selected_model: str,
        complexity: TaskComplexity
    ) -> str:
        """
        Explique pourquoi ce modèle a été sélectionné.
        """
        model = AVAILABLE_MODELS.get(selected_model)
        if not model:
            return f"Modèle {selected_model} sélectionné (configuration personnalisée)"
            
        return (
            f"🎯 Modèle sélectionné : {model.name}\n"
            f"   • Taille : {model.size} paramètres\n"
            f"   • VRAM : {model.vram_required} Go\n"
            f"   • Vitesse : {model.speed}\n"
            f"   • Spécialité : {model.strength}\n"
            f"   • Quantisé : {'Oui (GGUF)' if model.quantized else 'Non'}\n"
            f"\n"
            f"📋 Raison : Tâche '{task_type}' de complexité {complexity.value}"
        )


# Fonction utilitaire pour usage simple
def auto_select_model(task_type: str = "nmap", installed_models: list = None) -> str:
    """
    Sélection automatique simplifiée.
    
    Usage:
        model = auto_select_model("nmap")
        model = auto_select_model("correlation", ["phi4", "mistral-small"])
    """
    dispatcher = Dispatcher(installed_models=installed_models or ["phi4"])
    return dispatcher.select_model(task_type=task_type)


if __name__ == "__main__":
    # Demo du dispatcher
    from rich.console import Console
    from rich.table import Table
    
    console = Console()
    
    console.print("\n[bold cyan]🎯 PI² - Dispatcher (AI Router)[/bold cyan]\n")
    
    # Simuler les modèles installés
    installed = ["phi4", "qwen2.5:7b"]
    dispatcher = Dispatcher(available_vram=12, installed_models=installed)
    
    console.print(f"[dim]Modèles installés : {installed}[/dim]")
    console.print(f"[dim]VRAM disponible : 12 Go[/dim]\n")
    
    # Table de démonstration
    table = Table(title="Sélection automatique par type de tâche")
    table.add_column("Type de tâche", style="cyan")
    table.add_column("Complexité", style="yellow")
    table.add_column("Modèle sélectionné", style="green")
    
    test_tasks = [
        ("parse", "Extraction simple"),
        ("nmap", "Scan réseau"),
        ("nessus", "Rapport vulnérabilités"),
        ("correlation", "Corrélation CVE/MITRE"),
    ]
    
    for task, desc in test_tasks:
        complexity = dispatcher.analyze_task(task)
        model = dispatcher.select_model(task_type=task)
        table.add_row(f"{task} ({desc})", complexity.value, model)
    
    console.print(table)
    
    # Explication détaillée
    console.print("\n[bold]Exemple d'explication :[/bold]")
    model = dispatcher.select_model(task_type="nessus")
    complexity = dispatcher.analyze_task("nessus")
    console.print(dispatcher.explain_selection("nessus", model, complexity))
