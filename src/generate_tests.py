"""
Générateur de jeux de tests pour le projet de bin packing 3D.
Génère des instances de difficulté variée pour les trois leagues.
"""

import argparse
import random
import os


def generate_test_case(league: str, difficulty: str, seed: int, test_id: int, output_dir: str):
    """
    Génère un cas de test selon la league et la difficulté
    
    Args:
        league: 'bronze', 'silver', ou 'gold'
        difficulty: 'easy', 'medium', ou 'hard'
        seed: Graine pour la génération aléatoire
        test_id: Identifiant du test
        output_dir: Répertoire de sortie
    """
    random.seed(seed)
    
    # Paramètres selon la league
    if league == 'bronze':
        max_items = 10
        has_delivery = False
    elif league == 'silver':
        max_items = 100
        has_delivery = False
    else:  # gold
        max_items = 1000
        has_delivery = True
    
    # Nombre d'items selon la difficulté
    if difficulty == 'easy':
        num_items = random.randint(max(2, max_items // 5), max_items // 3)
    elif difficulty == 'medium':
        num_items = random.randint(max_items // 3, 2 * max_items // 3)
    else:  # hard
        num_items = random.randint(2 * max_items // 3, max_items)
    
    # Dimensions du véhicule
    vehicle_l = random.randint(50, 200) if difficulty != 'hard' else random.randint(40, 100)
    vehicle_w = random.randint(50, 150) if difficulty != 'hard' else random.randint(40, 80)
    vehicle_h = random.randint(50, 150) if difficulty != 'hard' else random.randint(40, 80)
    
    # Arrondir à la dizaine
    vehicle_l = (vehicle_l // 10) * 10
    vehicle_w = (vehicle_w // 10) * 10
    vehicle_h = (vehicle_h // 10) * 10
    
    vehicle_volume = vehicle_l * vehicle_w * vehicle_h
    
    # Génération des articles
    items = []
    total_volume = 0
    
    for i in range(num_items):
        # Dimensions selon la difficulté
        if difficulty == 'easy':
            # Articles petits (20-40% des dimensions du véhicule)
            item_l = random.randint(vehicle_l // 5, 2 * vehicle_l // 5)
            item_w = random.randint(vehicle_w // 5, 2 * vehicle_w // 5)
            item_h = random.randint(vehicle_h // 5, 2 * vehicle_h // 5)
        elif difficulty == 'medium':
            # Articles moyens (30-70% des dimensions)
            item_l = random.randint(3 * vehicle_l // 10, 7 * vehicle_l // 10)
            item_w = random.randint(3 * vehicle_w // 10, 7 * vehicle_w // 10)
            item_h = random.randint(3 * vehicle_h // 10, 7 * vehicle_h // 10)
        else:  # hard
            # Articles grands (40-90% des dimensions)
            item_l = random.randint(4 * vehicle_l // 10, 9 * vehicle_l // 10)
            item_w = random.randint(4 * vehicle_w // 10, 9 * vehicle_w // 10)
            item_h = random.randint(4 * vehicle_h // 10, 9 * vehicle_h // 10)
        
        # Arrondir à la dizaine et s'assurer que ça rentre
        item_l = min((item_l // 10) * 10, vehicle_l)
        item_w = min((item_w // 10) * 10, vehicle_w)
        item_h = min((item_h // 10) * 10, vehicle_h)
        
        # S'assurer que l'article n'est pas trop petit
        item_l = max(item_l, 10)
        item_w = max(item_w, 10)
        item_h = max(item_h, 10)
        
        # Ordre de livraison
        if has_delivery:
            # 70% des articles ont un ordre de livraison
            if random.random() < 0.7:
                delivery_order = i + random.randint(-5, 5)
                delivery_order = max(0, min(delivery_order, num_items - 1))
            else:
                delivery_order = -1
        else:
            delivery_order = -1
        
        items.append((item_l, item_w, item_h, delivery_order))
        total_volume += item_l * item_w * item_h
    
    # Trier par ordre de livraison si nécessaire (pour cohérence)
    if has_delivery:
        # Normaliser les ordres de livraison
        items_with_order = [(i, item) for i, item in enumerate(items) if item[3] != -1]
        items_with_order.sort(key=lambda x: x[1][3])
        
        for rank, (i, item) in enumerate(items_with_order):
            items[i] = (item[0], item[1], item[2], rank)
    
    # Créer le nom du fichier
    filename = f"{league}_{difficulty}_{test_id:03d}.txt"
    filepath = os.path.join(output_dir, filename)
    
    # Écrire le fichier
    with open(filepath, 'w') as f:
        f.write(f"{vehicle_l} {vehicle_w} {vehicle_h}\n")
        f.write(f"{num_items}\n")
        for item in items:
            f.write(f"{item[0]} {item[1]} {item[2]} {item[3]}\n")
    
    # Calculer des statistiques
    min_vehicles = (total_volume + vehicle_volume - 1) // vehicle_volume
    
    return {
        'filename': filename,
        'league': league,
        'difficulty': difficulty,
        'num_items': num_items,
        'vehicle_dims': (vehicle_l, vehicle_w, vehicle_h),
        'total_volume': total_volume,
        'vehicle_volume': vehicle_volume,
        'min_vehicles_lower_bound': min_vehicles,
        'fill_ratio': total_volume / vehicle_volume
    }


def generate_test_suite(output_dir: str, num_tests_per_config: int = 5):
    """
    Génère une suite complète de tests
    
    Args:
        output_dir: Répertoire de sortie
        num_tests_per_config: Nombre de tests par configuration (league x difficulty)
    """
    os.makedirs(output_dir, exist_ok=True)
    
    leagues = ['bronze', 'silver', 'gold']
    difficulties = ['easy', 'medium', 'hard']
    
    stats = []
    test_counter = 0
    
    for league in leagues:
        for difficulty in difficulties:
            print(f"\nGénération des tests {league} - {difficulty}...")
            for i in range(num_tests_per_config):
                seed = test_counter * 1000 + i
                test_info = generate_test_case(league, difficulty, seed, test_counter, output_dir)
                stats.append(test_info)
                print(f"  ✓ {test_info['filename']} - {test_info['num_items']} items, "
                      f"borne inf: {test_info['min_vehicles_lower_bound']} véhicules")
                test_counter += 1
    
    # Générer un fichier de résumé
    summary_path = os.path.join(output_dir, 'test_suite_summary.txt')
    with open(summary_path, 'w') as f:
        f.write("RÉSUMÉ DE LA SUITE DE TESTS\n")
        f.write("=" * 80 + "\n\n")
        
        for league in leagues:
            f.write(f"\n{league.upper()}\n")
            f.write("-" * 40 + "\n")
            for difficulty in difficulties:
                tests = [s for s in stats if s['league'] == league and s['difficulty'] == difficulty]
                f.write(f"\n  {difficulty.capitalize()}:\n")
                for test in tests:
                    f.write(f"    - {test['filename']}: {test['num_items']} items, "
                           f"borne inf ≥ {test['min_vehicles_lower_bound']} véhicules\n")
    
    print(f"\n✓ Suite de tests générée avec succès dans {output_dir}")
    print(f"✓ {len(stats)} fichiers de test créés")
    print(f"✓ Résumé disponible dans {summary_path}")
    
    return stats


def generate_scaling_tests(output_dir: str):
    """
    Génère des tests spécifiques pour l'analyse de passage à l'échelle
    
    Args:
        output_dir: Répertoire de sortie
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # Tailles à tester
    sizes = [5, 10, 20, 50, 100, 200, 500, 1000]
    
    print("\nGénération des tests de passage à l'échelle...")
    
    for size in sizes:
        # Déterminer la league
        if size <= 10:
            league = 'bronze'
        elif size <= 100:
            league = 'silver'
        else:
            league = 'gold'
        
        # Véhicule de taille fixe
        vehicle_l, vehicle_w, vehicle_h = 100, 100, 100
        
        # Générer des articles de taille moyenne
        items = []
        for i in range(size):
            item_l = random.randint(20, 60)
            item_w = random.randint(20, 60)
            item_h = random.randint(20, 60)
            
            # Arrondir
            item_l = (item_l // 10) * 10
            item_w = (item_w // 10) * 10
            item_h = (item_h // 10) * 10
            
            # Ordre de livraison pour gold
            if league == 'gold' and random.random() < 0.5:
                delivery_order = i
            else:
                delivery_order = -1
            
            items.append((item_l, item_w, item_h, delivery_order))
        
        # Écrire le fichier
        filename = f"scaling_{size:04d}.txt"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w') as f:
            f.write(f"{vehicle_l} {vehicle_w} {vehicle_h}\n")
            f.write(f"{size}\n")
            for item in items:
                f.write(f"{item[0]} {item[1]} {item[2]} {item[3]}\n")
        
        print(f"  ✓ {filename}")
    
    print(f"\n✓ Tests de passage à l'échelle générés dans {output_dir}")


def main():
    parser = argparse.ArgumentParser(description='Générateur de tests pour bin packing 3D')
    parser.add_argument('--output-dir', type=str, default='tests/instances',
                       help='Répertoire de sortie pour les tests')
    parser.add_argument('--num-tests', type=int, default=5,
                       help='Nombre de tests par configuration (league x difficulty)')
    parser.add_argument('--scaling', action='store_true',
                       help='Générer également des tests de passage à l\'échelle')
    
    args = parser.parse_args()
    
    # Générer la suite principale
    generate_test_suite(args.output_dir, args.num_tests)
    
    # Générer les tests de scaling si demandé
    if args.scaling:
        scaling_dir = os.path.join(os.path.dirname(args.output_dir), 'scaling')
        generate_scaling_tests(scaling_dir)


if __name__ == "__main__":
    main()
