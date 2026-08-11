// Mirrors backend/app/core/choices.py - keep in sync. Caste and city are
// deliberately not enumerated here (see that file for why); they stay
// free-text inputs, normalized server-side for reliable search matching.

export const RELIGIONS = ["Hindu", "Muslim", "Christian", "Sikh", "Jain", "Buddhist", "Parsi", "Jewish", "No Religion", "Other"];

export const MARITAL_STATUSES = [
  { value: "never_married", label: "Never married" }, { value: "divorced", label: "Divorced" },
  { value: "widowed", label: "Widowed" }, { value: "awaiting_divorce", label: "Awaiting divorce" },
];

export const PHYSICAL_STATUSES = [
  { value: "normal", label: "Normal" }, { value: "physically_challenged", label: "Physically challenged" },
];

export const FAMILY_TYPES = [{ value: "nuclear", label: "Nuclear" }, { value: "joint", label: "Joint" }];

export const FAMILY_STATUSES = [
  { value: "middle_class", label: "Middle class" }, { value: "upper_middle_class", label: "Upper middle class" },
  { value: "rich", label: "Rich" }, { value: "affluent", label: "Affluent" },
];

export const EMPLOYED_IN = [
  { value: "government", label: "Government" }, { value: "private", label: "Private" },
  { value: "business", label: "Business" }, { value: "not_employed", label: "Not employed" },
];

export const DOSHAM_OPTIONS = [
  { value: "none", label: "None" }, { value: "manglik", label: "Manglik" },
  { value: "other", label: "Other" }, { value: "not_sure", label: "Not sure" },
];

export const PROFILE_CREATED_BY = [
  { value: "self", label: "Self" }, { value: "parent", label: "Parent" }, { value: "sibling", label: "Sibling" },
  { value: "relative", label: "Relative" }, { value: "friend", label: "Friend" },
];

export const MOTHER_TONGUES = [
  "Telugu", "Hindi", "Tamil", "Kannada", "Malayalam", "Marathi", "Gujarati", "Bengali",
  "Punjabi", "Urdu", "Odia", "Assamese", "Konkani", "English", "Other",
];

export const INDIAN_STATES = [
  "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat",
  "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh",
  "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab",
  "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh",
  "Uttarakhand", "West Bengal", "Andaman and Nicobar Islands", "Chandigarh",
  "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir", "Ladakh",
  "Lakshadweep", "Puducherry", "Other / Outside India",
];
