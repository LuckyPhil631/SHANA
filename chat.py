import brain
import os

print("\n--- SHANA TERMINAL INTERFACE ---")
print("Status: ONLINE")
print("Instructions: Type your message and press Enter. Type 'quit' to exit.")

while True:
    try:
        user_input = input("\nYou: ")
        if user_input.lower() in ["quit", "exit"]:
            break
        
        if user_input.strip():
            print("\nThinking...")
            response = brain.ask(user_input)
            print(f"\nSHANA: {response}")
            
            print("\nSpeaking...")
            brain.speak(response)
    except KeyboardInterrupt:
        break

print("\nSystem Shutdown.")
