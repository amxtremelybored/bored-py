# app/services/content_loader_service.py
from __future__ import annotations

import os
import re
import sys
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional

import requests
from sqlalchemy.orm import Session

from app.core.db import Base, engine, SessionLocal
from app.repositories.topic_repository import TopicRepository

# ─────────────────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────────────────

GEMINI_API_KEY = 'AIzaSyA9u1OS2ViiXLqoQiD20n4YOaN7mKmJii4'
GEMINI_BASE_URL = os.getenv(
    "GEMINI_BASE_URL",
    "https://generativelanguage.googleapis.com/v1beta",
)
GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "models/gemini-2.5-flash",
)

FACTS_PER_TOPIC = 20

if not GEMINI_API_KEY:
    # Don't hard crash the whole app; CLI will exit if needed
    print("⚠️  GEMINI_API_KEY is not set – content loading will fail.", file=sys.stderr)


def init_db() -> None:
    """
    Ensure tables exist for topics/topic_contents.
    For CLI use; FastAPI app will also call create_all on startup.
    """
    # Import models so SQLAlchemy sees them
    from app.models import topic as topic_models  # noqa: F401

    Base.metadata.create_all(bind=engine)


# ─────────────────────────────────────────────────────────
# TOPICS (copy of your Flutter Constants.allTopics keys)
# Just mirror the SAME strings here. Emojis are optional but nice.
# ─────────────────────────────────────────────────────────

TOPICS_TO_EMOJI: Dict[str, str] = {
    "Indian Astrology": "🔮",
    "Cinema": "🎬",
    "Jokes": "💹",
    "Health tips": "💊",
    "Ancient Greece": "🧬",
    "Ancient Philosophy": "🏛️",
    "Universe": "🐠",
    "Beauty": "💅",
    "Film Theory": "🎞️",
    "Lifestyle": "🛋️",
    "Artificial Intelligence": "🤖",
    "Medieval History": "🛡️",
    "Do you know?": "❓",
    "Theater Arts": "🎭",
    "Ancient India": "🪷",
    "Ramayana": "🧠",
    "Mahabharatha": "💰",
    "Lord Narasimha": "🚨",
    "Lord Krishna": "🏗️",
    "Lord Shiva": "🧪",
    "Facts about Jesus": "⚖️",
    "Games": "🎮",
    "Carnatic Music": "🎻",
    "Mythology": "🐉",
    "Ancient Scotland": "🏛️",
    "Religions of the world": "🕉️",
    "Real Ghost stories": "🌱",
    "Religious Studies": "📿",
    "Cooking": "🍳",
    "Quiz": "❓",
    "How-to": "🧰",
    "Caste system in India": "🪔",
    "Himalayan adventure": "🏔️",
    "The Evolution of Bollywood Music": "🎶",
    "The Legacy of Amitabh Bachchan": "🎬",
    "Deepika Padukone's Global Influence": "✨",
    "The Rise of South Indian Action Heroes": "💥",
    "Rajinikanth's Cult Status in Tamil Nadu": "🌟",
    "The Golden Age of Hindi Cinema (1940s-60s)": "📽️",
    "Impact of Regional Film Industries (Marathi/Bengali)": "🎞️",
    "The Iconic Villains of Indian Movies": "😈",
    "Favorite Film Dialogues and their Writers": "💬",
    "The Power of the Masala Film Genre": "🍿",
    "Mughal-E-Azam as a Cinematic Masterpiece": "👑",
    "The Success of Biopics on Indian Sportsmen": "🏅",
    "Iconic Heroines of the 90s (Madhuri/Sridevi)": "💃",
    "The Role of Dance Masters (Saroj Khan/Prabhudeva)": "🩰",
    "The Shift to OTT Platforms and Web Series": "📱",
    "Indie Cinema and New Wave Directors": "🎥",
    "The Business of Celebrity Endorsements": "💲",
    "Aamir Khan's Method Acting Style": "🤔",
    "Priyanka Chopra's Hollywood Journey": "🌎",
    "The Making of a Blockbuster South Indian Film": "₹",
    "Lessons from the Bhagavad Gita": "🕉️",
    "The Many Versions of the Ramayana": "🏹",
    "The Complex Characters of the Mahabharata": "⚔️",
    "Stories of Lord Krishna's Childhood": "🧈",
    "The Strength and Devotion of Goddess Durga": "🔱",
    "The Symbolism of Hanuman's Loyalty": "💪",
    "Ganesh's Importance in New Beginnings": "🐘",
    "Tales from the Puranas and Scriptures": "📖",
    "The Role of Guru in Ancient Indian Education": "🧑‍🏫",
    "The Philosophy of Karma and Dharma": "🙏",
    "The Mystery of Saraswati River's Existence": "🌊",
    "The Epic of Shiva and Sati/Parvati": "🗻",
    "Significance of the Upanishads": "💡",
    "The Great King Bali and Onam Festival": "🌾",
    "The Astrological Importance of Navagraha (Nine Planets)": "🪐",
    "The Unification of India by Chandragupta Maurya": "🦁",
    "Ashoka's Transformation after Kalinga War": "🕊️",
    "The Glory of the Gupta Empire (Golden Age)": "🪙",
    "The Naval Power of the Chola Dynasty": "🚢",
    "The Vijayanagara Empire and Krishnadevaraya": "🏰",
    "Shivaji Maharaj and Maratha Guerrilla Tactics": "🚩",
    "The Administration of Akbar the Great": "🕌",
    "The Rise and Fall of the Mughal Empire": "👑",
    "The Life of Rani Lakshmibai (1857 Revolt)": "🐎",
    "The Battle of Panipat's Turning Points": "🛡️",
    "The Planning of Mohenjo-Daro & Harappa": "🧱",
    "The Legacy of Tipu Sultan of Mysore": "🐅",
    "The Impact of the British East India Company": "🇬🇧",
    "Maharana Pratap's Resistance in Mewar": "🏞️",
    "The Splendour of the Hyderabad Nizams": "💎",
    "The Great Famine of Bengal History": "🍚",
    "The Partition of India and its Human Cost": "💔",
    "The Significance of the Salt Satyagraha": "🧂",
    "Key Leaders of the Freedom Struggle": "✊",
    "The Formation of the Indian Constitution": "✍️",
    "The Beauty and Origin of Sanskrit Language": "Sk​",
    "The Rich History of Tamil as a Classical Language": "🖋️",
    "The Global Reach of Hindi Language": "🗣️",
    "The Literary Tradition of Bengali (Tagore)": "📚",
    "The Melody of Telugu in Cinema": "🎤",
    "The Poetry and Scripts of Urdu": "📜",
    "The Importance of English in Indian Education": "🎓",
    "The Diversity of the Dravidian Language Family": "🗺️",
    "The Charm of Punjabi Folk Songs": "🥁",
    "Mastering the Devanagari Script": "✍️",
    "The Writers and Poets of Marathi Literature": "📝",
    "The Role of Language in State Formation": "📢",
    "The Influence of Konkani Culture and Dialect": "🥥",
    "Famous Works by Premchand (Hindi/Urdu)": "👨‍🦱",
    "The Digital Future of Indian Languages on the Internet": "🌐",
    "The Glory of the 1983 Cricket World Cup Win": "🏆",
    "Neeraj Chopra and Javelin's Rise": "🎯",
    "The Hockey Wizard Dhyan Chand's Legacy": "🏑",
    "The Evolution of the IPL Franchise Model": "🏏",
    "India's Success in Badminton (Sindhu/Gopichand)": "🏸",
    "The Traditional Indian Sport of Kabaddi": "🤼",
    "The History of Wrestling (Kushti) in India": "🤼‍♂️",
    "The Golden Era of Indian Football": "⚽",
    "India's Performance at the Olympics Journey": "🥇",
    "The Rise of Chess Grandmasters in India": "♟️",
    "The Life of Sachin Tendulkar (The God of Cricket)": "🙏",
    "MS Dhoni's Captaincy and Coolness": "😎",
    "The Story of the Great Athlete P. T. Usha": "🏃‍♀️",
    "The Achievements of the Women's Cricket Team": "👩‍🎤",
    "The Ancient Martial Art of Kalaripayattu": "🥋",
    "Promoting Rural Sports and Talent": "🌾",
    "The Business of Pro Kabaddi League": "💼",
    "The Success of Indian Shooters in Global Events": "🔫",
    "The Thrill of Formula Racing in India": "🏎️",
    "The Importance of Sports in National Integration": "🤝",
    "Understanding Aadhaar and Digital ID": "🆔",
    "Making the most of PM Kisan Schemes": "🧑‍🌾",
    "Basics of Mutual Fund SIPs": "📈",
    "How to Apply for a Passport Online": "🛂",
    "The Future of UPI Payments": "💳",
    "Simple Home Budgeting Tips": "💵",
    "Government Housing Schemes (PMAY)": "🏡",
    "The Importance of a Credit Score": "⭐",
    "Dealing with Daily Traffic Issues": "🚗",
    "Understanding Online Scams and Fraud": "🔒",
    "History of Indian Cricket": "🏏",
    "History of Indian Hockey": "🏑",
    "History of Indian Football": "⚽",
    "History of Indian Badminton": "🏸",
    "History of Indian Kabaddi": "🤼",
    "History of Indian Wrestling": "🤼‍♂️",
    "History of Indian Chess": "♟️",
    "History of Indian Boxing": "🥊",
    "History of Indian Athletics": "🏃",
    "History of Indian Shooting": "🎯",
    "History of Indian Tennis": "🎾",
    "History of Indian Table Tennis": "🏓",
    "History of Indian Weightlifting": "🏋️",
    "History of Indian Archery": "🏹",
    "History of Indian Golf": "⛳",
    "History of Indian Swimming": "🏊",
    "History of Indian Motorsports": "🏎️",
    "History of Indian Volleyball": "🏐",
    "History of Indian Squash": "🎾",
    "History of Indian Fencing": "🤺",
    "Rajinikanth": "👑",
    "Chiranjeevi": "🦁",
    "Mohanlal": "🎭",
    "Puneeth Rajkumar": "✨",
    "Kamal Haasan": "🎬",
    "N. T. Rama Rao": "🔥",
    "Mammootty": "🐘",
    "Yash": "💣",
    "Vijay": "🐐",
    "Prabhas": "🏹",
    "MGR": "🌟",
    "Sivaji": "🥇",
    "Prem Nazir": "🌹",
    "Vishnuvaradhan": "🕊️",
    "Nageswara Rao": "🎤",
    "Ajith": "🏍️",
    "Shiva Rajkumar": "⚡",
    "R. Madhavan, The Romantic Next-Door Hero": "🎸",
    "Dhanush, The Versatile National Award Winner": "✍️",
    "Jagapathi Babu, Prolific Lead to Character Actor (Telugu)": "💼",
    "Biju Menon, The Popular 'Common Man' (Malayalam)": "☕",
    "Srikanth, The Consistent Family Hero (Telugu)": "🏠",
    "Jayasurya, Versatile & Critically Acclaimed (Malayalam)": "🎭",
    "Upendra, The Rebel Star (Kannada)": "😎",
    "Suriya, Character-Driven & Socially Conscious Roles": "☀️",
    "Prashanth, Popular Lead in 90s Romantic Hits (Tamil)": "💘",
    "Allari Naresh, The Go-To Comedy Star (Telugu)": "😂",
    "Karthi, The Rural and Action Hero (Tamil)": "🚜",
    "Siddharth, The Boy-Next-Door and Dubbing Star": "📚",
    "Prithviraj Sukumaran, Multifaceted Actor-Director (Malayalam)": "🎥",
    "Venkatesh, The Victory Star (Reliable in family and remake films)": "👨‍🦳",
    "Arvind Swamy, The Reserved Romantic Lead": "🌹",
    "Nayanthara": "⭐",
    "Anushka Shetty": "🏹",
    "Samantha Ruth Prabhu": "🦋",
    "Trisha Krishnan": "💖",
    "Keerthy Suresh": "🏆",
    "Kajal Aggarwal": "✨",
    "Tamannaah Bhatia": "🥛",
    "Rashmika Mandanna": "😊",
    "Sai Pallavi": "💃",
    "Pooja Hegde": "🌸",
    "Shriya Saran": "🕊️",
    "Jyothika": "💡",
    "Savitri": "🥇",
    "Sridevi": "🎬",
    "Aishwarya Rai": "👑",
    "Savitri, The Tragedy Queen of South Indian Cinema (1950s)": "🎭",
    "Padmini, The Natiya Peroli (1950s)": "🩰",
    "Vyjayanthimala, The First Female Superstar (1950s)": "👑",
    "Madhubala, The Venus of Indian Cinema (1950s)": "❤️",
    "J. Jayalalithaa, The Queen of Tamil Cinema (1960s)": "🌟",
    "Waheeda Rehman, The Evergreen Classic (1960s)": "🕊️",
    "Sharmila Tagore, The Glamour Icon (1960s)": "🦋",
    "Hema Malini, The Dream Girl (1970s)": "💖",
    "Sridevi, India's First Female Megastar (1970s)": "💫",
    "Rekha, The Epitome of Glamour and Versatility (1970s)": "✨",
    "Jaya Prada, The Graceful Actress (1970s)": "🌸",
    "Madhuri Dixit, The Dancing Queen (1980s)": "💃",
    "Vijayashanti, The Action Queen (1980s)": "🛡️",
    "Meenakshi Seshadri, The Damini Star (1980s)": "🎤",
    "Soundarya, The Natural Performer (1990s)": "🌱",
    "Kajol, The Expressive Romantic Heroine (1990s)": "😊",
    "Raveena Tandon, The Sensational Star (1990s)": "⚡",
    "Genelia D'Souza, Bubbly and Youthful Roles": "🍬",
    "Bhavana, Consistent Malayalam/Kannada Lead": "🏞️",
    "Andrea Jeremiah, Singer and Strong Character Actress": "🎤",
    "Charmi Kaur, Glamour Roles in Telugu Cinema": "🍾",
    "Shriya Reddy, Noted for Character and Negative Roles": "🔪",
    "Vedhika, Consistent Tamil and Malayalam Performer": "🎨",
    "Sonia Agarwal, Key Roles in Early 2000s Hits": "💔",
    "Lakshmi Menon, Known for Traditional/Village Roles": "🌾",
    "Nithya Menen, Critically Acclaimed Performance Focus": "🧠",
    "Aarthi Agarwal, Popular but Brief Telugu Stardom": "🌟",
    "Meena, Child Artist to Lead": "👶",
    "Priyamani, National Award Winner, Versatile Roles": "🏅",
    "Anjali, Known for Realistic and Intense Roles": "🔥",
    "Meena, Epitome of the Traditional Heroine": "🏡",
    "Samyuktha Varma, Malayalam's Homely Star": "🏞️",
    "Devayani, Queen of Family-Oriented Roles": "👨‍👩‍👧‍👦",
    "Revathi, Known for Intense Yet Homely Characters": "👁️",
    "Sneha, The Smiling Actress in Family Dramas": "😊",
    "Suhasini, Versatile Actress in Natural Roles": "📚"
}


ALL_TOPICS: List[str] = list(TOPICS_TO_EMOJI.keys())


# ─────────────────────────────────────────────────────────
# GEMINI CLIENT
# ─────────────────────────────────────────────────────────

def _clean_gemini_text(text: str) -> str:
    """Mimic your Dart _cleanResponseText: trim and strip ``` blocks."""
    clean = text.strip()
    if clean.startswith("```json"):
        clean = clean[7:].strip()
    elif clean.startswith("```"):
        clean = clean[3:].strip()
    if clean.endswith("```"):
        clean = clean[:-3].strip()
    return clean


def call_gemini_for_topic(topic: str, count: int = FACTS_PER_TOPIC) -> str:
    """
    Call Gemini and return raw markdown text with '### Fact X:' sections.
    """
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not set")

    url = f"{GEMINI_BASE_URL}/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"

    prompt = (
        f"Provide exactly {count} diverse, fun, and interesting facts about {topic}. "
        "IMPORTANT: Start each fact with '### Fact X:' followed directly by an emoji and then the content. "
        "Each fact should be concise (1-3 sentences), engaging, and include at least one emoji. "
        "Use markdown formatting with bullets and short paragraphs. "
        "DO NOT include any introductory text or header. "
        "DO NOT say 'Here are 20 facts about...' - just start with the first fact immediately. "
        "Format example: '### Fact 1: 🎭 Shakespeare wrote 37 plays...' "
        "Make all facts unique, interesting, and visually appealing with emojis."
    )

    body = {
        "contents": [
            {
                "parts": [
                    {"text": f"Topic: {topic}"},
                    {"text": f"user: {prompt}"},
                ]
            }
        ]
    }

    resp = requests.post(url, json=body, timeout=90)
    if resp.status_code != 200:
        raise RuntimeError(
            f"Gemini API error ({resp.status_code}): {resp.text[:300]}"
        )

    data = resp.json()
    try:
        text = data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError):
        raise RuntimeError(f"Unexpected Gemini response: {data}")

    return _clean_gemini_text(text)


# ─────────────────────────────────────────────────────────
# PARSING (same idea as your Flutter ContentScreen)
# ─────────────────────────────────────────────────────────

INTRO_PATTERNS = [
    r"^Here are",
    r"^Here is",
    r"^Below are",
    r"^I will provide",
    r"^Here's",
    r"^About \w+:",
    r"^\d+ (diverse|fun|interesting) facts",
    r"^Let me share",
]


def _is_intro_text(text: str) -> bool:
    t = text.strip()
    if len(t) < 30:
        return True
    for pattern in INTRO_PATTERNS:
        if re.search(pattern, t, flags=re.IGNORECASE):
            return True
    return False


def parse_facts(raw_text: str, expected_count: int = FACTS_PER_TOPIC) -> List[str]:
    """
    Parse Gemini markdown into a list of fact strings (without '### Fact X:' prefix),
    following the same logic as your Dart _parseFacts.
    """
    facts: List[str] = []

    cleaned = raw_text.strip()
    # remove some intros
    cleaned = re.sub(
        r"^(Here are|Here are \d+|I will provide|Below are).*?(\n|\r\n?)",
        "",
        cleaned,
        flags=re.IGNORECASE | re.MULTILINE,
    ).strip()

    # primary split: "### Fact X:"
    pattern = re.compile(r"###\s*Fact\s*\d+:", flags=re.IGNORECASE)
    parts = pattern.split(cleaned)

    for part in parts:
        segment = part.strip()
        if _is_intro_text(segment):
            continue
        if segment and len(segment) > 10 and len(facts) < expected_count:
            facts.append(segment)

    # fallback: split by blank lines, then strip "Fact X:" prefix
    if len(facts) < 3:
        facts.clear()
        for part in re.split(r"\n\s*\n", cleaned):
            segment = part.strip()
            if (
                segment
                and len(segment) > 10
                and not _is_intro_text(segment)
                and len(facts) < expected_count
            ):
                segment = re.sub(
                    r"^(?:###\s*)?Fact\s*\d+:\s*",
                    "",
                    segment,
                    flags=re.IGNORECASE,
                )
                facts.append(segment)

    if not facts:
        facts.append(cleaned)

    if len(facts) > expected_count:
        facts = facts[:expected_count]

    return facts


# ─────────────────────────────────────────────────────────
# PUBLIC SERVICE FUNCTIONS
# ─────────────────────────────────────────────────────────

def load_content_for_topic(
    db: Session,
    topic_name: str,
    emoji: Optional[str],
    force_reload: bool = False,
):
    """
    One topic:
      - ensure Topic row exists
      - if not loaded or force_reload=True, call Gemini
      - parse 20 pieces, store in topic_contents
      - flag is_content_loaded + content_loaded_at
    """
    repo = TopicRepository(db)
    topic = repo.get_or_create_topic(topic_name, emoji)

    if topic.is_content_loaded and not force_reload:
        print(f"⏭  Topic already loaded, skipping: {topic_name!r}")
        return topic

    print(f"⚙️  Loading content for topic: {topic_name!r}")
    raw_text = call_gemini_for_topic(topic_name, FACTS_PER_TOPIC)
    facts = parse_facts(raw_text, FACTS_PER_TOPIC)

    print(f"   ↳ Parsed {len(facts)} facts for topic {topic_name!r}")
    topic = repo.replace_contents(topic, facts)
    print(f"✅ Stored {len(facts)} contents for topic {topic_name!r}")
    return topic


def load_all_topics(
    force_reload: bool = False,
    sleep_seconds: float = 3.0,
):
    """
    CLI helper: iterate all topics and load content for each.
    """
    init_db()

    from datetime import datetime as dt

    with SessionLocal() as db:
        repo = TopicRepository(db)
        total = len(TOPICS_TO_EMOJI)
        processed = 0
        errors: List[str] = []

        for i, (name, emoji) in enumerate(TOPICS_TO_EMOJI.items(), start=1):
            print(f"\n====== [{i}/{total}] Topic: {name} ======")
            try:
                load_content_for_topic(db, name, emoji, force_reload=force_reload)
                processed += 1
            except Exception as ex:
                db.rollback()
                msg = f"{name}: {ex}"
                print(f"❌ Error while loading topic {name!r}: {ex}")
                errors.append(msg)
            time.sleep(sleep_seconds)

        print(
            f"\nDone at {dt.now(timezone.utc).isoformat()}. "
            f"Processed={processed}, errors={len(errors)}"
        )
        if errors:
            print("Errors:")
            for e in errors:
                print(" -", e)


# ─────────────────────────────────────────────────────────
# CLI ENTRYPOINT (optional)
# ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    force = "--force" in sys.argv or "-f" in sys.argv
    print(f"🚀 Starting content loader (force_reload={force})")
    load_all_topics(force_reload=force)
    print("🎉 Done.")