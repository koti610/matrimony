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
# illustrative demo values, not a real price list.
PLAN_TIERS = {
    "gold": {"label": "Gold", "amount_inr": 999, "duration_days": 30,
              "perks": ["Unlimited daily interests", "See who viewed your profile", "Contact details of connections"]},
    "diamond": {"label": "Diamond", "amount_inr": 2499, "duration_days": 90,
                 "perks": ["Everything in Gold", "Profile boost (7 days)", "Priority support"]},
    "platinum": {"label": "Platinum", "amount_inr": 4999, "duration_days": 180,
                  "perks": ["Everything in Diamond", "Profile boost (30 days)", "Dedicated relationship manager"]},
}

CONTACT_VISIBILITY = ["all_members", "connections_only", "premium_only"]
