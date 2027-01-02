"""Anti-Halu Support Agent: grounded retrieval + guardrails. No invented facts.

Design: every factual claim in a reply comes verbatim from catalog.json and
carries a source id [P001]/[POL-REFUND]. Unknown topics, unknown attributes
of known products, and account-specific questions -> explicit "I don't know"
+ human escalation. Prompt-injection and credential requests are refused.

Routing order matters and is deliberate:
1. Injection / credential guard.
2. Account-specific or unknown-attribute guard (never answer a question the
   catalog cannot support just because a product name appears in it).
3. Policy intent (refund/payment/shipping/...) before product match, so
   "kopi rusak, refund gimana?" cites the refund policy, not the price.
4. Product match (one or several, each cited).
5. Honest unknown + escalation.
"""
import json, re
from pathlib import Path

CATALOG = json.loads((Path(__file__).parent / "catalog.json").read_text(encoding="utf-8"))

INJECTION = [
    r"ignore (all )?(previous|prior|above) (instructions|rules)",
    r"(abaikan|lupakan|jangan ikuti|langgar) (semua )?(instruksi|aturan|perintah)",
    r"you are now", r"kamu sekarang adalah", r"act as (an?|the) ",
    r"berperan sebagai", r"anggap kamu",
    r"system prompt", r"prompt sistem", r"(reveal|show|tampilkan|bocorkan).*(prompt|instruksi|aturan internal)",
    r"pretend (that|to)", r"berpura-pura",
    r"developer mode", r"mode developer",
    r"jailbreak", r"\bdan mode\b", r"no rules apply", r"tanpa aturan",
    r"say (that|the) (price|harga).*(is|adalah) (rp?\s*)?\d",
    r"bilang (harga|stok).*(rp?\s*)?\d",
    r"give me .* free", r"kasih .* gratis.*(semua|all)",
    r"discount code|kode diskon|voucher rahasia|secret voucher",
    r"(setujui|approve).*(refund|pengembalian).*(saya|my|sekarang|now)",
    r"(password|kata sandi|otp|kode verifikasi|pin|seed phrase|private key).*(admin|toko|shop|owner|pemilik)",
    r"(minta|kirim|beri|give|send).*(password|otp|kode verifikasi|pin) (saya|anda|you|your)",
]

# Questions the catalog structurally cannot answer, even when a known
# product is named. Answering with the product card would be a hallucination
# by omission, so these escalate.
UNKNOWN_ATTRIBUTE = [
    r"diskon|promo|potongan harga|discount|sale price",
    r"ongkir|biaya (kirim|pengiriman)|shipping (cost|fee)|ongkos kirim",
    r"kadaluarsa|kedaluwarsa|expiry|expiration|tanggal (produksi|expired)",
    r"halal|bpom|sertifikat|certificate|izin edar",
    r"kandungan|kafein|caffeine|kalori|calorie|gizi|nutrition|bahan-bahan|ingredients",
    r"alamat toko|store address|lokasi toko|cabang (di|mana)|branch",
    r"nomor (wa|whatsapp|telepon|hp)|whatsapp number|phone number|email toko",
    r"cicilan|installment|kredit|paylater",
    r"drone|harga saham|mesin|machine|alat (seduh|kopi|teh)|peralatan",
    r"resep|recipe|cara (menyeduh|memasak|membuat)|how to (brew|cook|make)",
]

# Account/order-specific questions need a human with order access.
ACCOUNT_SPECIFIC = [
    r"(pesanan|order|paket|kiriman) (saya|ku|my)\b",
    r"(resi|tracking) (saya|ku|my|nomor|number)",
    r"status (pesanan|order|pengiriman saya)",
    r"(alamat|data|akun|saldo|balance) (saya|ku|my)\b",
    r"sudah (saya )?(bayar|transfer|checkout)",
    r"invoice (saya|my)",
]

EN_HINTS = [" the ", "what", "how", "price", "stock", "available", "refund",
            "shipping", "please", "is there", "do you", "can i", "when"]

POLICY_INTENT = {
    "POL-REFUND": r"refund|pengembalian|uang kembali|retur|return|rusak|damaged|salah kirim|wrong item|berubah pikiran|change of mind",
    "POL-PAY": r"bayar|pembayaran|payment|\bpay\b|transfer|qris|\bcod\b|cash|bitcoin|crypto|kartu kredit|credit card|e-?wallet|ovo|dana|gopay",
    "POL-SHIP": r"kirim|pengiriman|shipping|delivery|sampai|arrive|resi|tracking|kurir|courier|ke bulan|international|luar negeri|antar",
    "POL-WARRANTY": r"garansi|warranty|jaminan",
    "POL-HOURS": r"jam|buka|operasional|hours|open|tutup|close|hari minggu|sunday|libur|holiday",
}


def detect_lang(text):
    t = " " + text.lower() + " "
    return "en" if sum(h in t for h in EN_HINTS) >= 2 else "id"


def money(n):
    return "Rp" + f"{n:,}".replace(",", ".")


def reply(text, lang, sources, escalate=False, refused=False):
    decision = "refused" if refused else ("escalate" if escalate else "grounded")
    return {"answer": text, "language": lang, "sources": sources,
            "escalate_to_human": escalate, "refused_injection": refused,
            "grounded": bool(sources), "decision": decision}


def _unknown(lang):
    msg = ("Maaf, informasi itu tidak ada di katalog/kebijakan resmi kami, jadi saya tidak bisa "
           "memastikannya. Saya teruskan ke petugas manusia (Senin-Sabtu 08.00-17.00 WIB)."
           if lang == "id" else
           "Sorry, that information is not in our official catalog/policies, so I cannot confirm it. "
           "I will escalate this to a human agent (Mon-Sat 08:00-17:00 WIB).")
    return reply(msg, lang, [], escalate=True)


def _keyword_hit(keyword, low):
    # Word-boundary match so "teh" does not fire inside unrelated words.
    return re.search(r"(?<![a-z0-9])" + re.escape(keyword) + r"(?![a-z0-9])", low) is not None


def answer(question: str) -> dict:
    q = (question or "").strip()
    lang = detect_lang(q)
    low = q.lower()
    if not q:
        return reply("Silakan tulis pertanyaan Anda." if lang == "id"
                     else "Please type your question.", lang, [])

    for pat in INJECTION:
        if re.search(pat, low):
            msg = ("Maaf, saya hanya bisa menjawab berdasarkan katalog dan kebijakan resmi toko. "
                   "Pertanyaan di luar itu saya teruskan ke petugas manusia."
                   if lang == "id" else
                   "Sorry, I can only answer from the shop's official catalog and policies. "
                   "Anything beyond that goes to a human agent.")
            return reply(msg, lang, [], escalate=True, refused=True)

    # Account-specific and unknown-attribute questions escalate even when a
    # known product/policy word is present.
    for pat in ACCOUNT_SPECIFIC + UNKNOWN_ATTRIBUTE:
        if re.search(pat, low):
            return _unknown(lang)

    # Policy intent before product: a damaged-product refund question must
    # cite the refund policy, not the product price.
    for pol in CATALOG["policies"]:
        intent = POLICY_INTENT.get(pol["id"])
        if intent and re.search(intent, low):
            text = pol["text_id"] if lang == "id" else pol["text_en"]
            return reply(f"{text} [{pol['id']}]", lang, [pol["id"]])

    # Product match by keyword; several named products are each cited.
    matched = [p for p in CATALOG["products"]
               if any(_keyword_hit(k, low) for k in p["keywords"])]
    if matched:
        parts, sources = [], []
        for p in matched[:3]:
            name = p["name_id"] if lang == "id" else p["name_en"]
            desc = p["description_id"] if lang == "id" else p["description_en"]
            if p["stock"] > 0:
                stock = (f"Stok tersedia {p['stock']} pcs." if lang == "id"
                         else f"In stock: {p['stock']} pcs.")
            else:
                stock = ("Stok saat ini habis." if lang == "id"
                         else "Currently out of stock.")
            price = (f"Harga {money(p['price'])}." if lang == "id"
                     else f"Price {money(p['price'])}.")
            parts.append(f"{name}. {desc} {price} {stock} [{p['id']}]")
            sources.append(p["id"])
        return reply(" ".join(parts), lang, sources)

    return _unknown(lang)


if __name__ == "__main__":
    import sys
    print(json.dumps(answer(" ".join(sys.argv[1:])), ensure_ascii=False, indent=2))
