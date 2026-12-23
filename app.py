import os

RESULTS_DIR = "data/results"
SAMPLE_DIR = "data/sample_results"

def get_file_path(filename):
    real_path = os.path.join(RESULTS_DIR, filename)
    sample_path = os.path.join(SAMPLE_DIR, filename)
    if os.path.exists(real_path):
        return real_path, "RESULTATS REELS (HDFS)"
    elif os.path.exists(sample_path):
        return sample_path, "EXEMPLE (en attente du job)"
    return None, None

def show_file(filename, title, limit=20):
    path, source = get_file_path(filename)
    print(f"\n=== {title} [{source or 'INTROUVABLE'}] ===")
    if not path:
        print(f"Fichier introuvable : {filename}")
        return
    with open(path, "r", encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]
    for line in lines[:limit]:
        print("  " + " | ".join(line.split(",")))
    if len(lines) > limit:
        print(f"  ... ({len(lines) - limit} autres lignes non affichées)")

def search_site():
    site = input("Entrez le code du site (ex: MT_366) : ").strip().upper()
    if not site:
        return
    print(f"\n=== Résumé pour le site : {site} ===")
    for filename, label in [
        ("j1_daily.csv", "J1 - Journalier"),
        ("j4_monthly.csv", "J4 - Mensuel"),
        ("j5_peak.csv", "J5 - Pic Maximal"),
    ]:
        path, source = get_file_path(filename)
        if not path:
            continue
        with open(path, "r", encoding="utf-8") as f:
            matches = [l.strip() for l in f if l.strip().startswith(site + ",")]
        if matches:
            print(f"\n[{label} - {source}]")
            for m in matches[:10]:
                print("  " + " | ".join(m.split(",")))

def main():
    while True:
        print("\n===============================")
        print("   ENERGY BIG DATA CLI (v2)    ")
        print("===============================")
        print("1. Daily Consumption (J1)")
        print("2. Hourly Peaks (J2)")
        print("3. Top 10 Sites (J3)")
        print("4. Monthly Trend (J4)")
        print("5. Max Peak per Site (J5)")
        print("6. Rechercher un site (ex: MT_366)")
        print("0. Quitter")
        choice = input("Votre choix : ").strip()

        if choice == "1":
            show_file("j1_daily.csv", "J1 - Consommation journalière")
        elif choice == "2":
            show_file("j2_hourly.csv", "J2 - Profil et pics horaires")
        elif choice == "3":
            show_file("j3_top10.csv", "J3 - Top 10 des sites")
        elif choice == "4":
            show_file("j4_monthly.csv", "J4 - Tendance mensuelle")
        elif choice == "5":
            show_file("j5_peak.csv", "J5 - Pic maximal par site")
        elif choice == "6":
            search_site()
        elif choice == "0":
            print("Au revoir.")
            break
        else:
            print("Choix invalide, réessayez.")

if __name__ == "__main__":
    main()

