import ollama

print("🎓 College Admission Chatbot")
print("Type 'exit' to quit\n")

# College Information
college_info = """
College Name: Trinity Academy of Engineering College

Courses:
BCA, BBA, BTech, MCA, MBA, Diploma

Admission:
Apply online through college portal.

Hostel:
Available for boys and girls.

Documents:
10th marksheet, 12th marksheet,
Aadhaar card, passport photo.

Fees:
Fees depend on selected course.
"""

while True:

    user_input = input("You: ")

    if user_input.lower() == "exit":
        print("Bot: Thank you for contacting us!")
        break

    prompt = f"""
    You are a college admission assistant.

    Answer ONLY using this information:

    {college_info}

    Question:
    {user_input}
    """

    response = ollama.chat(
        model="llama3.2:1b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    print("Bot:", response["message"]["content"])