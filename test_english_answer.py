from rag.answer_generator import generate_answer

question = "When should farmers raise rice nurseries in irrigated areas of Telangana?"

print("\n===== ENGLISH ANSWER GENERATION TEST =====")
print("Question:", question)

answer = generate_answer(question, language="en")

print("\n===== GENERATED ANSWER =====")
print(answer)

print("\n===== TEST COMPLETED =====")
