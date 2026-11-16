"""Numbered local run menu. Results are archived by each task."""


def main():
    print("Lavash House\n1. Virtual data and environment validation\n2. Trial training v1\n3. Main training v1\n4. Evaluate trained v1\n0. Exit")
    choice = input("Choose task: ").strip()
    if choice == "1":
        from simulate import main as simulate
        simulate()
    elif choice in ("2", "3"):
        from train import main as train
        train(trial=choice == "2")
    elif choice == "4":
        from simulate import main as simulate
        simulate(trained=True)
    elif choice != "0":
        print("Unknown choice.")


if __name__ == "__main__":
    main()
