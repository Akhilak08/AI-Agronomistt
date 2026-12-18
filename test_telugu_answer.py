from rag.answer_generator import generate_answer

question = "తెలంగాణలో నీటి సౌకర్యం ఉన్న ప్రాంతాల్లో వరి నారుమడిని ఎప్పుడు వేయాలి?"

print("\n===== TELUGU ANSWER GENERATION TEST =====")
print("Question:", question)

answer = generate_answer(question, language="te")

print("\n===== GENERATED ANSWER =====")
print(answer)

print("\n===== TEST COMPLETED =====")
