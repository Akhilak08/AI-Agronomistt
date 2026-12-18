from rag.answer_generator import client, MODEL_NAME

print("\n===== GEMINI DIAGNOSTIC TEST =====")
print("Configured model:", MODEL_NAME)

try:
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents="Reply with: Gemini connection successful."
    )

    print("\nSUCCESS!")
    print("Response:", response.text)

except Exception as error:
    print("\nGEMINI REQUEST FAILED")
    print("Error type:", type(error).__name__)
    print("Error details:", str(error))

print("\n===== DIAGNOSTIC COMPLETED =====")
