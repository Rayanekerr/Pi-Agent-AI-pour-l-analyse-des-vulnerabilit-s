"""
PI² - Moteur d'Inférence Ollama
================================

Ce module gère la communication avec Ollama pour l'analyse
des scans de sécurité via des LLMs locaux.

Usage:
    python src/pipeline/inference.py
    python src/pipeline/inference.py --model mistral-small
    python src/pipeline/inference.py --file data/samples/nmap_sample.xml
"""

import ollama
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from pathlib import Path
import argparse
import sys

# Ajouter le chemin parent pour les imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.pipeline.prompts import SYSTEM_PROMPT, NMAP_ANALYSIS_PROMPT, NESSUS_ANALYSIS_PROMPT, GENERIC_ANALYSIS_PROMPT
from src.pipeline.dispatcher import Dispatcher, auto_select_model, TaskComplexity


# Console Rich pour un affichage stylé
console = Console()


class CyberAnalyzer:
    """
    Analyseur de vulnérabilités utilisant Ollama.
    
    Attributes:
        model: Nom du modèle Ollama à utiliser
        client: Client Ollama
    """
    
    # Modèles recommandés pour le projet
    SUPPORTED_MODELS = [
        "phi4",           # Microsoft Phi-4 (14B) - Recommandé
        "mistral-small",  # Mistral Small 3 (24B) - Plus puissant
        "qwen2.5-coder",  # Qwen 2.5 Coder - Spécialisé code
        "qwen2.5:7b",     # Qwen 2.5 7B - Léger
        "qwen2.5:1.5b",   # Qwen 2.5 1.5B - Ultra-léger
    ]
    
    def __init__(self, model: str = "phi4"):
        """
        Initialise l'analyseur avec le modèle spécifié.
        
        Args:
            model: Nom du modèle Ollama (défaut: phi4)
        """
        self.model = model
        self.client = ollama.Client()
        
    def check_model_available(self) -> bool:
        """Vérifie si le modèle est disponible localement."""
        try:
            models = self.client.list()
            # Debug: afficher la structure
            # console.print(f"[dim]Debug models: {models}[/dim]")
            
            # La nouvelle API retourne un objet ListResponse avec attribut 'models'
            model_list = getattr(models, 'models', []) if hasattr(models, 'models') else models.get('models', [])
            
            available = []
            for m in model_list:
                # Gérer objet Model avec attribut 'model'
                name = getattr(m, 'model', None) or (m.get('name', '') if isinstance(m, dict) else str(m))
                available.append(name.split(':')[0])
                available.append(name)
            
            return self.model in available or self.model.split(':')[0] in available or f"{self.model}:latest" in available
        except Exception as e:
            console.print(f"[red]Erreur connexion Ollama: {e}[/red]")
            return False
    
    def analyze(self, data: str, prompt_template: str = None) -> str:
        """
        Analyse les données avec le LLM.
        
        Args:
            data: Données à analyser (scan Nmap, Nessus, etc.)
            prompt_template: Template de prompt à utiliser
            
        Returns:
            Analyse générée par le LLM
        """
        # Utiliser le template par défaut si non spécifié
        if prompt_template is None:
            prompt_template = GENERIC_ANALYSIS_PROMPT
            
        # Construire le prompt utilisateur
        user_prompt = prompt_template.format(
            scan_data=data,
            data=data
        )
        
        console.print(f"\n[cyan]🤖 Analyse en cours avec {self.model}...[/cyan]\n")
        
        try:
            # Appel au modèle via Ollama
            response = self.client.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                options={
                    "temperature": 0.3,  # Réponses plus déterministes
                    "num_predict": 2048,  # Longueur max de réponse
                }
            )
            
            return response['message']['content']
            
        except Exception as e:
            return f"Erreur lors de l'analyse: {str(e)}"
    
    def analyze_nmap(self, scan_data: str) -> str:
        """Analyse spécifique pour les scans Nmap."""
        return self.analyze(scan_data, NMAP_ANALYSIS_PROMPT)
    
    def analyze_nessus(self, scan_data: str) -> str:
        """Analyse spécifique pour les rapports Nessus."""
        return self.analyze(scan_data, NESSUS_ANALYSIS_PROMPT)
    
    def analyze_file(self, file_path: Path) -> str:
        """
        Analyse un fichier de scan.
        
        Args:
            file_path: Chemin vers le fichier à analyser
            
        Returns:
            Analyse générée
        """
        if not file_path.exists():
            return f"Erreur: Fichier non trouvé: {file_path}"
            
        content = file_path.read_text(encoding='utf-8')
        
        # Détection du type de fichier
        if 'nmap' in file_path.name.lower() or '<nmaprun' in content:
            return self.analyze_nmap(content)
        elif 'nessus' in file_path.name.lower() or ('"vulnerabilities"' in content and '"cvss_score"' in content):
            return self.analyze_nessus(content)
        else:
            return self.analyze(content)


def demo_analysis():
    """Démo d'analyse avec un exemple de scan Nmap."""
    
    # Exemple de sortie Nmap (simulée)
    sample_nmap_output = """
Nmap scan report for 192.168.1.100
Host is up (0.0012s latency).

PORT      STATE SERVICE     VERSION
22/tcp    open  ssh         OpenSSH 7.4 (protocol 2.0)
80/tcp    open  http        Apache httpd 2.4.6 ((CentOS))
443/tcp   open  ssl/https   Apache httpd 2.4.6
3306/tcp  open  mysql       MySQL 5.5.60
8080/tcp  open  http-proxy  Apache Tomcat 8.0.36

OS: Linux 3.10 (CentOS 7)
MAC Address: 00:50:56:C0:00:08

Service detection performed. 
Nmap done: 1 IP address (1 host up) scanned in 12.34 seconds
    """
    
    return sample_nmap_output


def main():
    """Point d'entrée principal."""
    
    parser = argparse.ArgumentParser(
        description="PI² - Agent IA pour l'analyse de vulnérabilités"
    )
    parser.add_argument(
        "--model", "-m",
        default="phi4",
        help="Modèle Ollama à utiliser (défaut: phi4)"
    )
    parser.add_argument(
        "--file", "-f",
        type=Path,
        help="Fichier de scan à analyser"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Lancer une analyse de démonstration"
    )
    parser.add_argument(
        "--list-models",
        action="store_true",
        help="Lister les modèles recommandés"
    )
    
    args = parser.parse_args()
    
    # Afficher les modèles recommandés
    if args.list_models:
        console.print("\n[bold cyan]Modèles recommandés pour PI²:[/bold cyan]\n")
        for model in CyberAnalyzer.SUPPORTED_MODELS:
            console.print(f"  • {model}")
        console.print("\n[dim]Installer avec: ollama pull <model>[/dim]\n")
        return
    
    # Header
    console.print(Panel.fit(
        "[bold cyan]PI² - Agent IA Cyber[/bold cyan]\n"
        "[dim]Analyse de Vulnérabilités avec LLM Local[/dim]",
        border_style="cyan"
    ))
    
    # Initialiser l'analyseur
    analyzer = CyberAnalyzer(model=args.model)
    
    # Vérifier la disponibilité du modèle
    if not analyzer.check_model_available():
        console.print(f"\n[yellow]⚠️  Modèle '{args.model}' non trouvé localement.[/yellow]")
        console.print(f"[dim]Installer avec: ollama pull {args.model}[/dim]\n")
        
        # Proposer la démo quand même avec un message
        console.print("[cyan]Vérifiez qu'Ollama est lancé (ollama serve) et que le modèle est installé.[/cyan]\n")
        return
    
    console.print(f"\n[green]✓ Modèle '{args.model}' disponible[/green]\n")
    
    # Lancer l'analyse
    if args.file:
        # Analyse d'un fichier
        console.print(f"[cyan]📄 Analyse du fichier: {args.file}[/cyan]")
        result = analyzer.analyze_file(args.file)
    elif args.demo or True:  # Par défaut, lancer la démo
        # Mode démonstration
        console.print("[cyan]🎮 Mode démonstration - Analyse d'un scan Nmap exemple[/cyan]")
        sample_data = demo_analysis()
        
        console.print("\n[bold]Données d'entrée:[/bold]")
        console.print(Panel(sample_data, title="Scan Nmap", border_style="dim"))
        
        result = analyzer.analyze_nmap(sample_data)
    
    # Afficher le résultat
    console.print("\n[bold green]📊 Rapport d'Analyse:[/bold green]\n")
    console.print(Panel(
        Markdown(result),
        title="Analyse IA",
        border_style="green"
    ))
    
    # Disclaimer
    console.print("\n" + "─" * 60)
    console.print("[yellow]⚠️  DISCLAIMER: Cette analyse est une aide à la décision.[/yellow]")
    console.print("[yellow]   La validation par un expert humain est requise.[/yellow]")
    console.print("─" * 60 + "\n")


if __name__ == "__main__":
    main()
