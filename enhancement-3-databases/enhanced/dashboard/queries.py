"""Rescue profile definitions and query building.

New file for CS-499. The original dashboard had these three queries
copy-pasted inside the filter callback. Now the default profiles are stored in here,
which makes them a lot easier to maintain, and one function builds the query.

"""

# Reset just means show everything.
RESET = "Reset"

# ENHANCEMENT: each rescue type is just data now.
# The breeds, sex, and age range are copied over from the original CS-340 file
RESCUE_PROFILES = {
    "Water Rescue": {
        "breeds": ["Labrador Retriever Mix", "Chesapeake Bay Retriever", "Newfoundland"],
        "sex": "Intact Female",
        "min_weeks": 26,
        "max_weeks": 156,
    },
    "Mountain or Wilderness Rescue": {
        "breeds": ["German Shepherd", "Alaskan Malamute", "Old English Sheepdog",
                   "Siberian Husky", "Rottweiler"],
        "sex": "Intact Male",
        "min_weeks": 26,
        "max_weeks": 156,
    },
    "Disaster or Individual Tracking": {
        "breeds": ["Doberman Pinscher", "German Shepherd", "Golden Retriever",
                   "Bloodhound", "Rottweiler"],
        "sex": "Intact Male",
        "min_weeks": 20,
        "max_weeks": 300,
    },
}


def build_rescue_query(profile_name: str) -> dict:
    """Build the MongoDB filter for a rescue profile. Reset returns an
    empty query, which means all records. An unknown name raises a ValueError.

    Will have to change this later on if I add custom filters or a way to have user
    cause an invalid profile name.
    """

    # Reject unknown profile names before building a database query.
    if profile_name != RESET and profile_name not in RESCUE_PROFILES:
        raise ValueError(f"Unknown rescue profile: {profile_name}")

    if profile_name == RESET:
        return {}

    profile = RESCUE_PROFILES[profile_name]
    return {
        "animal_type": "Dog",
        "breed": {"$in": profile["breeds"]},
        "sex_upon_outcome": profile["sex"],
        "age_upon_outcome_in_weeks": {
            "$gte": profile["min_weeks"],
            "$lte": profile["max_weeks"],
        },
    }