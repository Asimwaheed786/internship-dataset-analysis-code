def choose_from_list(options, title):
    print(f"\n{title}")
    for i, item in enumerate(options, start=1):
        print(f"{i}. {item}")
    choice = int(input("Choose number: "))
    return options[choice - 1]