import httpx, re
from typing import Optional
from app.util.symptoms_parser import extract_symptoms_from_warning
from typing import Optional, Dict, Any, List

OPENFDA_BASE_URL = "https://api.fda.gov/drug/label.json"

# Function to fetch medication details from OpenFDAOPENFDA_BASE_URL = "https://api.fda.gov/drug/label.json"

async def fetch_medication_from_openfda(query: str) -> Optional[dict]:
    search_fields = ["openfda.generic_name", "openfda.substance_name", "openfda.brand_name"]

    for field in search_fields:
        params = {
            "search": f"{field}:{query}",
            "limit": 100
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(OPENFDA_BASE_URL, params=params)
                response.raise_for_status()

                results = response.json().get("results")
                if results[0]:
                    data = results[0]
                    print(data)
                    brand_name = data.get("openfda", {}).get("brand_name", [""])[0]
                    generic_name = data.get("openfda", {}).get("generic_name", [""])[0]
                    manufacturer = data.get("openfda", {}).get("manufacturer_name", [""])[0]
                    warnings_text = " ".join(data.get("warnings", []))
                    if not warnings_text:
                        warnings_text = " ".join(data.get("adverse_reactions", []))
                    symptoms = extract_symptoms_from_warning(warnings_text)

                    return {
                        "brand_name": brand_name,
                        "generic_name": generic_name,
                        "manufacturer": manufacturer,
                        "symptoms": symptoms,
                        "raw_warnings": warnings_text
                    }

        except Exception as e:
            print(f"[OpenFDA] Search failed for {field}: {e}")

    # If all fields fail
    return None

async def get_drug_info(drug: str) -> Optional[Dict[str, Any]]:
    search_fields = ["openfda.generic_name", "openfda.substance_name", "openfda.brand_name"]

    for field in search_fields:
        params = {
            "search": f"{field}:{drug}",
            "limit": 1
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(OPENFDA_BASE_URL, params=params)
                response.raise_for_status()
                return response.json()

        except Exception as e:
            print(f"[OpenFDA] Search failed for {field}: {e}")

    # If all fields fail
    return None






def _split_indications(texts: List[str], max_items: int = 12) -> List[str]:
    """
    Split indication/purpose blocks into concise bullet items.
    Handles bullets, newlines, semicolons, and sentences. Returns de-duplicated list.
    """
    if not texts:
        return []

    raw = "\n".join([t for t in texts if t]).strip()

    # Normalize common bullet markers
    raw = raw.replace("•", "\n").replace("·", "\n").replace("●", "\n")

    # First pass: split on newlines and semicolons to catch bullet-y chunks
    chunks = []
    for part in re.split(r"[\n;]+", raw):
        part = part.strip()
        # If we still have long narrations, split on sentence boundaries as a fallback
        if len(part) > 180:
            chunks.extend([s.strip() for s in re.split(r"(?<=[.!?])\s+", part) if s.strip()])
        elif part:
            chunks.append(part)

    # Light cleanup: remove leading verbs like "for", "to" if they’re redundant,
    # trim punctuation, lowercase → sentence case
    cleaned = []
    seen = set()
    for c in chunks:
        c = re.sub(r"^\s*[-–—*]\s*", "", c)        # remove leading bullets
        c = re.sub(r"^[Ff]or\s+", "", c)          # drop leading "for "
        c = re.sub(r"^[Tt]o\s+", "", c)           # drop leading "to "
        c = c.strip(" -–—*.,;:").strip()
        if not c:
            continue
        # de-dup by normalized key
        key = c.lower()
        if key in seen:
            continue
        seen.add(key)
        # keep items reasonably short
        if len(c) > 200:
            continue
        cleaned.append(c)

    return cleaned[:max_items]

async def get_drug_info_v2(drug: str) -> Optional[Dict[str, Any]]:
    """
    Fetch general drug information focused on what conditions/symptoms
    the drug is used to treat (indications/usage).
    """
    search_fields = ["openfda.generic_name", "openfda.substance_name", "openfda.brand_name"]

    async with httpx.AsyncClient(timeout=15.0) as client:
        for field in search_fields:
            params = {"search": f"{field}:{drug}", "limit": 1}
            try:
                resp = await client.get(OPENFDA_BASE_URL, params=params)
                resp.raise_for_status()
                results = resp.json().get("results", [])
                if not results:
                    continue

                data = results[0]
                ofda = data.get("openfda", {}) or {}

                # Prefer 'indications_and_usage', then fall back to 'purpose'
                indications_src = data.get("purpose") or data.get("indications_and_usage") or []
                # indications = _split_indications(indications_src)
                # print(indications)

                return {
                    "brand_names": ofda.get("brand_name", []),
                    "generic_names": ofda.get("generic_name", []),
                    "manufacturer_names": ofda.get("manufacturer_name", []),
                    "purpose": indications_src,  # ← concise list of what it treats
                    "source": "openfda.label",
                    "query_matched_field": field,
                }

            except httpx.HTTPError as e:
                # Try next field
                print(f"[OpenFDA] {field} lookup failed: {e}")
                continue

    return None