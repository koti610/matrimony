"""Fixed vocabularies for profile fields that have a genuinely small,
well-known set of real-world values. Enforced only on the write path
(ProfileCreate/ProfileUpdate in profile_schemas.py) - never on ProfileOut,
so profiles saved before this change (with off-list values from the old
free-text inputs) still read back fine; only new saves are constrained.

Caste and city are deliberately NOT enumerated here - caste because
community naming is too diverse and personal to dictate from a fixed
list, city because there are thousands of them. Both get normalized
(trimmed/cased) instead - see profile_service.normalize_free_text and
search_service's use of it - so "Hyderabad" / "hyderabad " / "HYDERABAD"
match each other without forcing a dropdown.
"""

RELIGIONS = ["Hindu", "Muslim", "Christian", "Sikh", "Jain", "Buddhist", "Parsi", "Jewish", "No Religion", "Other"]

MARITAL_STATUSES = ["never_married", "divorced", "widowed", "awaiting_divorce"]

PHYSICAL_STATUSES = ["normal", "physically_challenged"]

FAMILY_TYPES = ["nuclear", "joint"]

FAMILY_STATUSES = ["middle_class", "upper_middle_class", "rich", "affluent"]

EMPLOYED_IN = ["government", "private", "business", "not_employed"]

DOSHAM_OPTIONS = ["none", "manglik", "other", "not_sure"]

PROFILE_CREATED_BY = ["self", "parent", "sibling", "relative", "friend"]

MOTHER_TONGUES = [
    "Telugu", "Hindi", "Tamil", "Kannada", "Malayalam", "Marathi", "Gujarati", "Bengali",
    "Punjabi", "Urdu", "Odia", "Assamese", "Konkani", "English", "Other",
]

INDIAN_STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat",
    "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh",
    "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab",
    "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh",
    "Uttarakhand", "West Bengal", "Andaman and Nicobar Islands", "Chandigarh",
    "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir", "Ladakh",
    "Lakshadweep", "Puducherry", "Other / Outside India",
]

# SIMULATED billing - see app/services/payment_service.py. Prices are
# illustrative demo values, not a real price list. phone_credits/
# email_credits/message_credits are topped up (added, not reset) onto the
# member's balance on every purchase - see _activate_plan(). Free members
# get none of these and can't call, message, or view contact details at
# all - see routes_profiles.py, message_service.py, routes_calls.py.
PLAN_TIERS = {
    "gold": {"label": "Gold", "amount_inr": 999, "duration_days": 30,
              "phone_credits": 5, "email_credits": 5, "message_credits": 10,
              "perks": ["Audio & video calling", "5 phone number reveals", "5 email reveals", "10 messages", "See who viewed your profile"]},
    "diamond": {"label": "Diamond", "amount_inr": 2499, "duration_days": 90,
                 "phone_credits": 15, "email_credits": 15, "message_credits": 30,
                 "perks": ["Everything in Gold", "15 phone reveals, 15 email reveals, 30 messages", "Profile boost (7 days)", "Priority support"]},
    "platinum": {"label": "Platinum", "amount_inr": 4999, "duration_days": 180,
                  "phone_credits": 40, "email_credits": 40, "message_credits": 80,
                  "perks": ["Everything in Diamond", "40 phone reveals, 40 email reveals, 80 messages", "Profile boost (30 days)", "Dedicated relationship manager"]},
}

CONTACT_VISIBILITY = ["all_members", "connections_only", "premium_only"]
