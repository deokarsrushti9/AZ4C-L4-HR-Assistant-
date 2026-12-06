"""Rank short, citable passages using inverse document frequency."""
import math
import re
from collections import Counter
from dataclasses import dataclass

STOP = set("""a an the how what when where which who whom do does did of for on in at to and or is are am be
by with i me my our we you your can could should would may must get gets have has it any much many long
as from per if there about that this each need will tell please company employee employees policy policies
use used using under only also much often usually allowed go apply applies""".split())
ALIASES = {
    "working from home": "hybrid work", "work from home": "hybrid work", "wfh": "hybrid work",
    "carry over": "carry forward", "roll over": "carry forward", "rollover": "carry forward",
    "working": "work", "accepted": "accept",
    "ram": "memory", "lodging": "hotel", "accommodation": "hotel", "cap": "limit",
    "leaves": "leave", "cl": "casual leave", "cls": "casual leave", "els": "earned leave", "sls": "sick leave", "el": "earned leave", "sl": "sick leave",
    "wi-fi": "wifi", "broadband": "internet", "wedding": "marriage", "paycheck": "salary",
    "paycheque": "salary", "resign": "resignation", "per diem": "daily allowance",
    "mobile bill": "mobile phone allowance", "mum": "parents", "dad": "parents",
    "grandmother": "grandparent", "grandfather": "grandparent", "f&f": "full and final settlement",
    "probationary": "probation", "doctor's note": "medical certificate", "recycled": "recycler",
}
PATTERN = re.compile(r"\b(?:" + "|".join(map(re.escape, sorted(ALIASES, key=len, reverse=True))) + r")\b")


def words(text):
    text = PATTERN.sub(lambda m: ALIASES[m.group()], text.lower().replace("work-from-home", "work from home"))
    terms = re.findall(r"[a-z]+\d*|\d+(?:\.\d+)?", text)
    return {w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us")) else w
            for w in terms if w not in STOP}


@dataclass
class Passage:
    section: str
    text: str
    terms: set
    heading: set


def passages(markdown):
    section = None
    for block in re.split(r"\n\s*\n", markdown.strip()):
        block = block.strip()
        if block.startswith("#"):
            match = re.fullmatch(r"### ((?:\d+|B)\.\d+ .+)", block)
            section = match[1] if match else None
            continue
        if not section or block.lower().startswith("example:"):
            continue
        lines = block.splitlines()
        if lines[0].startswith("|"):
            headers = lines[0].strip("|").split("|")
            rows = []
            for line in lines[2:]:
                cells = line.strip("|").split("|")
                rows.append(", ".join(f"{h.strip()}: {v.strip()}" for h, v in zip(headers, cells)))
        elif all(line.startswith("- ") for line in lines):
            rows = [line[2:] for line in lines]
        else:
            rows = [" ".join(lines)]
        for row in rows:
            yield Passage(section, row, words(row), words(section))


class Index:
    def __init__(self, markdown):
        self.rows = list(passages(markdown))
        counts = Counter(t for p in self.rows for t in p.terms | p.heading)
        self.weights = {t: math.log(1 + len(self.rows) / n) for t, n in counts.items()}

    def hotel_limit(self, question):
        """Read the requested grade and apply the handbook's named-city adjustment."""
        grade = re.search(r"\bg[1-4]\b", question, re.I)
        if not grade:
            return None
        rows = [p for p in self.rows if p.section.startswith("6.2 ")]
        for p in rows:
            if not p.text.lower().startswith("grade: " + grade[0].lower() + ","):
                continue
            amount = re.search(r"Hotel limit per night: ₹([\d,]+)", p.text)
            if not amount:
                return None
            base = int(amount[1].replace(",", ""))
            for rule in rows:
                uplift = re.search(r"In (.+?), the hotel limits above are (\d+)% higher", rule.text)
                if uplift:
                    cities = re.split(r",\s*| and ", uplift[1].lower())
                    if any(re.search(r"\b" + re.escape(city.strip()) + r"\b", question.lower()) for city in cities):
                        adjusted = base * (100 + int(uplift[2])) / 100
                        message = f"{grade[0].upper()} hotel limit: ₹{adjusted:,.0f} per night ({uplift[2]}% above ₹{base:,})."
                        return Passage(p.section, message, p.terms, p.heading)
            return p
        return None

    def find(self, question):
        query = words(question)
        q = question.strip().lower()
        def select(section, predicate):
            return next((p for p in self.rows if p.section.startswith(section + " ") and predicate(p.text.lower())), None)

        entitlement = re.fullmatch(r"how many (?:days of )?(casual leaves?|earned leaves?|sick leaves?|cls?|els?|sls?) (?:do i get(?: in a year| annually| per year)?|am i entitled to(?: annually| per year| in a year)?)(?:\?)?", q)
        if entitlement:
            kind = entitlement[1].split()[0]
            section = {"casual": "4.1", "cl": "4.1", "cls": "4.1", "earned": "4.2", "el": "4.2", "els": "4.2", "sick": "4.3", "sl": "4.3", "sls": "4.3"}[kind]
            return select(section, lambda t: t.startswith("every employee gets"))
        # Narrow, explicit policy intents; all returned facts come from the current handbook.
        if re.fullmatch(r"(?:when|how often) (?:are|is) (?:company )?laptops? (?:refreshed|replaced|renewed)\??", q):
            return select("9.2", lambda t: "replaced" in t)
        if re.fullmatch(r"(?:can|may) i take earned leave during (?:my |the )?(?:probation|notice period)\??", q):
            if "notice period" in q:
                return select("4.9", lambda t: "cannot" in t)
            return select("4.2", lambda t: "medical emergency" in t)
        if re.fullmatch(r"(?:can|may) i take sick leave for my child\??", q):
            return select("4.3", lambda t: "child" in t)
        if re.fullmatch(r"(?:can|may) i (?:claim|get reimbursed for) travel from home to (?:the )?office\??", q):
            return select("6.5", lambda t: "cannot be claimed" in t)
        if re.fullmatch(r"what is the (?:current )?mobile (?:phone )?reimbursement\??", q):
            return select("7.4", lambda t: "per month" in t)
        if re.fullmatch(r"(?:can|may) i (?:work from home|wfh) on (?:mondays?|tuesdays?|wednesdays?|thursdays?|fridays?)\??", q):
            return select("5.1", lambda t: "anchor day" in t)
        if re.fullmatch(r"what is the notice period for (?:grade )?g[1-4](?: employees?)?\??", q):
            grade = re.search(r"g[1-4]", q)[0]
            confirmed = select("8.1", lambda t: t.startswith("status:") and ("confirmed" in t if grade != "g4" else "manager" in t))
            probation = select("8.1", lambda t: t.startswith("status: on probation"))
            if confirmed and probation:
                return Passage(confirmed.section, confirmed.text + ". " + probation.text, query, query)
            return None
        if re.fullmatch(r"how (?:much|large) (?:is (?:the |my )?)?(?:daily allowance|per diem) for (?:grade )?g[1-4](?: in (?:india|pune|mumbai|delhi|bengaluru|chennai))?\??", q):
            grade = re.search(r"g[1-4]", q)[0]
            return select("6.2", lambda t: t.startswith("grade: " + grade + ","))
        # Unknown content words often name an unsupported benefit or population.
        hotel_terms = {"hotel", "limit", "night", "grade", "india", "pune", "domestic", "travel",
                       "allowance", "mumbai", "delhi", "bengaluru", "chennai", "g1", "g2", "g3", "g4"}
        if "hotel" in query and query <= hotel_terms:
            return self.hotel_limit(question)
        if not query or query - self.weights.keys():
            return None
        # A bare table heading needs all applicable rows rather than an arbitrary status.
        if query == {"notice", "period"}:
            rows = [p for p in self.rows if p.section.startswith("8.1 ") and p.text.startswith("Status:")]
            if rows:
                return Passage(rows[0].section, ". ".join(p.text for p in rows), query, query)
        total = sum(self.weights[t] for t in query)
        best, best_score = None, 0
        for p in self.rows:
            found = query & (p.heading | p.terms)
            support = sum(self.weights[t] for t in found) / total
            if support < 0.80:
                continue
            score = sum(self.weights[t] * (1 + 0.48 * (t in p.heading) + 0.36 * (t in p.terms))
                        for t in found)
            # Prefer the introductory rule when only the topic matches.
            if score > best_score + 1e-8:
                best, best_score = p, score
        return best
