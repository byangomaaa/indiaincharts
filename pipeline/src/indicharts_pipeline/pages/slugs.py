"""Permanent page slugs. Never derive at build time; changing one needs a 301 and owner approval."""

SLUGS: dict[str, str] = {
    "1": "jammu-and-kashmir",
    "10": "bihar",
    "11": "sikkim",
    "12": "arunachal-pradesh",
    "13": "nagaland",
    "14": "manipur",
    "15": "mizoram",
    "16": "tripura",
    "17": "meghalaya",
    "18": "assam",
    "19": "west-bengal",
    "2": "himachal-pradesh",
    "20": "jharkhand",
    "21": "odisha",
    "22": "chhattisgarh",
    "23": "madhya-pradesh",
    "24": "gujarat",
    "27": "maharashtra",
    "28": "andhra-pradesh",
    "29": "karnataka",
    "3": "punjab",
    "30": "goa",
    "31": "lakshadweep",
    "32": "kerala",
    "33": "tamil-nadu",
    "34": "puducherry",
    "35": "andaman-and-nicobar-islands",
    "36": "telangana",
    "37": "ladakh",
    "38": "dadra-and-nagar-haveli-and-daman-and-diu",
    "4": "chandigarh",
    "5": "uttarakhand",
    "6": "haryana",
    "7": "delhi",
    "8": "rajasthan",
    "9": "uttar-pradesh",
}

RICHEST = "richest-state"
POOREST = "poorest-state"
CALC = "inflation-calculator"


def slug(geo_id: str) -> str:
    try:
        return SLUGS[geo_id]
    except KeyError:
        raise KeyError(f"no permanent slug for geo_id {geo_id!r}: add it to pages/slugs.py") from None


def page_id_state(geo_id: str) -> str:
    return f"gsdp-{slug(geo_id)}"
