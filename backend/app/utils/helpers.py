"""Helper functions"""
import json
import logging

logger = logging.getLogger(__name__)

def parse_json_response(response: str) -> dict:
    """Parse JSON from text response"""
    try:
        import re
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
    except:
        pass
    return {}

def format_irac_response(irac: dict) -> str:
    """Format IRAC response as readable text"""
    return f"""
ISSUE
─────
{irac.get('issue', 'N/A')}

RULE
────
{irac.get('rule', 'N/A')}

ANALYSIS
────────
{irac.get('analysis', 'N/A')}

CONCLUSION
──────────
{irac.get('conclusion', 'N/A')}
"""

def create_sample_data() -> list:
    """Create sample legal data"""
    return [
        {
            "id": "BNS_299",
            "section": "299",
            "title": "Defamation",
            "content": "Whoever by words makes or publishes any imputation concerning any person intending to harm, or knowing that such imputation will harm the reputation of that person, is said to defame that person.",
            "category": "criminal",
            "penalties": "3 years imprisonment or fine or both"
        },
        {
            "id": "BNS_303",
            "section": "303",
            "title": "Theft",
            "content": "Whoever intends to take dishonestly any movable property out of the possession of any person without that person's consent, moves that property in order by that movement to effect his intention, is said to commit theft.",
            "category": "criminal",
            "penalties": "3 years imprisonment or 1000 rupees fine or both"
        },
        {
            "id": "BNS_304",
            "section": "304",
            "title": "Punishment for Theft",
            "content": "Whoever commits theft shall be punished with imprisonment of either description for a term which may extend to three years, or with fine which may extend to one thousand rupees, or with both.",
            "category": "criminal",
            "penalties": "3 years imprisonment or 1000 rupees fine"
        },
        {
            "id": "BNS_338",
            "section": "338",
            "title": "Causing hurt",
            "content": "Whoever causes hurt to any person by doing any act with knowledge that he is likely thereby to cause hurt to that person, is said to cause hurt by a rash or negligent act.",
            "category": "criminal",
            "penalties": "6 months imprisonment or 250 rupees fine or both"
        },
        {
            "id": "BNS_352",
            "section": "352",
            "title": "Assault",
            "content": "Whoever makes any criminal force to any person, intending by doing so to cause alarm to that person, or knowing it to be likely that he will thereby cause alarm to that person.",
            "category": "criminal",
            "penalties": "3 months imprisonment or 250 rupees fine or both"
        }
    ]
