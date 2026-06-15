
import streamlit as st
import json
from services.groq_service import generate_structured_data, chat_completion
from services.memory_service import get_all_memories, save_preferences, debug_memories
from prompts.templates import BRIEF_SYSTEM_PROMPT, ITINERARY_SYSTEM_PROMPT, CHAT_SYSTEM_PROMPT
from schemas.models import TripBrief, FullItinerary
from typing import List

# --- Configuration & Constants ---
USER_ID = "shiv"
REFINEMENT_KEYWORDS = ["swap", "remove", "add", "change", "lighter", "heavier", "day", "itinerary", "replace", "make"]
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

st.set_page_config(page_title="Voyageur | Luxury AI Travel", page_icon="✈️", layout="wide")

# --- Custom CSS for Premium Look ---
st.markdown("""
    <style>
    /* Main background and text */
    .stApp {
        background-color: #0a192f;
        color: #e6f1ff;
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #112240 !important;
        border-right: 1px solid #233554;
    }
    .stSidebar [data-testid="stMarkdownContainer"] p {
        color: #8892b0;
    }
    
    /* Hero Banner */
    .hero-container {
        background: linear-gradient(rgba(10, 25, 47, 0.7), rgba(10, 25, 47, 0.7)), 
                    url('https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?ixlib=rb-4.0.3&auto=format&fit=crop&w=2000&q=80');
        background-size: cover;
        background-position: center;
        padding: 60px 20px;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 30px;
        border: 1px solid #233554;
    }
    .hero-title {
        font-size: 3.5rem !important;
        font-weight: 800 !important;
        color: #64ffda !important;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
        margin-bottom: 0px;
    }
    .hero-subtitle {
        font-size: 1.2rem !important;
        color: #ccd6f6 !important;
        opacity: 0.9;
    }

    /* Gradient Buttons */
    .stButton > button {
        background: linear-gradient(45deg, #64ffda, #48bfe3) !important;
        color: #0a192f !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.5rem 2rem !important;
        transition: all 0.3s ease !important;
        width: 100%;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(100, 255, 218, 0.3) !important;
    }

    /* Itinerary Cards */
    .day-card {
        background: #112240;
        border: 1px solid #233554;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
        transition: border 0.3s ease;
    }
    .day-card:hover {
        border-color: #64ffda;
    }
    .day-header {
        color: #64ffda;
        font-size: 1.5rem;
        font-weight: 700;
        margin-bottom: 15px;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    
    /* Typography Overrides */
    h1, h2, h3 {
        color: #ccd6f6 !important;
    }
    .stExpander {
        background: #112240 !important;
        border: 1px solid #233554 !important;
        border-radius: 12px !important;
    }
    
    /* Info box styling */
    .stAlert {
        background-color: #233554 !important;
        color: #64ffda !important;
        border: none !important;
    }

    /* Chat Input Styling */
    .stChatInputContainer {
        padding-bottom: 20px !important;
    }
    </style>
    """, unsafe_allow_html=True)

# --- Session State Initialization ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "itinerary" not in st.session_state:
    st.session_state.itinerary = None
if "memories" not in st.session_state:
    st.session_state.memories = get_all_memories(USER_ID)
if "full_convo_history" not in st.session_state:
    st.session_state.full_convo_history = []

# --- Helper Functions ---
def get_memory_context():
    if st.session_state.memories:
        return "\nUser Preferences from previous sessions:\n" + "\n".join([f"- {m}" for m in st.session_state.memories])
    return ""

def save_and_extract_memories():
    with st.spinner("Extracting preferences for next time..."):
        combined_convo = "\n".join(st.session_state.full_convo_history)
        extract_messages = [
            {"role": "system", "content": PREFERENCE_EXTRACT_PROMPT},
            {"role": "user", "content": f"Conversation History:\n{combined_convo}"}
        ]
        extracted_prefs = chat_completion(extract_messages)
        
        if extracted_prefs and "None" not in extracted_prefs:
            save_preferences(extracted_prefs, USER_ID)
            st.session_state.memories = get_all_memories(USER_ID)
            st.success("Preferences saved!")
        else:
            st.info("No new preferences detected.")

def render_itinerary(itinerary: FullItinerary):
    st.subheader("🗺️ Your Personalized Itinerary")
    for day in itinerary.days:
        with st.expander(f"Day {day.day_number}: {day.morning.location}"):
            cols = st.columns(3)
            with cols[0]:
                st.markdown("**🌅 Morning**")
                st.write(f"**Activity:** {day.morning.activity}")
                st.write(f"**Duration:** {day.morning.duration_minutes} mins")
                st.write(f"*Note: {day.morning.short_notes}*")
            with cols[1]:
                st.markdown("**☀️ Afternoon**")
                st.write(f"**Activity:** {day.afternoon.activity}")
                st.write(f"**Duration:** {day.afternoon.duration_minutes} mins")
                st.write(f"*Note: {day.afternoon.short_notes}*")
            with cols[2]:
                st.markdown("**🌙 Evening**")
                st.write(f"**Activity:** {day.evening.activity}")
                st.write(f"**Duration:** {day.evening.duration_minutes} mins")
                st.write(f"*Note: {day.evening.short_notes}*")
            st.info(f"💰 Estimated Daily Cost: ₹{day.morning.estimated_cost_inr + day.afternoon.estimated_cost_inr + day.evening.estimated_cost_inr}")

# --- Sidebar: Memories ---
with st.sidebar:
    st.title("🧠 Voyageur Memory")
    st.write(f"Logged in as: **{USER_ID}**")
    
    if st.session_state.memories:
        st.write("What I remember about you:")
        for m in st.session_state.memories:
            st.markdown(f"- {m}")
    else:
        st.write("I don't have any memories of you yet. Let's start planning!")
    
    if st.button("🔄 Refresh Memory"):
        st.session_state.memories = get_all_memories(USER_ID)
        st.rerun()
    
    st.divider()
    if st.button("💾 Save Session & Extract Memories"):
        save_and_extract_memories()

# --- Main UI ---
st.markdown("""
    <div class="hero-container">
        <h1 class="hero-title">VOYAGEUR</h1>
        <p class="hero-subtitle">Bespoke Journeys Crafted by Artificial Intelligence</p>
    </div>
    """, unsafe_allow_html=True)

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Display Current Itinerary if it exists
if st.session_state.itinerary:
    st.markdown("<h2 style='text-align: center; color: #64ffda; margin-bottom: 30px;'>✨ Your Curated Experience</h2>", unsafe_allow_html=True)
    render_itinerary(st.session_state.itinerary)

# Chat Input
if prompt := st.chat_input("Where would you like to go?"):
    # Add user message to state
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.full_convo_history.append(f"User: {prompt}")
    
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        memory_context = get_memory_context()
        
        # 1. Initial Briefing & Itinerary Generation (if no itinerary exists)
        if st.session_state.itinerary is None:
            with st.spinner("Analyzing your trip request..."):
                brief_messages = [
                    {"role": "system", "content": BRIEF_SYSTEM_PROMPT + memory_context},
                    {"role": "user", "content": prompt}
                ]
                trip_brief = generate_structured_data(brief_messages, TripBrief)
                st.write(f"Got it! Planning a **{trip_brief.duration_days}-day** trip to **{trip_brief.destination}** for **{trip_brief.num_travelers}** people.")
            
            with st.spinner("Generating your detailed day-by-day itinerary..."):
                itinerary_messages = [
                    {"role": "system", "content": ITINERARY_SYSTEM_PROMPT + memory_context},
                    {"role": "user", "content": f"Trip Brief: {trip_brief.model_dump_json()}\n\nPlease generate a full itinerary."}
                ]
                st.session_state.itinerary = generate_structured_data(itinerary_messages, FullItinerary)
                st.rerun() # Rerun to display the itinerary and update history
        
        # 2. Refinement or Chat
        else:
            is_refinement = any(word in prompt.lower() for word in REFINEMENT_KEYWORDS)
            
            history = [
                {"role": "system", "content": f"You are a travel assistant. {memory_context}\nHere is the current state of the trip."},
                {"role": "assistant", "content": f"Current Itinerary: {st.session_state.itinerary.model_dump_json()}"}
            ]
            # Add last few messages for context
            history.extend(st.session_state.messages[-4:-1])

            if is_refinement:
                with st.spinner("Updating your itinerary..."):
                    refinement_messages = [
                        {"role": "system", "content": ITINERARY_SYSTEM_PROMPT + memory_context},
                        *history,
                        {"role": "user", "content": prompt}
                    ]
                    try:
                        st.session_state.itinerary = generate_structured_data(refinement_messages, FullItinerary)
                        st.markdown("Itinerary updated! Check the details above.")
                        st.session_state.messages.append({"role": "assistant", "content": "Itinerary updated!"})
                        st.session_state.full_convo_history.append("Assistant: [Updated Itinerary]")
                        st.rerun()
                    except Exception as e:
                        st.error(f"I had trouble updating the itinerary: {e}")
            else:
                chat_messages = [
                    {"role": "system", "content": CHAT_SYSTEM_PROMPT + memory_context},
                    *history,
                    {"role": "user", "content": prompt}
                ]
                response = chat_completion(chat_messages)
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
                st.session_state.full_convo_history.append(f"Assistant: {response}")
