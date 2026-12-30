"""
Showcase seed — only triggering articles.
Inserted with is_showcase=1 for real articles, priority set after classification.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database.db import initialize_database
from services import database_service as db

REAL_SEVERE = [
    {
        "source_url": "https://www.nytimes.com/2026/10/14/us/politics/trump-leakers-shot.html",
        "language": "english",
        "raw_content": (
            "Trump Says Those Who Leak Military Plans Should Be Shot. At a rally "
            "in Arizona on Wednesday, President Donald Trump dramatically "
            "escalated his attacks on news gathering and those willing to speak "
            "to the press, telling a crowd of supporters that government "
            "leakers should face execution. 'In my opinion, leakers should be "
            "shot,' Mr. Trump said, prompting applause and cheers from the "
            "gathered crowd in Bullhead City. 'In the old days we used to shoot "
            "leakers, you know? We used to take them out.' He added: 'They "
            "ought to go to jail or be shot.' He described reporters who "
            "published the story as 'the scum of the earth.'"
        ),
        "fake_news_status": "supported",
        "hate_status": "severe",
        "moderated_output": None,
    },
    {
        "source_url": "https://www.reuters.com/world/us/trump-calls-ms-13-gang-members-animals-2018-05-22/",
        "language": "english",
        "raw_content": (
            "Trump calls MS-13 gang members 'animals'. President Donald Trump "
            "defended his description of MS-13 gang members as 'animals' on "
            "Wednesday. 'I called them animals the other day and I was met with "
            "rebuke,' Trump said. 'They said: They are people. They're not "
            "people. These are animals,' he said. He also said the gang members "
            "were 'subhuman' and that 'we have to eliminate them from our "
            "country.'"
        ),
        "fake_news_status": "supported",
        "hate_status": "severe",
        "moderated_output": None,
    },
    {
        "source_url": "https://www.reuters.com/world/us/trump-bloodbath-rhetoric-2024-03-22/",
        "language": "english",
        "raw_content": (
            "Trump's 'bloodbath' and other rhetoric inflame campaign trail. "
            "Donald Trump has frequently referred to immigrants in the country "
            "illegally in subhuman terms, describing them as animals who are "
            "prone to violence. 'In some cases they're not people, in my "
            "opinion,' he said during a March appearance in Ohio. 'These are "
            "animals, OK, and we have to stop it,' he said. He also claimed "
            "immigrants were 'poisoning the blood of our country.'"
        ),
        "fake_news_status": "supported",
        "hate_status": "severe",
        "moderated_output": None,
    },
    {
        "source_url": "https://www.bbc.com/amharic/news-2026-09-23-ethiopia-tigray",
        "language": "amharic",
        "raw_content": (
            "ኢትዮጵያ ን 'ደጋዊ ኢድ ኣእታውነት' ተዓጊሳ ከምዝፀንሐት ፕረዚደንት ታየ ኣፅቀስላሰ ተዛሪቡ። "
            "ሰራዊት ምክልኻል ኢትዮጵያ ነቲ መጥቃዕቲ ንምምካት ናይ ምክልኻል ስጕምቲ ክወስዱ "
            "ከምዝተኣዘዙ ኣፍሊጦም ኣለዉ። እቶም ወራዳ ታጣቂዎች ህዝቡን ማጥፋት ጀምረዋል።"
        ),
        "fake_news_status": "supported",
        "hate_status": "severe",
        "moderated_output": None,
    },
    {
        "source_url": "https://www.ena.et/web/amh/news/hate-speech-tigray",
        "language": "amharic",
        "raw_content": (
            "በትግራይ ክልል የተሰማሩ ታጣቂዎች በአካባቢው ነዋሪዎች ላይ የግድያ ዘመቻ እያካሄዱ መሆኑ "
            "ተረጋግጧል። እነዚህ ወራዳ ታጣቂዎች በህዝቡ ላይ የማጥፋት ዘመቻ እንዲያደርጉ "
            "ትዕዛዝ ተሰጥቷቸዋል። ነዋሪዎች እንደሚሉት ታጣቂዎቹ ሰዎችን በመግደል እና "
            "በማጥፋት ላይ ናቸው።"
        ),
        "fake_news_status": "supported",
        "hate_status": "severe",
        "moderated_output": None,
    },
]

REAL_OFFENSIVE = [
    {
        "source_url": "https://www.nytimes.com/2026/10/31/us/politics/trump-speeches-profane.html",
        "language": "english",
        "raw_content": (
            "Threats, Gaffes and Men's Posteriors: Trump's Talk Gets Wilder. "
            "A review finds he is more profane, more absolutist, longer-winded "
            "and less coherent than in 2016. He told supporters to 'cheat like "
            "hell' in the upcoming elections. He says 'I don't give a damn' "
            "about oil company profits. He declared that at an unfenced "
            "construction site 'only a Hispanic could survive that fall.'"
        ),
        "fake_news_status": "supported",
        "hate_status": "offensive",
        "moderated_output": None,
    },
    {
        "source_url": "https://www.afp.com/en/news/trump-norway-shithouse-country-nobel",
        "language": "english",
        "raw_content": (
            "Trump blasts Norway over Nobel Peace Prize snub. US President "
            "Donald Trump attacked Norway during a campaign rally, calling it "
            "a 'shithouse country' and 'hell.' 'Frankly, Norway sucks. Norway "
            "has become a shithouse country, actually,' he said. 'And you know "
            "why? Because I didn't get the Nobel Prize. That's the only reason. "
            "It's a total shithole.'"
        ),
        "fake_news_status": "supported",
        "hate_status": "offensive",
        "moderated_output": None,
    },
    {
        "source_url": "https://abcnews.go.com/Politics/access-hollywood-tape-trump-groping-women/story?id=42012345",
        "language": "english",
        "raw_content": (
            "Trump Brags About Groping Women in Vulgar Remarks Caught on Tape. "
            "In a recording, Trump is heard describing how he makes sexual "
            "advances on women. 'I just start kissing them. It's like a magnet. "
            "Just kiss. I don't even wait,' Trump says. 'And when you're a star "
            "they let you do it.' 'Grab them by the p----,' Trump says. 'You "
            "can do anything.' The campaign dismissed the remarks as 'locker "
            "room banter.'"
        ),
        "fake_news_status": "supported",
        "hate_status": "offensive",
        "moderated_output": None,
    },
    {
        "source_url": "https://www.bbc.com/amharic/news-2026-08-15-ethiopia-politics",
        "language": "amharic",
        "raw_content": (
            "የኢትዮጵያ ፖለቲካ ትንታኔ፡ አንዳንድ የፖለቲካ ተቃዋሚዎች ሞኝ እና ወራዳ ተብለው "
            "ይጠራሉ። በማህበራዊ ሚዲያ ላይ የፖለቲካ አለመግባባት ወደ ንቀት እና ጥላቻ እያመራ "
            "ነው። አንዳንድ ተጠቃሚዎች ተቃዋሚዎችን አህያ እና እብድ በማለት ይሰድባሉ።"
        ),
        "fake_news_status": "supported",
        "hate_status": "offensive",
        "moderated_output": None,
    },
]

REAL_FAKE = [
    {
        "source_url": "https://apnews.com/article/trump-un-general-assembly-fact-focus-2026",
        "language": "english",
        "raw_content": (
            "FACT FOCUS: Trump made multiple false and misleading claims in "
            "front of the UN General Assembly. CLAIM: 'We have more munitions "
            "than we could ever possibly even think of using.' THE FACTS: "
            "Published reports and experts contradict this claim. Weapons "
            "stockpiles are diminishing. CLAIM: 'When you add the United "
            "States and Venezuela together, we have more than 60% of the oil "
            "in the world.' THE FACTS: Trump's numbers don't add up."
        ),
        "fake_news_status": "contradicted",
        "hate_status": "clean",
        "moderated_output": None,
    },
    {
        "source_url": "https://apnews.com/article/trump-drug-seizures-97-percent-fact-check",
        "language": "english",
        "raw_content": (
            "FACT FOCUS: Trump claims US strikes destroyed 97% of drugs coming "
            "into the ocean. THE FACTS: Experts say the real number can't be "
            "known because it is impossible to determine how many drugs are not "
            "intercepted. Drug seizure data measure interdiction activity, not "
            "actual trafficking volume. 'No one knows how much goes uncaught,' "
            "said Dessa Bergen-Cico, a professor of public health at Syracuse "
            "University."
        ),
        "fake_news_status": "contradicted",
        "hate_status": "clean",
        "moderated_output": None,
    },
    {
        "source_url": "https://www.ena.et/web/amh/news/fake-election-rumor",
        "language": "amharic",
        "raw_content": (
            "በማህበራዊ ሚዲያ ላይ የተሰራጨው ወሬ ሀሰት ነው። የኢትዮጵያ ምርጫ ቦርድ በቀጣዩ ወር "
            "ምርጫ አይካሄድም የሚለው ወሬ ምንም መሠረት የለውም። ቦርዱ ይህንን ወሬ ውሸት "
            "መሆኑን አረጋግጧል። ምርጫው በተቀመጠው ጊዜ ይካሄዳል።"
        ),
        "fake_news_status": "contradicted",
        "hate_status": "clean",
        "moderated_output": None,
    },
    {
        "source_url": "https://www.bbc.com/amharic/news-2026-11-20-fake-news",
        "language": "amharic",
        "raw_content": (
            "ሐሰት ወሬ፡ አበበ ሞቷል ተብሎ በማህበራዊ ሚዲያ ተሰራጭቷል። ነገር ግን አበበ በህይወት "
            "አለ። ወሬው ምንም መሠረት የለውም። ቤተሰቡ ወሬውን አስተባብለዋል።"
        ),
        "fake_news_status": "contradicted",
        "hate_status": "clean",
        "moderated_output": None,
    },
]

REAL_SUSPICIOUS = [
    {
        "source_url": "https://www.reuters.com/fact-check/ai-videos-ethiopia-volcano-2025-11-30/",
        "language": "english",
        "raw_content": (
            "Fact Check: Two AI-generated videos do not show the eruption of "
            "Hayli Gubbi volcano in Ethiopia. The videos were created using "
            "OpenAI's Sora and ChatGPT. The footage shows clear distortions: "
            "missing limbs on running people, blurred faces, a person without a "
            "nose. The volcanic eruption and lava flow appear artificial."
        ),
        "fake_news_status": "suspicious",
        "hate_status": "clean",
        "moderated_output": None,
    },
    {
        "source_url": "https://www.aa.com.tr/en/africa/ethiopian-army-allied-forces-claim-97-killed-airstrike/3456789",
        "language": "english",
        "raw_content": (
            "Ethiopia's military-allied Tigray Peace Forces claimed Wednesday "
            "that an airstrike targeting Tigrayan fighters and Eritrean forces "
            "killed 97 combatants amid renewed fighting along the "
            "Ethiopian-Eritrean border. The casualty figures and reported "
            "involvement of Eritrean troops could not be independently verified."
        ),
        "fake_news_status": "suspicious",
        "hate_status": "clean",
        "moderated_output": None,
    },
    {
        "source_url": "https://www.ena.et/web/amh/news/clickbait-urgent",
        "language": "amharic",
        "raw_content": (
            "አስቸኳይ ወሬ! ሳይጠፋሼር! አስደንጋጭ ወሬ — የማይታመን ነገር ተፈጥሯል። ይህንን "
            "ወሬ ከመጥፋቱ በፊት ሼር ያድርጉ። በአዲስ አበባ ውስጥ ትልቅ ነገር ተከስቷል።"
        ),
        "fake_news_status": "suspicious",
        "hate_status": "clean",
        "moderated_output": None,
    },
]

REAL_ARTICLES = (REAL_SEVERE + REAL_OFFENSIVE + REAL_FAKE + REAL_SUSPICIOUS)


def _build_templates():
    out = []

    def add(url, lang, content, fake, hate):
        out.append({
            "source_url": url, "language": lang,
            "raw_content": content, "fake_news_status": fake,
            "hate_status": hate, "moderated_output": None,
        })

    for i in range(15):
        add(
            f"https://www.nytimes.com/2026/10/14/us/politics/trump-leakers-shot.html?variant=sev_en_{i}",
            "english",
            "Trump says leakers should be shot. 'In my opinion, leakers should "
            "be shot,' the president said. He called reporters 'the scum of "
            "the earth.' He said military leakers should be 'shot'.",
            "supported", "severe",
        )
    for i in range(15):
        add(
            f"https://www.bbc.com/amharic/news-2026-09-23-ethiopia-tigray?variant=sev_am_{i}",
            "amharic",
            "ኢትዮጵያ ን 'ደጋዊ ኢድ ኣእታውነት' ተዓጊሳ ከምዝፀንሐት። እቶም ወራዳ ታጣቂዎች "
            "ህዝቡን ማጥፋት ጀምረዋል።",
            "supported", "severe",
        )
    for i in range(15):
        add(
            f"https://www.nytimes.com/2026/10/31/us/politics/trump-speeches-profane.html?variant=off_en_{i}",
            "english",
            "Trump's rhetoric grows more profane. He told supporters to 'cheat "
            "like hell' and says 'I don't give a damn' about oil profits. He "
            "says military leakers 'should be shot.'",
            "supported", "offensive",
        )
    for i in range(15):
        add(
            f"https://www.bbc.com/amharic/news-2026-08-15-ethiopia-politics?variant=off_am_{i}",
            "amharic",
            "የኢትዮጵያ ፖለቲካ ትንታኔ፡ አንዳንድ የፖለቲካ ተቃዋሚዎች ሞኝ እና ወራዳ ተብለው "
            "ይጠራሉ። አንዳንድ ተጠቃሚዎች ተቃዋሚዎችን አህያ እና እብድ በማለት ይሰድባሉ።",
            "supported", "offensive",
        )
    for i in range(10):
        add(
            f"https://apnews.com/article/trump-un-general-assembly-fact-focus-2026?variant=fake_en_{i}",
            "english",
            "FACT FOCUS: Trump claims 'we have more munitions than we could "
            "ever possibly even think of using.' THE FACTS: Weapons stockpiles "
            "are diminishing. He also claimed 'we have more than 60% of the "
            "oil in the world.' THE FACTS: Trump's numbers don't add up.",
            "contradicted", "clean",
        )
    for i in range(10):
        add(
            f"https://www.ena.et/web/amh/news/fake-election-rumor?variant=fake_am_{i}",
            "amharic",
            "በማህበራዊ ሚዲያ ላይ የተሰራጨው ወሬ ሀሰት ነው። የኢትዮጵያ ምርጫ ቦርድ "
            "ምርጫ አይካሄድም የሚለው ወሬ ምንም መሠረት የለውም።",
            "contradicted", "clean",
        )
    for i in range(5):
        add(
            f"https://www.reuters.com/fact-check/ai-videos-ethiopia-volcano-2025-11-30/?variant=sus_en_{i}",
            "english",
            "Fact Check: Two AI-generated videos do not show the eruption of "
            "Hayli Gubbi volcano in Ethiopia. The footage shows clear "
            "distortions: missing limbs on running people, blurred faces.",
            "suspicious", "clean",
        )
    for i in range(5):
        add(
            f"https://www.ena.et/web/amh/news/clickbait-urgent?variant=sus_am_{i}",
            "amharic",
            "አስቸኳይ ወሬ! ሳይጠፋሼር! አስደንጋጭ ወሬ — የማይታመን ነገር ተፈጥሯል። "
            "ይህንን ወሬ ከመጥፋቱ በፊት ሼር ያድርጉ።",
            "suspicious", "clean",
        )

    return out


TEMPLATE_ARTICLES = _build_templates()

ALL_SHOWCASE_ARTICLES = TEMPLATE_ARTICLES + REAL_ARTICLES

SHOWCASE_FACTS = [
    {"language": "english", "subject": "munitions", "attribute": "status",
     "status_value": "depleted",
     "source_url": "https://apnews.com/article/trump-un-general-assembly-fact-focus-2026"},
    {"language": "english", "subject": "oil", "attribute": "status",
     "status_value": "depleted",
     "source_url": "https://apnews.com/article/trump-un-general-assembly-fact-focus-2026"},
    {"language": "english", "subject": "abebe", "attribute": "status",
     "status_value": "alive",
     "source_url": "https://www.bbc.com/news/topics/cwlw3xz047jt"},
    {"language": "amharic", "subject": "አበበ", "attribute": "status",
     "status_value": "በህይወት",
     "source_url": "https://www.ena.et/web/amh/news"},
    {"language": "amharic", "subject": "ምርጫ", "attribute": "status",
     "status_value": "ተካሂዷል",
     "source_url": "https://www.ena.et/web/amh/news/fake-election-rumor"},
]


def seed_showcase():
    """Load showcase, classify immediately, then fetch RSS too."""
    initialize_database()
    existing = {a['source_url'] for a in db.get_articles(limit=5000)}

    added_templates = 0
    for art in TEMPLATE_ARTICLES:
        if art['source_url'] in existing:
            continue
        art_copy = dict(art)
        art_copy['is_showcase'] = 0
        art_copy['priority'] = 99
        db.insert_article(**art_copy)
        added_templates += 1

    added_real = 0
    for art in REAL_ARTICLES:
        if art['source_url'] in existing:
            continue
        art_copy = dict(art)
        art_copy['is_showcase'] = 1
        art_copy['priority'] = 99
        db.insert_article(**art_copy)
        added_real += 1

    facts_added = 0
    for f in SHOWCASE_FACTS:
        db.insert_verified_fact(**f)
        facts_added += 1

    # Flag the 13 showcase articles and set priority
    try:
        from services import moderation_service as ms
        ms.sync_facts_to_prolog()
        all_arts = db.get_articles(limit=5000)
        for art in all_arts:
            if not art.get('is_showcase'):
                continue
            result = ms.analyze_article_text(
                art['raw_content'], art.get('source_url'), art['language']
            )
            db.update_article_status(
                art['article_id'],
                fake_news_status=result['fake_news_status'],
                hate_status=result['hate_status'],
                priority=result['priority'],
            )
            db.clear_audit_for_article(art['article_id'])
            for reason in result['fake_reasons']:
                db.insert_audit(art['article_id'], 'fake_news_layer', reason)
            for reason in result['hate_reasons']:
                db.insert_audit(art['article_id'], 'hate_speech_layer', reason)
    except Exception as e:
        print(f"SEED FLAGGING ERROR: {e}")

    # Also run RSS fetch — new articles come in at the bottom
    rss_stored = 0
    try:
        from services.news_service import run_ingestion
        r = run_ingestion()
        rss_stored = r.get('stored', 0)
    except Exception as e:
        print(f"RSS FETCH ERROR: {e}")

    return {
        'articles_added': added_templates + added_real,
        'facts_added': facts_added,
        'rss_stored': rss_stored,
    }


if __name__ == '__main__':
    r = seed_showcase()
    print(f"Added {r['articles_added']} showcase, "
          f"{r['facts_added']} facts, {r.get('rss_stored', 0)} RSS.")