from rag import ask_hospital_bot

print("Hospital Assistant Started")
print("Type 'exit' to quit.\n")

while True:

    question = input("You: ")

    if question.lower() == "exit":
        break

    answer = ask_hospital_bot(question)

    print("\nBot:", answer)
    print()