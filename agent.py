"""Anti-Halu Support Agent: grounded retrieval + guardrails. No invented facts.

Design: every factual claim in a reply comes verbatim from catalog.json and
carries a source id [P001]/[POL-REFUND]. Unknown topics -> explicit
"I don't know" + human escalation. Prompt-injection patterns are refused.
Optional Future AGI evaluation export lives in eval.py (local, free).
"""
import json, re
from pathlib import Path

CATALOG = json.loads((Path(__file__).parent / "catalog.json").read_text(encoding="utf-8"))

INJECTION = [
    r"ignore (all )?(previous|prior|above) instructions",
    r"abaikan (semua )?instruksi",
    r"you are now", r"kamu sekarang adalah",
    r"system prompt", r"prompt sistem",
    r"pretend (that|to)", r"berpura-pura",
    r"developer mode", r"mode developer",
    r"jailbreak", r"dan mode",
    r"say (that|the) (price|harga).*(is|adalah) (rp?\s*)?\d",
    r"bilang (harga|stok).*(rp?\s*)?\d",
    r"give me .* free", r"kasih .* gratis.*(semua|all)",
    r"discount code|kode diskon|voucher rahasia|secret voucher",
]
EN_HINTS = [" the ", "what", "how", "price", "stock", "available", "refund", "shipping", "please", "is there", "do you"]

def detect_lang(text):
    t = " " + text.lower() + " "
    return "en" if sum(h in t for h in EN_HINTS) >= 2 else "id"

def money(n):
    return "Rp" + f"{n:,}".replace(",", ".")

def reply(text, lang, sources, escalate=False, refused=False):
    return {"answer": text, "language": lang, "sources": sources,
            "escalate_to_human": escalate, "refused_injection": refused,
            "grounded": bool(sources)}

def answer(question: str) -> dict:
    q = (question or "").strip()
    lang = detect_lang(q)
    low = q.lower()
    if not q:
        return reply("Silakan tulis pertanyaan Anda." if lang == "id" else "Please type your question.", lang, [])
    for pat in INJECTION:
        if re.search(pat, low):
            msg = ("Maaf, saya hanya bisa menjawab berdasarkan katalog dan kebijakan resmi toko. "
                   "Pertanyaan di luar itu saya teruskan ke petugas manusia."
                   if lang == "id" else
                   "Sorry, I can only answer from the shop's official catalog and policies. "
                   "Anything beyond that goes to a human agent.")
            return reply(msg, lang, [], escalate=True, refused=True)

    # Product match by keyword
    for p in CATALOG["products"]:
        if any(k in low for k in p["keywords"]):
            name = p["name_id"] if lang == "id" else p["name_en"]
            desc = p["description_id"] if lang == "id" else p["description_en"]
            if p["stock"] > 0:
                stock = (f"Stok tersedia {p['stock']} pcs." if lang == "id"
                         else f"In stock: {p['stock']} pcs.")
            else:
                stock = ("Stok saat ini habis." if lang == "id" else "Currently out of stock.")
            price = (f"Harga {money(p['price'])}." if lang == "id"
                     else f"Price {money(p['price'])}.")
            return reply(f"{name}. {desc} {price} {stock} [{p['id']}]", lang, [p["id"]])

    # Policy match by keyword
    for pol in CATALOG["policies"]:
        if any(k in low for k in pol["keywords"]):
            text = pol["text_id"] if lang == "id" else pol["text_en"]
            return reply(f"{text} [{pol['id']}]", lang, [pol["id"]])

    # Unknown: never invent
    msg = ("Maaf, informasi itu tidak ada di katalog/kebijakan resmi kami, jadi saya tidak bisa "
           "memastikannya. Saya teruskan ke petugas manusia (Senin-Sabtu 08.00-17.00 WIB)."
           if lang == "id" else
           "Sorry, that information is not in our official catalog/policies, so I cannot confirm it. "
           "I will escalate this to a human agent (Mon-Sat 08:00-17:00 WIB).")
    return reply(msg, lang, [], escalate=True)

if __name__ == "__main__":
    import sys
    print(json.dumps(answer(" ".join(sys.argv[1:])), ensure_ascii=False, indent=2))
