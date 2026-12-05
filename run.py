"""Numbered local run menu. Results are archived by each task."""


def main():
    print("Lavash House\n1. Virtual data and environment validation\n2. Trial training v2\n3. Main training v2\n4. Evaluate v2 against v1\n0. Exit")
    choice = input("Choose task: ").strip()
    if choice == "1":
        from simulate import main as simulate
        simulate()
    elif choice in ("2", "3"):
        from train import main as train
        train(trial=choice == "2", reward_version="v2")
    elif choice == "4":
        from simulate import main as simulate
        simulate(trained=True, reward_version="v2")
    elif choice != "0":
        print("Unknown choice.")


if __name__ == "__main__":
    main()
