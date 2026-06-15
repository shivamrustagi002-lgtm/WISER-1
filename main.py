import sys
import json
from services.groq_service import generate_structured_data, chat_completion
from services.memory_service import get_all_memories, save_preferences, debug_memories
from prompts.templates import BRIEF_SYSTEM_PROMPT, ITINERARY_SYSTEM_PROMPT, CHAT_SYSTEM_PROMPT
from schemas.models import TripBrief, FullItinerary
from utils.formatter import print_trip_brief, print_itinerary

USER_ID = "shiv"

PREFERENCE_EXTRACT_PROMPT = """
Analyze the following conversation history and extract ONLY genuine user preferences.
Focus on:
- Dietary restrictions (e.g., vegetarian, gluten-free)
- Pacing preferences (e.g., relaxed, packed)
- Budget patterns (e.g., budget-conscious, luxury)
- Liked/Disliked activities or places
- Places already visited
Respond with a concise bulleted list of preferences. If no clear preferences are found, respond with 'None'.
"""

def main():
    # 0. Fetch Memories (Combined ChromaDB + Mem0)
    stored_memories = get_all_memories(USER_ID)
    memory_context = ""
    if stored_memories:
        memory_context = "\nUser Preferences from previous sessions:\n" + "\n".join([f"- {m}" for m in stored_memories])

    print("\nBonjour, Voyageur!")
    if stored_memories:
        print(f"Welcome back, {USER_ID}. I remember a few things about your preferences:")
        for m in stored_memories:
            print(f" - {m}")
        print("I'll keep these in mind while planning!")
    else:
        print("Welcome to your personal AI Travel Assistant.")
    
    history = []
    current_itinerary = None
    
    try:
        # 1. Initial Briefing
        description = input("\nDescribe your dream trip in plain English: \n> ")
        if not description.strip():
            print("Please provide a description to get started.")
            return

        print("\nAnalyzing your trip request...")
        
        brief_messages = [
            {"role": "system", "content": BRIEF_SYSTEM_PROMPT + memory_context},
            {"role": "user", "content": description}
        ]
        trip_brief = generate_structured_data(brief_messages, TripBrief)
        print_trip_brief(trip_brief)

        # 2. Initial Itinerary Generation
        print("Generating your detailed day-by-day itinerary. This may take a moment...")
        itinerary_messages = [
            {"role": "system", "content": ITINERARY_SYSTEM_PROMPT + memory_context},
            {"role": "user", "content": f"Trip Brief: {trip_brief.model_dump_json()}\n\nPlease generate a full itinerary."}
        ]
        current_itinerary = generate_structured_data(itinerary_messages, FullItinerary)
        print_itinerary(current_itinerary)
        
        # Add to history for subsequent turns
        history = [
            {"role": "system", "content": f"You are a travel assistant. {memory_context}\nHere is the current state of the trip."},
            {"role": "assistant", "content": f"Current Itinerary: {current_itinerary.model_dump_json()}"}
        ]

        # 3. Conversational Loop
        print("\nHow would you like to refine this? (e.g., 'swap day 2 for a visit to the beach', 'memories' to debug, or 'exit' to finish)")
        
        full_convo_history = [f"User: {description}"]

        while True:
            user_input = input("\nVoyageur > ")
            
            if user_input.lower() == "memories":
                print("\n--- DEBUG: CURRENT MEMORIES ---")
                labeled_mems = debug_memories(USER_ID)
                if labeled_mems:
                    for m in labeled_mems:
                        print(f"[{m['source']}] {m['text']}")
                else:
                    print("No memories found.")
                print("-------------------------------\n")
                continue

            if user_input.lower() in ["exit", "quit", "done"]:
                print("\nFinalizing your travel plans...")
                if current_itinerary:
                    print_itinerary(current_itinerary)
                
                # 4. Extract and Save Memories at the End
                print("Extracting preferences for next time...")
                combined_convo = "\n".join(full_convo_history)
                extract_messages = [
                    {"role": "system", "content": PREFERENCE_EXTRACT_PROMPT},
                    {"role": "user", "content": f"Conversation History:\n{combined_convo}"}
                ]
                extracted_prefs = chat_completion(extract_messages)
                
                if extracted_prefs and "None" not in extracted_prefs:
                    print(f"Saving preferences: {extracted_prefs}")
                    save_preferences(extracted_prefs, USER_ID)
                
                print("Bon Voyage, Voyageur! Have a wonderful trip!")
                break

            full_convo_history.append(f"User: {user_input}")

            refinement_keywords = ["swap", "remove", "add", "change", "lighter", "heavier", "day", "itinerary", "replace", "make"]
            is_refinement = any(word in user_input.lower() for word in refinement_keywords)

            if is_refinement:
                print("Updating your itinerary...")
                refinement_messages = [
                    {"role": "system", "content": ITINERARY_SYSTEM_PROMPT + memory_context},
                    *history,
                    {"role": "user", "content": user_input}
                ]
                try:
                    current_itinerary = generate_structured_data(refinement_messages, FullItinerary)
                    print_itinerary(current_itinerary)
                    history.append({"role": "user", "content": user_input})
                    history.append({"role": "assistant", "content": f"Updated Itinerary: {current_itinerary.model_dump_json()}"})
                    full_convo_history.append(f"Assistant: [Updated Itinerary]")
                except Exception as e:
                    print(f"I had trouble updating the itinerary: {e}")
            else:
                chat_messages = [
                    {"role": "system", "content": CHAT_SYSTEM_PROMPT + memory_context},
                    *history,
                    {"role": "user", "content": user_input}
                ]
                response = chat_completion(chat_messages)
                print(f"\nVoyageur: {response}")
                history.append({"role": "user", "content": user_input})
                history.append({"role": "assistant", "content": response})
                full_convo_history.append(f"Assistant: {response}")

    except KeyboardInterrupt:
        print("\nAu revoir, Voyageur!")
        sys.exit(0)
    except Exception as e:
        print(f"\nOops! Something went wrong: {e}")

if __name__ == "__main__":
    main()
