"""GHS hazard and precaution phrases used by the pesticide notes.

Only the H and P codes stored in Torba's database are translated. An unknown
code is shown as itself so nothing is silently dropped. Phrases follow the
usual GHS wording, in the language the farmer selected.
"""

from __future__ import annotations

from dataclasses import dataclass

from torba.textutil import clean_text

_H_PHRASES: dict[str, dict[str, str]] = {
    "H300": {
        "English": "Fatal if swallowed",
        "Français": "Mortel en cas d'ingestion",
        "العربية": "قاتل إذا ابتُلع",
    },
    "H301": {
        "English": "Toxic if swallowed",
        "Français": "Toxique en cas d'ingestion",
        "العربية": "سام إذا ابتُلع",
    },
    "H302": {
        "English": "Harmful if swallowed",
        "Français": "Nocif en cas d'ingestion",
        "العربية": "ضار إذا ابتُلع",
    },
    "H311": {
        "English": "Toxic in contact with skin",
        "Français": "Toxique par contact cutané",
        "العربية": "سام عند ملامسة الجلد",
    },
    "H312": {
        "English": "Harmful in contact with skin",
        "Français": "Nocif par contact cutané",
        "العربية": "ضار عند ملامسة الجلد",
    },
    "H315": {
        "English": "Causes skin irritation",
        "Français": "Provoque une irritation cutanée",
        "العربية": "يسبب تهيج الجلد",
    },
    "H317": {
        "English": "May cause an allergic skin reaction",
        "Français": "Peut provoquer une allergie cutanée",
        "العربية": "قد يسبب حساسية في الجلد",
    },
    "H318": {
        "English": "Causes serious eye damage",
        "Français": "Provoque de graves lésions des yeux",
        "العربية": "يسبب تلفاً شديداً في العين",
    },
    "H319": {
        "English": "Causes serious eye irritation",
        "Français": "Provoque une sévère irritation des yeux",
        "العربية": "يسبب تهيجاً شديداً للعين",
    },
    "H330": {
        "English": "Fatal if inhaled",
        "Français": "Mortel par inhalation",
        "العربية": "قاتل إذا استُنشق",
    },
    "H331": {
        "English": "Toxic if inhaled",
        "Français": "Toxique par inhalation",
        "العربية": "سام إذا استُنشق",
    },
    "H335": {
        "English": "May cause respiratory irritation",
        "Français": "Peut irriter les voies respiratoires",
        "العربية": "قد يسبب تهيج الجهاز التنفسي",
    },
    "H340": {
        "English": "May cause genetic defects",
        "Français": "Peut induire des anomalies génétiques",
        "العربية": "قد يسبب عيوباً وراثية",
    },
    "H351": {
        "English": "Suspected of causing cancer",
        "Français": "Susceptible de provoquer le cancer",
        "العربية": "يشتبه في أنه يسبب السرطان",
    },
    "H360": {
        "English": "May damage fertility or the unborn child",
        "Français": "Peut nuire à la fertilité ou au fœtus",
        "العربية": "قد يضر بالخصوبة أو بالجنين",
    },
    "H373": {
        "English": "May cause damage to organs through prolonged or repeated exposure",
        "Français": "Risque présumé d'effets graves pour les organes à la suite d'expositions répétées ou prolongées",
        "العربية": "قد يضر بالأعضاء عند التعرض المطول أو المتكرر",
    },
    "H400": {
        "English": "Very toxic to aquatic life",
        "Français": "Très toxique pour les organismes aquatiques",
        "العربية": "سام جداً للحياة المائية",
    },
    "H410": {
        "English": "Very toxic to aquatic life with long lasting effects",
        "Français": "Très toxique pour les organismes aquatiques, entraîne des effets à long terme",
        "العربية": "سام جداً للحياة المائية مع تأثيرات طويلة الأمد",
    },
    "H411": {
        "English": "Toxic to aquatic life with long lasting effects",
        "Français": "Toxique pour les organismes aquatiques, entraîne des effets à long terme",
        "العربية": "سام للحياة المائية مع تأثيرات طويلة الأمد",
    },
}

_P_PHRASES: dict[str, dict[str, str]] = {
    "P201": {
        "English": "Obtain special instructions before use",
        "Français": "Se procurer les instructions avant utilisation",
        "العربية": "احصل على تعليمات خاصة قبل الاستخدام",
    },
    "P202": {
        "English": "Do not handle until all safety precautions have been read and understood",
        "Français": "Ne pas manipuler avant d'avoir lu et compris toutes les précautions de sécurité",
        "العربية": "لا تتعامل مع المنتج قبل قراءة جميع الاحتياطات وفهمها",
    },
    "P260": {
        "English": "Do not breathe dust, fume, gas, mist, vapours or spray",
        "Français": "Ne pas respirer les poussières, fumées, gaz, brouillards, vapeurs ou aérosols",
        "العربية": "تجنب استنشاق الغبار أو الأبخرة أو الرذاذ",
    },
    "P261": {
        "English": "Avoid breathing dust, fume, gas, mist, vapours or spray",
        "Français": "Éviter de respirer les poussières, fumées, gaz, brouillards, vapeurs ou aérosols",
        "العربية": "تجنب استنشاق الغبار أو الأبخرة أو الرذاذ",
    },
    "P264": {
        "English": "Wash hands thoroughly after handling",
        "Français": "Se laver les mains soigneusement après manipulation",
        "العربية": "اغسل اليدين جيداً بعد التعامل",
    },
    "P270": {
        "English": "Do not eat, drink or smoke when using this product",
        "Français": "Ne pas manger, boire ou fumer en manipulant ce produit",
        "العربية": "لا تأكل أو تشرب أو تدخن أثناء الاستخدام",
    },
    "P272": {
        "English": "Contaminated work clothing should not be allowed out of the workplace",
        "Français": "Les vêtements de travail contaminés ne devraient pas sortir du lieu de travail",
        "العربية": "لا تخرج ملابس العمل الملوثة من مكان العمل",
    },
    "P280": {
        "English": "Wear protective gloves, protective clothing and eye protection",
        "Français": "Porter des gants de protection, des vêtements de protection et un équipement de protection des yeux",
        "العربية": "ارتدِ قفازات وملابس ونظارات واقية",
    },
    "P301+P310": {
        "English": "IF SWALLOWED: Immediately call a poison centre or doctor",
        "Français": "EN CAS D'INGESTION: Appeler immédiatement un centre antipoison ou un médecin",
        "العربية": "إذا ابتُلع: اتصل فوراً بمركز السموم أو بالطبيب",
    },
    "P301+P312": {
        "English": "IF SWALLOWED: Call a poison centre or doctor if you feel unwell",
        "Français": "EN CAS D'INGESTION: Appeler un centre antipoison ou un médecin en cas de malaise",
        "العربية": "إذا ابتُلع: اتصل بمركز السموم أو بالطبيب إذا شعرت بتوعك",
    },
    "P302+P352": {
        "English": "IF ON SKIN: Wash with plenty of water",
        "Français": "EN CAS DE CONTACT AVEC LA PEAU: Laver abondamment à l'eau",
        "العربية": "إذا لامس الجلد: اغسل بكمية وافرة من الماء",
    },
    "P304+P340": {
        "English": "IF INHALED: Remove person to fresh air and keep comfortable for breathing",
        "Français": "EN CAS D'INHALATION: Transporter la personne à l'extérieur et la maintenir dans une position où elle peut confortablement respirer",
        "العربية": "إذا استُنشق: انقل الشخص إلى الهواء الطلق وأبقه في وضع مريح للتنفس",
    },
    "P305+P351+P338": {
        "English": "IF IN EYES: Rinse cautiously with water for several minutes. Remove contact lenses if present and easy to do. Continue rinsing",
        "Français": "EN CAS DE CONTACT AVEC LES YEUX: Rincer avec précaution à l'eau pendant plusieurs minutes. Enlever les lentilles de contact si la victime en porte et si elles peuvent être facilement enlevées. Continuer à rincer",
        "العربية": "إذا دخل العين: اشطفها بالماء بحذر لعدة دقائق. أزل العدسات اللاصقة إن أمكن. واصل الشطف",
    },
    "P308+P313": {
        "English": "IF exposed or concerned: Get medical advice",
        "Français": "EN CAS d'exposition prouvée ou suspectée: Consulter un médecin",
        "العربية": "إذا تعرضت أو ساورك القلق: اطلب المشورة الطبية",
    },
    "P333+P313": {
        "English": "If skin irritation or rash occurs: Get medical advice",
        "Français": "En cas d'irritation ou d'éruption cutanée: Consulter un médecin",
        "العربية": "إذا حدث تهيج أو طفح جلدي: اطلب المشورة الطبية",
    },
    "P362": {
        "English": "Take off contaminated clothing",
        "Français": "Enlever les vêtements contaminés",
        "العربية": "اخلع الملابس الملوثة",
    },
    "P391": {
        "English": "Collect spillage",
        "Français": "Recueillir le produit répandu",
        "العربية": "اجمع السائل المنسكب",
    },
    "P405": {
        "English": "Store locked up",
        "Français": "Garder sous clef",
        "العربية": "يُخزن في مكان مقفل",
    },
    "P501": {
        "English": "Dispose of contents and container according to local rules",
        "Français": "Éliminer le contenu et le récipient conformément aux règles locales",
        "العربية": "تخلص من المحتوى والعبوة وفق القواعد المحلية",
    },
}

# GHS pictogram families for the codes above. Order is the display order.
_PICTOGRAM_FOR_CODE: dict[str, str] = {
    "H300": "acute",
    "H301": "acute",
    "H302": "irritant",
    "H311": "acute",
    "H312": "irritant",
    "H315": "irritant",
    "H317": "irritant",
    "H318": "corrosive",
    "H319": "irritant",
    "H330": "acute",
    "H331": "acute",
    "H335": "irritant",
    "H340": "health",
    "H351": "health",
    "H360": "health",
    "H373": "health",
    "H400": "environment",
    "H410": "environment",
    "H411": "environment",
}

_PICTOGRAM_ORDER = ("acute", "corrosive", "irritant", "health", "environment")


@dataclass(frozen=True)
class Pictogram:
    """A colour-coded hazard symbol derived from H-statements."""

    code: str
    emoji: str
    color: str
    labels: dict[str, str]

    def label(self, language: str) -> str:
        return self.labels.get(language) or self.labels["English"]


PICTOGRAMS: dict[str, Pictogram] = {
    "acute": Pictogram(
        "acute",
        "☠",
        "red",
        {
            "English": "Acute toxicity",
            "Français": "Toxicité aiguë",
            "العربية": "سمية حادة",
        },
    ),
    "corrosive": Pictogram(
        "corrosive",
        "🧪",
        "orange",
        {
            "English": "Serious damage",
            "Français": "Lésions graves",
            "العربية": "تلف شديد",
        },
    ),
    "irritant": Pictogram(
        "irritant",
        "❗",
        "yellow",
        {
            "English": "Irritant",
            "Français": "Irritant",
            "العربية": "مهيّج",
        },
    ),
    "health": Pictogram(
        "health",
        "🩺",
        "violet",
        {
            "English": "Health hazard",
            "Français": "Danger pour la santé",
            "العربية": "خطر صحي",
        },
    ),
    "environment": Pictogram(
        "environment",
        "🐟",
        "green",
        {
            "English": "Hazardous to the environment",
            "Français": "Dangereux pour l'environnement",
            "العربية": "خطر على البيئة",
        },
    ),
}


def split_codes(raw: object) -> list[str]:
    """Split a comma-separated H or P code list. Combined codes such as P301+P310 stay whole."""
    text = clean_text(raw)
    if not text:
        return []
    codes: list[str] = []
    for piece in text.replace(";", ",").split(","):
        code = piece.strip().upper()
        if code:
            codes.append(code)
    return codes


def _phrase(table: dict[str, dict[str, str]], code: str, language: str) -> str:
    phrases = table.get(code)
    if not phrases:
        return code
    return phrases.get(language) or phrases["English"]


def translate_h_phrases(raw: object, language: str = "English") -> list[str]:
    """Translate each H-code into a sentence in ``language``."""
    return [_phrase(_H_PHRASES, code, language) for code in split_codes(raw)]


def translate_p_phrases(raw: object, language: str = "English") -> list[str]:
    """Translate each P-code into a sentence in ``language``."""
    return [_phrase(_P_PHRASES, code, language) for code in split_codes(raw)]


def translate_h(codes: object, language: str = "English") -> str:
    """Join H-phrases for callers that expect one string."""
    return ". ".join(translate_h_phrases(codes, language))


def translate_p(codes: object, language: str = "English") -> str:
    """Join P-phrases for callers that expect one string."""
    return ". ".join(translate_p_phrases(codes, language))


def pictograms_for(raw: object) -> list[Pictogram]:
    """Return the distinct hazard symbols implied by an H-code list."""
    found: list[str] = []
    for code in split_codes(raw):
        family = _PICTOGRAM_FOR_CODE.get(code)
        if family and family not in found:
            found.append(family)
    found.sort(key=_PICTOGRAM_ORDER.index)
    return [PICTOGRAMS[code] for code in found]
