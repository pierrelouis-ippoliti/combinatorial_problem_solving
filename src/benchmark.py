"""
Système de benchmarking pour comparer CP-SAT (générique) vs Ad-hoc.
Mesure les performances sur différentes métriques et génère des rapports.
"""

import os
import sys
import json
import time
import subprocess
from typing import List, Dict
import argparse
from datetime import datetime
import statistics


class BenchmarkRunner:
    """Exécute et compare les performances CP-SAT vs Ad-hoc"""
    
    def __init__(self, test_dir: str, output_dir: str, time_limit: int = 60):
        self.test_dir = test_dir
        self.output_dir = output_dir
        self.time_limit = time_limit
        self.results = []
        
        os.makedirs(output_dir, exist_ok=True)
    
    def run_solver(self, solver: str, test_file: str) -> Dict:
        """
        Exécute un solveur sur un fichier de test
        
        Args:
            solver: 'cp' ou 'adhoc'
            test_file: Chemin vers le fichier de test
            
        Returns:
            Dictionnaire avec les résultats
        """
        start_time = time.time()
        
        try:
            result = subprocess.run(
                ['python', 'main.py', '--solver', solver, '--input', test_file],
                capture_output=True,
                text=True,
                timeout=self.time_limit + 10
            )
            
            elapsed = time.time() - start_time
            
            # Parser la sortie
            output_lines = result.stdout.strip().split('\n')
            
            if not output_lines:
                return {
                    'status': 'ERROR',
                    'time': elapsed,
                    'vehicles': None,
                    'error': 'Pas de sortie'
                }
            
            status = output_lines[0].strip()
            
            if status == 'SAT':
                # Compter les véhicules
                vehicles = set()
                for line in output_lines[1:]:
                    if line.strip():
                        parts = line.strip().split()
                        if len(parts) >= 7:
                            vehicles.add(int(parts[0]))
                
                return {
                    'status': 'SAT',
                    'time': elapsed,
                    'vehicles': len(vehicles) if vehicles else 0,
                    'error': None
                }
            else:
                return {
                    'status': 'UNSAT',
                    'time': elapsed,
                    'vehicles': None,
                    'error': None
                }
                
        except subprocess.TimeoutExpired:
            return {
                'status': 'TIMEOUT',
                'time': self.time_limit,
                'vehicles': None,
                'error': 'Timeout'
            }
        except Exception as e:
            return {
                'status': 'ERROR',
                'time': time.time() - start_time,
                'vehicles': None,
                'error': str(e)
            }
    
    def compute_lower_bound(self, test_file: str) -> int:
        """Calcule une borne inférieure basée sur le volume"""
        with open(test_file, 'r') as f:
            lines = f.readlines()
            
        # Dimensions du véhicule
        L, W, H = map(int, lines[0].strip().split())
        vehicle_volume = L * W * H
        
        # Articles
        M = int(lines[1].strip())
        total_volume = 0
        
        for i in range(M):
            l, w, h, _ = map(int, lines[2 + i].strip().split())
            total_volume += l * w * h
        
        # Borne inférieure
        return (total_volume + vehicle_volume - 1) // vehicle_volume
    
    def run_benchmark(self, test_files: List[str]):
        """Exécute le benchmark sur une liste de fichiers"""
        print("\n" + "="*60)
        print("BENCHMARK : CP-SAT (Générique) vs Ad-hoc")
        print("="*60 + "\n")
        
        for i, test_file in enumerate(test_files, 1):
            test_name = os.path.basename(test_file)
            print(f"[{i}/{len(test_files)}] {test_name}")
            
            # Calculer la borne inférieure
            lower_bound = self.compute_lower_bound(test_file)
            print(f"  Borne inférieure: {lower_bound} véhicules")
            
            # Exécuter CP-SAT
            print(f"  CP-SAT...", end='', flush=True)
            cp_result = self.run_solver('cp', test_file)
            print(f" {cp_result['status']} en {cp_result['time']:.2f}s", end='')
            if cp_result['vehicles'] is not None:
                print(f" ({cp_result['vehicles']} véhicules)")
            else:
                print()
            
            # Exécuter Ad-hoc
            print(f"  Ad-hoc...", end='', flush=True)
            adhoc_result = self.run_solver('adhoc', test_file)
            print(f" {adhoc_result['status']} en {adhoc_result['time']:.2f}s", end='')
            if adhoc_result['vehicles'] is not None:
                print(f" ({adhoc_result['vehicles']} véhicules)")
            else:
                print()
            
            # Stocker les résultats
            self.results.append({
                'test_name': test_name,
                'test_file': test_file,
                'lower_bound': lower_bound,
                'cp': cp_result,
                'adhoc': adhoc_result
            })
            
            print()
    
    def generate_report(self):
        """Génère un rapport détaillé des résultats"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Rapport JSON
        json_file = os.path.join(self.output_dir, f"benchmark_{timestamp}.json")
        with open(json_file, 'w') as f:
            json.dump({
                'timestamp': timestamp,
                'time_limit': self.time_limit,
                'num_tests': len(self.results),
                'results': self.results
            }, f, indent=2)
        
        # Rapport texte
        txt_file = os.path.join(self.output_dir, f"benchmark_{timestamp}.txt")
        with open(txt_file, 'w') as f:
            f.write("="*80 + "\n")
            f.write("RAPPORT DE BENCHMARK : CP-SAT vs Ad-hoc\n")
            f.write("="*80 + "\n\n")
            f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Nombre de tests: {len(self.results)}\n")
            f.write(f"Limite de temps: {self.time_limit}s\n\n")
            
            # Statistiques globales
            cp_times = []
            adhoc_times = []
            cp_successes = 0
            adhoc_successes = 0
            cp_vehicles = []
            adhoc_vehicles = []
            
            for result in self.results:
                # CP-SAT
                if result['cp']['status'] == 'SAT':
                    cp_successes += 1
                    cp_times.append(result['cp']['time'])
                    if result['cp']['vehicles'] is not None:
                        cp_vehicles.append(result['cp']['vehicles'])
                
                # Ad-hoc
                if result['adhoc']['status'] == 'SAT':
                    adhoc_successes += 1
                    adhoc_times.append(result['adhoc']['time'])
                    if result['adhoc']['vehicles'] is not None:
                        adhoc_vehicles.append(result['adhoc']['vehicles'])
            
            f.write("="*80 + "\n")
            f.write("STATISTIQUES GLOBALES\n")
            f.write("="*80 + "\n\n")
            
            f.write(f"CP-SAT (Générique):\n")
            f.write(f"  - Réussite: {cp_successes}/{len(self.results)} ({100*cp_successes/len(self.results):.1f}%)\n")
            if cp_times:
                f.write(f"  - Temps moyen: {statistics.mean(cp_times):.2f}s\n")
                f.write(f"  - Temps médian: {statistics.median(cp_times):.2f}s\n")
            if cp_vehicles:
                f.write(f"  - Véhicules moyen: {statistics.mean(cp_vehicles):.2f}\n")
            f.write("\n")
            
            f.write(f"Ad-hoc (Heuristiques + Recherche locale):\n")
            f.write(f"  - Réussite: {adhoc_successes}/{len(self.results)} ({100*adhoc_successes/len(self.results):.1f}%)\n")
            if adhoc_times:
                f.write(f"  - Temps moyen: {statistics.mean(adhoc_times):.2f}s\n")
                f.write(f"  - Temps médian: {statistics.median(adhoc_times):.2f}s\n")
            if adhoc_vehicles:
                f.write(f"  - Véhicules moyen: {statistics.mean(adhoc_vehicles):.2f}\n")
            f.write("\n")
            
            # Comparaison
            f.write("="*80 + "\n")
            f.write("COMPARAISON\n")
            f.write("="*80 + "\n\n")
            
            if cp_times and adhoc_times:
                speedup = statistics.mean(cp_times) / statistics.mean(adhoc_times)
                f.write(f"Vitesse relative (CP/Ad-hoc): {speedup:.2f}x\n")
                if speedup > 1:
                    f.write(f"  → Ad-hoc est {speedup:.2f}x plus rapide en moyenne\n")
                else:
                    f.write(f"  → CP-SAT est {1/speedup:.2f}x plus rapide en moyenne\n")
            
            f.write("\n")
            
            # Détails par test
            f.write("="*80 + "\n")
            f.write("DÉTAILS PAR TEST\n")
            f.write("="*80 + "\n\n")
            
            for result in self.results:
                f.write(f"Test: {result['test_name']}\n")
                f.write(f"  Borne inférieure: {result['lower_bound']} véhicules\n")
                f.write(f"  CP-SAT: {result['cp']['status']} en {result['cp']['time']:.2f}s")
                if result['cp']['vehicles'] is not None:
                    gap = ((result['cp']['vehicles'] - result['lower_bound']) / result['lower_bound']) * 100
                    f.write(f" ({result['cp']['vehicles']} véhicules, gap: {gap:.1f}%)")
                f.write("\n")
                f.write(f"  Ad-hoc: {result['adhoc']['status']} en {result['adhoc']['time']:.2f}s")
                if result['adhoc']['vehicles'] is not None:
                    gap = ((result['adhoc']['vehicles'] - result['lower_bound']) / result['lower_bound']) * 100
                    f.write(f" ({result['adhoc']['vehicles']} véhicules, gap: {gap:.1f}%)")
                f.write("\n\n")
        
        print("\n" + "="*60)
        print("RAPPORT GÉNÉRÉ")
        print("="*60)
        print(f"JSON: {json_file}")
        print(f"TXT:  {txt_file}")
        print()
        
        return json_file, txt_file


def main():
    parser = argparse.ArgumentParser(description='Benchmark CP-SAT vs Ad-hoc')
    parser.add_argument('--test-dir', type=str, default='tests/instances',
                       help='Répertoire contenant les tests')
    parser.add_argument('--output-dir', type=str, default='benchmarks/results',
                       help='Répertoire de sortie')
    parser.add_argument('--time-limit', type=int, default=60,
                       help='Limite de temps par test (secondes)')
    parser.add_argument('--tests', type=str, nargs='+',
                       help='Fichiers de test spécifiques')
    
    args = parser.parse_args()
    
    # Trouver les fichiers de test
    if args.tests:
        test_files = args.tests
    else:
        test_files = []
        for file in sorted(os.listdir(args.test_dir)):
            if file.endswith('.txt'):
                test_files.append(os.path.join(args.test_dir, file))
    
    if not test_files:
        print("Aucun fichier de test trouvé!")
        return 1
    
    # Exécuter le benchmark
    runner = BenchmarkRunner(args.test_dir, args.output_dir, args.time_limit)
    runner.run_benchmark(test_files)
    runner.generate_report()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
