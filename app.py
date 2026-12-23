import os

SAMPLE_DIR = "data/sample_results"

def show_file(filename, title):
    path = os.path.join(SAMPLE_DIR, filename)
    print(f"\n--- {title} ---")
    if not os.path.exists(path):
        print(f"Fichier introuvable : {path}")
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                print(line)

def main():
    while True:
        print("\n=== ENERGY BIG DATA CLI ===")
        print("1. Daily Consumption (J1)")
        print("2. Hourly Peaks (J2)")
        print("3. Top 10 Sites (J3)")
        print("4. Monthly Trend (J4)")
        print("5. Max Peak per Site (J5)")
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
        elif choice == "0":
            print("Au revoir.")
            break
        else:
            print("Choix invalide, réessayez.")

if __name__ == "__main__":
    main()
