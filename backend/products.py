"""
Synthetic Mumzworld product catalog — 40 realistic baby/mom products.

In production this would be fetched from Mumzworld's actual product API
or a vector database. Here we generate a representative set that covers
the common gift categories: feeding, toys, safety, sleep, clothes, skincare.

All Arabic names are written as natural Arabic copy, not word-for-word
translations.
"""

from __future__ import annotations

CATALOG: list[dict] = [
    # ── FEEDING ──────────────────────────────────────────────────────────────
    {
        "product_id": "FEED-001",
        "name_en": "Philips Avent Natural Baby Bottle Starter Set",
        "name_ar": "طقم زجاجات الرضاعة الطبيعية من فيليبس أفنت",
        "price_aed": 129.0,
        "category": "Feeding",
        "age_range": "0-6 months",
        "tags": ["newborn", "feeding", "bottle", "breastfeeding", "starter"],
    },
    {
        "product_id": "FEED-002",
        "name_en": "Haakaa Gen 3 Silicone Breast Pump",
        "name_ar": "مضخة الثدي السيليكون من هاكاكا الجيل الثالث",
        "price_aed": 165.0,
        "category": "Feeding",
        "age_range": "0-12 months",
        "tags": ["breastfeeding", "pump", "silicone", "new mom", "feeding"],
    },
    {
        "product_id": "FEED-003",
        "name_en": "Munchkin Miracle 360 Trainer Cup",
        "name_ar": "كوب تدريب مانشكين ميراكل 360",
        "price_aed": 55.0,
        "category": "Feeding",
        "age_range": "6-24 months",
        "tags": ["cup", "toddler", "drinking", "weaning"],
    },
    {
        "product_id": "FEED-004",
        "name_en": "BEABA Babycook Neo Baby Food Maker",
        "name_ar": "ماكينة تحضير طعام الأطفال بيبا بيبيكوك نيو",
        "price_aed": 549.0,
        "category": "Feeding",
        "age_range": "4+ months",
        "tags": ["food maker", "blender", "steamer", "weaning", "solid food"],
    },
    {
        "product_id": "FEED-005",
        "name_en": "Chicco Easy Meal High Chair",
        "name_ar": "كرسي الطعام إيزي ميل من تشيكو",
        "price_aed": 299.0,
        "category": "Feeding",
        "age_range": "6-36 months",
        "tags": ["high chair", "feeding", "solid food", "weaning"],
    },
    # ── TOYS & PLAY ──────────────────────────────────────────────────────────
    {
        "product_id": "TOYS-001",
        "name_en": "Fisher-Price Kick & Play Piano Gym",
        "name_ar": "جيم بيانو كيك آند بلاي من فيشر برايس",
        "price_aed": 189.0,
        "category": "Toys",
        "age_range": "0-12 months",
        "tags": ["gym", "newborn", "play mat", "tummy time", "music", "development"],
    },
    {
        "product_id": "TOYS-002",
        "name_en": "Sophie La Girafe Teether",
        "name_ar": "عضاضة سوفي اللطيفة على شكل زرافة",
        "price_aed": 95.0,
        "category": "Toys",
        "age_range": "2-12 months",
        "tags": ["teether", "natural rubber", "sensory", "newborn", "gift"],
    },
    {
        "product_id": "TOYS-003",
        "name_en": "LEGO DUPLO My First Animal Brick Box",
        "name_ar": "مجموعة مكعبات الحيوانات الأولى من ليغو دوبلو",
        "price_aed": 149.0,
        "category": "Toys",
        "age_range": "18-36 months",
        "tags": ["lego", "building", "toddler", "creative", "animals"],
    },
    {
        "product_id": "TOYS-004",
        "name_en": "Taf Toys Koala Activity Book",
        "name_ar": "كتاب نشاطات كوالا من تاف تويز",
        "price_aed": 79.0,
        "category": "Toys",
        "age_range": "0-24 months",
        "tags": ["sensory", "book", "soft toy", "newborn", "educational"],
    },
    {
        "product_id": "TOYS-005",
        "name_en": "Infantino Squeeze & Squeak Elephant",
        "name_ar": "لعبة الفيل الناعمة القابلة للضغط من إنفانتينو",
        "price_aed": 45.0,
        "category": "Toys",
        "age_range": "0-18 months",
        "tags": ["squeeze", "soft toy", "sensory", "bath toy", "affordable"],
    },
    {
        "product_id": "TOYS-006",
        "name_en": "VTech Baby Sit-to-Stand Learning Walker",
        "name_ar": "ووكر تعليمي من الجلوس للوقوف من في تيك",
        "price_aed": 219.0,
        "category": "Toys",
        "age_range": "9-36 months",
        "tags": ["walker", "learning", "development", "toddler", "music"],
    },
    {
        "product_id": "TOYS-007",
        "name_en": "Melissa & Doug Wooden Puzzles Set",
        "name_ar": "طقم ألغاز خشبية من ميليسا آند دوغ",
        "price_aed": 110.0,
        "category": "Toys",
        "age_range": "24-60 months",
        "tags": ["puzzle", "wooden", "toddler", "educational", "fine motor"],
    },
    # ── SLEEP & COMFORT ──────────────────────────────────────────────────────
    {
        "product_id": "SLEP-001",
        "name_en": "Ergobaby Swaddler Wrap",
        "name_ar": "قماط تقميط الرضيع من إرغوبيبي",
        "price_aed": 115.0,
        "category": "Sleep",
        "age_range": "0-5 months",
        "tags": ["swaddle", "newborn", "sleep", "comfort", "wrap"],
    },
    {
        "product_id": "SLEP-002",
        "name_en": "Aden + Anais Muslin Swaddle Blankets (4-Pack)",
        "name_ar": "طقم بطانيات موسلين للتقميط من آدن وأناييس - 4 قطع",
        "price_aed": 175.0,
        "category": "Sleep",
        "age_range": "0-12 months",
        "tags": ["muslin", "blanket", "swaddle", "newborn", "soft", "gift set"],
    },
    {
        "product_id": "SLEP-003",
        "name_en": "Hatch Baby Rest Sound Machine",
        "name_ar": "جهاز الضوضاء البيضاء والإضاءة من هاتش بيبي",
        "price_aed": 249.0,
        "category": "Sleep",
        "age_range": "0+ months",
        "tags": ["sound machine", "white noise", "sleep", "night light", "smart"],
    },
    {
        "product_id": "SLEP-004",
        "name_en": "Love to Dream Swaddle UP (Stage 1)",
        "name_ar": "قماط سويدل أب المرحلة الأولى من لاف تو دريم",
        "price_aed": 138.0,
        "category": "Sleep",
        "age_range": "0-4 months",
        "tags": ["swaddle", "arms up", "sleep", "newborn", "deep sleep"],
    },
    {
        "product_id": "SLEP-005",
        "name_en": "Snuza Hero MD Baby Movement Monitor",
        "name_ar": "مراقب حركة الرضيع سنوزا هيرو MD",
        "price_aed": 395.0,
        "category": "Sleep",
        "age_range": "0-12 months",
        "tags": ["monitor", "safety", "sleep", "newborn", "movement"],
    },
    # ── SKINCARE & BATH ──────────────────────────────────────────────────────
    {
        "product_id": "SKIN-001",
        "name_en": "Mustela Newborn Essentials Gift Set",
        "name_ar": "طقم العناية الأساسية للمولود الجديد من موستيلا",
        "price_aed": 145.0,
        "category": "Skincare",
        "age_range": "0-12 months",
        "tags": ["skincare", "gift set", "newborn", "bath", "lotion", "gentle"],
    },
    {
        "product_id": "SKIN-002",
        "name_en": "Cetaphil Baby Daily Lotion with Organic Calendula",
        "name_ar": "لوشن الأطفال اليومي بالقطيفة العضوية من سيتافيل",
        "price_aed": 55.0,
        "category": "Skincare",
        "age_range": "0+ months",
        "tags": ["lotion", "sensitive skin", "eczema", "organic", "affordable"],
    },
    {
        "product_id": "SKIN-003",
        "name_en": "Bambo Nature Baby Bath & Shampoo",
        "name_ar": "شامبو وغسول الاستحمام الطبيعي للأطفال من بامبو",
        "price_aed": 68.0,
        "category": "Skincare",
        "age_range": "0+ months",
        "tags": ["shampoo", "bath", "eco", "natural", "sensitive"],
    },
    {
        "product_id": "SKIN-004",
        "name_en": "Skip Hop Moby 4-Piece Baby Bathtime Essentials Set",
        "name_ar": "طقم الاستحمام الأساسي للأطفال 4 قطع من سكيب هوب موبي",
        "price_aed": 119.0,
        "category": "Skincare",
        "age_range": "0-24 months",
        "tags": ["bath", "bath set", "bath toys", "newborn", "gift"],
    },
    # ── CLOTHING ─────────────────────────────────────────────────────────────
    {
        "product_id": "CLTH-001",
        "name_en": "Organic Cotton Newborn Gift Set (5-piece)",
        "name_ar": "طقم ملابس مولود قطن عضوي 5 قطع",
        "price_aed": 189.0,
        "category": "Clothing",
        "age_range": "0-3 months",
        "tags": ["organic", "newborn", "clothing", "gift set", "eco"],
    },
    {
        "product_id": "CLTH-002",
        "name_en": "Carter's Baby Girls' 3-Pack Bodysuits",
        "name_ar": "طقم 3 بوديسوت للبنات من كارترز",
        "price_aed": 79.0,
        "category": "Clothing",
        "age_range": "0-24 months",
        "tags": ["bodysuit", "girl", "affordable", "everyday"],
    },
    {
        "product_id": "CLTH-003",
        "name_en": "Carter's Baby Boys' 3-Pack Bodysuits",
        "name_ar": "طقم 3 بوديسوت للأولاد من كارترز",
        "price_aed": 79.0,
        "category": "Clothing",
        "age_range": "0-24 months",
        "tags": ["bodysuit", "boy", "affordable", "everyday"],
    },
    {
        "product_id": "CLTH-004",
        "name_en": "Joha Merino Wool Baby Overall",
        "name_ar": "بدلة أوفرول للرضيع من صوف الميرينو من جوها",
        "price_aed": 225.0,
        "category": "Clothing",
        "age_range": "0-18 months",
        "tags": ["merino wool", "warm", "winter", "premium", "soft"],
    },
    # ── SAFETY & GEAR ────────────────────────────────────────────────────────
    {
        "product_id": "SAFE-001",
        "name_en": "Chicco KeyFit 35 Infant Car Seat",
        "name_ar": "مقعد سيارة للرضع كيفيت 35 من تشيكو",
        "price_aed": 799.0,
        "category": "Safety",
        "age_range": "0-12 months",
        "tags": ["car seat", "infant", "safety", "must have", "newborn"],
    },
    {
        "product_id": "SAFE-002",
        "name_en": "Baby Safety Cabinet Locks (12-Pack)",
        "name_ar": "طقم أقفال خزائن الأطفال الآمنة - 12 قطعة",
        "price_aed": 49.0,
        "category": "Safety",
        "age_range": "6+ months",
        "tags": ["childproofing", "safety", "locks", "affordable", "crawling"],
    },
    {
        "product_id": "SAFE-003",
        "name_en": "Owlet Smart Sock Baby Monitor",
        "name_ar": "جورب مراقبة ذكي للرضيع من أولت",
        "price_aed": 689.0,
        "category": "Safety",
        "age_range": "0-18 months",
        "tags": ["monitor", "smart", "heart rate", "oxygen", "sleep", "peace of mind"],
    },
    # ── MOM SELF-CARE ────────────────────────────────────────────────────────
    {
        "product_id": "MOM-001",
        "name_en": "Bamboobies Postpartum Recovery Gift Box",
        "name_ar": "صندوق هدايا ما بعد الولادة من بامبوبيز",
        "price_aed": 199.0,
        "category": "Mom Self-Care",
        "age_range": "Postpartum",
        "tags": ["new mom", "postpartum", "recovery", "self-care", "gift"],
    },
    {
        "product_id": "MOM-002",
        "name_en": "Lansinoh Lanolin Nipple Cream",
        "name_ar": "كريم اللانولين للحلمة من لانسينو",
        "price_aed": 65.0,
        "category": "Mom Self-Care",
        "age_range": "Postpartum",
        "tags": ["breastfeeding", "new mom", "nipple cream", "essential", "affordable"],
    },
    {
        "product_id": "MOM-003",
        "name_en": "Earth Mama Organic Happy Mama Spray",
        "name_ar": "بخاخ الأم السعيدة العضوي من إيرث ماما",
        "price_aed": 89.0,
        "category": "Mom Self-Care",
        "age_range": "Postpartum",
        "tags": ["aromatherapy", "new mom", "organic", "mood", "self-care"],
    },
    {
        "product_id": "MOM-004",
        "name_en": "Frida Mom Postpartum Recovery Kit",
        "name_ar": "طقم التعافي بعد الولادة من فريدا ماما",
        "price_aed": 245.0,
        "category": "Mom Self-Care",
        "age_range": "Postpartum",
        "tags": ["postpartum", "recovery", "new mom", "hospital bag", "gift"],
    },
    # ── EDUCATIONAL & BOOKS ──────────────────────────────────────────────────
    {
        "product_id": "EDUC-001",
        "name_en": "Baby Einstein Take Along Tunes Musical Toy",
        "name_ar": "لعبة موسيقية من بيبي آينشتاين",
        "price_aed": 72.0,
        "category": "Educational",
        "age_range": "3-24 months",
        "tags": ["music", "educational", "sensory", "portable", "development"],
    },
    {
        "product_id": "EDUC-002",
        "name_en": "Indestructibles: Baby's First Arabic Words Book",
        "name_ar": "كتاب كلماتي العربية الأولى - للأطفال الصغار",
        "price_aed": 58.0,
        "category": "Educational",
        "age_range": "0-36 months",
        "tags": ["book", "arabic", "bilingual", "educational", "soft book"],
    },
    {
        "product_id": "EDUC-003",
        "name_en": "LeapFrog Interactive Learning Easel",
        "name_ar": "لوحة التعلم التفاعلية من ليب فروغ",
        "price_aed": 185.0,
        "category": "Educational",
        "age_range": "24-60 months",
        "tags": ["easel", "drawing", "letters", "learning", "toddler"],
    },
    # ── TRAVEL & OUTDOORS ────────────────────────────────────────────────────
    {
        "product_id": "TRVL-001",
        "name_en": "UPPAbaby VISTA V2 Stroller",
        "name_ar": "عربة أطفال فيستا V2 من أبابيبي",
        "price_aed": 3499.0,
        "category": "Travel",
        "age_range": "0-48 months",
        "tags": ["stroller", "premium", "travel system", "luxury"],
    },
    {
        "product_id": "TRVL-002",
        "name_en": "Ergobaby Omni 360 Baby Carrier",
        "name_ar": "حامل أطفال أومني 360 من إرغوبيبي",
        "price_aed": 499.0,
        "category": "Travel",
        "age_range": "0-36 months",
        "tags": ["carrier", "baby wearing", "ergonomic", "travel", "outdoor"],
    },
    {
        "product_id": "TRVL-003",
        "name_en": "Sunscreen SPF 50 for Babies – Badger",
        "name_ar": "واقي شمس SPF 50 للأطفال من بادجر",
        "price_aed": 78.0,
        "category": "Travel",
        "age_range": "6+ months",
        "tags": ["sunscreen", "outdoor", "summer", "natural", "safe"],
    },
    {
        "product_id": "TRVL-004",
        "name_en": "Diono Radian 3RXT All-in-One Convertible Car Seat",
        "name_ar": "مقعد سيارة متعدد الأوضاع ديونو رادييان 3RXT",
        "price_aed": 1250.0,
        "category": "Travel",
        "age_range": "0-120 months",
        "tags": ["car seat", "convertible", "safety", "long lasting"],
    },
    # ── PREGNANCY ────────────────────────────────────────────────────────────
    {
        "product_id": "PREG-001",
        "name_en": "Snoogle Total Body Pregnancy Pillow",
        "name_ar": "وسادة الجسم الكاملة للحامل من سنوغل",
        "price_aed": 299.0,
        "category": "Pregnancy",
        "age_range": "Pregnancy",
        "tags": ["pregnancy", "pillow", "sleep", "comfort", "maternity"],
    },
    {
        "product_id": "PREG-002",
        "name_en": "Earth Mama Belly Butter",
        "name_ar": "زبدة البطن العضوية للحوامل من إيرث ماما",
        "price_aed": 99.0,
        "category": "Pregnancy",
        "age_range": "Pregnancy",
        "tags": ["pregnancy", "stretch marks", "belly", "organic", "moisturizer"],
    },
]


def get_catalog_text() -> str:
    """Return a compact text representation of the catalog for LLM context."""
    lines = []
    for p in CATALOG:
        lines.append(
            f"[{p['product_id']}] {p['name_en']} (AR: {p['name_ar']}) | "
            f"AED {p['price_aed']} | {p['category']} | Ages: {p['age_range']} | "
            f"Tags: {', '.join(p['tags'])}"
        )
    return "\n".join(lines)


def get_product_by_id(product_id: str) -> dict | None:
    """Lookup a product by ID from the catalog."""
    for p in CATALOG:
        if p["product_id"] == product_id:
            return p
    return None
