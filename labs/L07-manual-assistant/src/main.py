"""The service manual assistant at work: three questions, then the grade of the whole question set."""
from ask import ask_safely, cited_numbers, grade
from store import load_question_set

for question in ["How hot can the water be for the KP-350?",
                 "How many days does it take to pay a refund?",
                 "What is the best pizza restaurant near the office?"]:
    result = ask_safely(question)
    print("Q:", question)
    print("A:", result["answer"])
    for n in cited_numbers(result["answer"]):
        hit = result["sources"][n - 1]
        print(f"   [{n}] is {hit['doc']} p. {hit['page']}")
    print()

score = grade(load_question_set())
print(f"Graded: {score['right']} right out of {score['total']}")
for question in score["misses"]:
    print("  wrong:", question)
