# Makefile pour le projet de bin packing 3D
# Simplifie l'exécution des commandes courantes

.PHONY: help install test generate benchmark clean cp milp validate

# Couleurs pour l'affichage
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
NC := \033[0m # No Color

help: ## Affiche cette aide
	@echo "$(BLUE)Projet RPC - Bin Packing 3D$(NC)"
	@echo ""
	@echo "$(GREEN)Commandes disponibles:$(NC)"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'

install: ## Installe les dépendances
	@echo "$(BLUE)Installation des dépendances...$(NC)"
	pip install -r requirements.txt
	@echo "$(GREEN)✓ Installation terminée$(NC)"

test-sample: ## Teste avec l'exemple fourni (input.sample)
	@echo "$(BLUE)Test avec input.sample (CP)...$(NC)"
	python main.py --solver cp --input tests/samples/input.sample --verbose

cp: ## Résout avec CP (usage: make cp [input.txt])
	@echo "$(BLUE)Résolution avec CP...$(NC)"
	@ARGS="$(filter-out $@,$(MAKECMDGOALS))"; \
	if [ -z "$$ARGS" ]; then \
		python main.py --solver cp; \
	else \
		python main.py --solver cp --input $$ARGS; \
	fi

adhoc: ## Résout avec l'approche ad-hoc (usage: make adhoc [input.txt])
	@echo "$(BLUE)Résolution avec approche ad-hoc...$(NC)"
	@ARGS="$(filter-out $@,$(MAKECMDGOALS))"; \
	if [ -z "$$ARGS" ]; then \
		python main.py --solver adhoc; \
	else \
		python main.py --solver adhoc --input $$ARGS; \
	fi

generate: ## Génère la suite de tests complète
	@echo "$(BLUE)Génération des jeux de tests...$(NC)"
	python src/generate_tests.py --output-dir tests/instances --num-tests 5 --scaling
	@echo "$(GREEN)✓ Tests générés dans tests/instances/$(NC)"

benchmark: ## Lance le benchmark complet (temps: ~30min)
	@echo "$(BLUE)Lancement du benchmark...$(NC)"
	@echo "$(YELLOW)⚠ Cela peut prendre du temps...$(NC)"
	python src/benchmark.py --test-dir tests/instances --time-limit 60
	@echo "$(GREEN)✓ Résultats dans benchmarks/results/$(NC)"

benchmark-quick: ## Lance un benchmark rapide (seulement bronze)
	@echo "$(BLUE)Lancement du benchmark rapide (Bronze uniquement)...$(NC)"
	python src/benchmark.py --test-dir tests/instances --time-limit 30 \
		--tests tests/instances/bronze_*.txt
	@echo "$(GREEN)✓ Résultats dans benchmarks/results/$(NC)"

validate: ## Valide une solution (usage: make validate INPUT=test.txt OUTPUT=output.txt)
	@if [ -z "$(INPUT)" ] || [ -z "$(OUTPUT)" ]; then \
		echo "$(YELLOW)Usage: make validate INPUT=test.txt OUTPUT=output.txt$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)Validation de la solution...$(NC)"
	python src/validate_solution.py $(INPUT) $(OUTPUT)

visualize: ## Visualise une solution (usage: make visualize output.txt)
	@ARGS="$(filter-out $@,$(MAKECMDGOALS))"; \
	if [ -z "$$ARGS" ]; then \
		echo "$(YELLOW)Usage: make visualize output.txt$(NC)"; \
		exit 1; \
	fi; \
	echo "$(BLUE)Visualisation de la solution...$(NC)"; \
	python src/visualize.py $$ARGS

clean: ## Nettoie les fichiers générés
	@echo "$(BLUE)Nettoyage...$(NC)"
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name ".DS_Store" -delete
	@echo "$(GREEN)✓ Nettoyage terminé$(NC)"

clean-tests: ## Supprime tous les tests générés
	@echo "$(YELLOW)⚠ Suppression des tests générés...$(NC)"
	rm -rf tests/instances/*.txt
	rm -rf tests/scaling/*.txt
	@echo "$(GREEN)✓ Tests supprimés$(NC)"

clean-benchmarks: ## Supprime tous les résultats de benchmark
	@echo "$(YELLOW)⚠ Suppression des résultats de benchmark...$(NC)"
	rm -rf benchmarks/results/*
	@echo "$(GREEN)✓ Résultats supprimés$(NC)"

clean-all: clean clean-tests clean-benchmarks ## Nettoie tout

# Exemples d'utilisation avec l'exemple fourni
demo: ## Démonstration complète du projet
	@echo "$(BLUE)═══════════════════════════════════════$(NC)"
	@echo "$(BLUE)   DÉMONSTRATION DU PROJET RPC$(NC)"
	@echo "$(BLUE)═══════════════════════════════════════$(NC)"
	@echo ""
	@echo "$(GREEN)1. Test avec CP (solveur générique)$(NC)"
	python main.py --solver cp --input tests/samples/input.sample --verbose
	@echo ""
	@echo "$(GREEN)2. Test avec approche ad-hoc (heuristiques + recherche locale)$(NC)"
	python main.py --solver adhoc --input tests/samples/input.sample --verbose
	@echo ""
	@echo "$(GREEN)3. Génération de solution pour visualisation$(NC)"
	python main.py --solver cp --input tests/samples/input.sample > tests/outputs/demo_output.txt
	@echo "$(YELLOW)Visualisation (ouvre dans le navigateur)...$(NC)"
	python src/visualize.py tests/outputs/demo_output.txt
	@echo ""
	@echo "$(BLUE)═══════════════════════════════════════$(NC)"
	@echo "$(GREEN)✓ Démonstration terminée!$(NC)"

# Tests unitaires (si implémentés)
unittest: ## Lance les tests unitaires
	@echo "$(BLUE)Lancement des tests unitaires...$(NC)"
	python -m pytest tests/ -v

# Documentation
docs: ## Affiche la documentation
	@echo "$(BLUE)Documentation disponible:$(NC)"
	@echo "  - docs/modelisation.md        : Modélisation mathématique"
	@echo "  - docs/techniques_theoriques.md : Bases théoriques"
	@echo "  - docs/README_PROJET.md       : README complet"

# Statistiques du projet
stats: ## Affiche les statistiques du projet
	@echo "$(BLUE)Statistiques du projet:$(NC)"
	@echo "  Lignes de code Python:"
	@find src/ main.py -name "*.py" -type f -exec wc -l {} + | tail -1
	@echo "  Nombre de fichiers Python:"
	@find src/ main.py -name "*.py" -type f | wc -l
	@echo "  Fichiers de documentation:"
	@find docs/ -name "*.md" -type f | wc -l
	@if [ -d "tests/instances" ]; then \
		echo "  Tests générés:"; \
		find tests/instances -name "*.txt" -type f | wc -l; \
	fi
	@if [ -d "benchmarks/results" ]; then \
		echo "  Résultats de benchmark:"; \
		find benchmarks/results -name "*.json" -type f | wc -l; \
	fi

# Catch-all target to allow arguments (e.g. make cp input.txt)
%:
	@:

.DEFAULT_GOAL := help
