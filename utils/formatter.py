from schemas.models import TripBrief, FullItinerary

def print_trip_brief(brief: TripBrief):
    print("\n" + "="*50)
    print("           TRIP BRIEF")
    print("="*50)
    print(f"Destination:    {brief.destination}")
    print(f"Duration:       {brief.duration_days} days")
    print(f"Travelers:      {brief.num_travelers}")
    print(f"Budget Tier:    {brief.budget_tier.value.capitalize()}")
    print(f"Pace:           {brief.pace.value.capitalize()}")
    print(f"Interests:      {', '.join(brief.interests)}")
    print(f"Dietary Needs:  {', '.join(brief.dietary_needs)}")
    if brief.notes:
        print(f"Notes:          {brief.notes}")
    print("="*50 + "\n")

def print_itinerary(itinerary: FullItinerary):
    print("\n" + "="*50)
    print("           DETAILED ITINERARY")
    print("="*50)
    
    for day in itinerary.days:
        print(f"\nDAY {day.day_number}")
        print("-" * 20)
        
        for period in ["morning", "afternoon", "evening"]:
            block = getattr(day, period)
            print(f"[{period.upper()}]")
            print(f"  Activity:  {block.activity}")
            print(f"  Location:  {block.location}")
            print(f"  Duration:  {block.duration_minutes} mins")
            print(f"  Est. Cost: INR {block.estimated_cost_inr}")
            print(f"  Notes:     {block.short_notes}")
            print()
    
    print("="*50 + "\n")
