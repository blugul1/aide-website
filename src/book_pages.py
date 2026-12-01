# -*- coding: utf-8 -*-
"""Per-book and per-bundle sales pages for the AIDE site.

Generates book-N.html and bundle-{key}.html bodies (all locales) from the
verified book data. Structure follows the EduTarbiyah learnings adopted by
Imran on 1 Dec 2026: problem first, free sample, price, one WhatsApp action,
the assessment -> book -> programme -> coaching ladder, FAQ, next step.
Prices, numbers and claims come only from book-cards-data.json.
"""
import html
import json
import pathlib
import re
import urllib.parse

import book_i18n

WA_NUM = "923309222029"
DATA = pathlib.Path.home() / "workspace/files/book-pricing-2026-11-12/book-cards-data.json"
CHAPTERS = pathlib.Path.home() / "workspace/files/book-pricing-2026-11-12/book-chapters-data.json"

_d = json.loads(DATA.read_text(encoding="utf-8"))
BOOKS = sorted(_d["books"], key=lambda b: b["n"])
BOOK_BY_N = {b["n"]: b for b in BOOKS}
CH_BY_N = {b["n"]: b for b in json.loads(CHAPTERS.read_text(encoding="utf-8"))["books"]}
BUNDLES = _d["bundles"]
GROUPING = _d["grouping"]

COVERS_1_4 = {1: "book-shadi-se-pehle.webp", 2: "book-pehla-saal.webp",
              3: "book-7-conversations.webp", 4: "book-bache-ka-ghussa.webp"}

BUNDLE_KEY = {
    "پہلی چار کتابیں (ابتدائی سیٹ)": "starter",
    "شادی مجموعہ": "shadi",
    "والدین مجموعہ": "walidain",
    "گھر، رشتے اور کردار": "ghar",
    "دل، ذہن اور زمانہ": "dil",
    "کمیونٹی و فلاح": "community",
    "قیادت سیریز": "qiyadat",
    "مکمل کیٹلاگ": "full",
}
CLUSTER_SLUG = {
    "شادی مجموعہ": "shadi", "گھر، رشتے اور کردار": "ghar", "والدین مجموعہ": "walidain",
    "دل، ذہن اور زمانہ": "dil", "کمیونٹی و فلاح": "community", "قیادت سیریز": "qiyadat",
}
CLUSTER_NAMES = {
    "en": {"شادی مجموعہ": "Marriage Collection", "گھر، رشتے اور کردار": "Home, Relationships & Character",
           "والدین مجموعہ": "Parenting Collection", "دل، ذہن اور زمانہ": "Heart, Mind & the Times",
           "کمیونٹی و فلاح": "Community & Welfare", "قیادت سیریز": "Leadership Series"},
    "ar": {"شادی مجموعہ": "مجموعة الزواج", "گھر، رشتے اور کردار": "البيت والعلاقات والخُلق",
           "والدین مجموعہ": "مجموعة الوالدية", "دل، ذہن اور زمانہ": "القلب والعقل والعصر",
           "کمیونٹی و فلاح": "المجتمع والرعاية", "قیادت سیریز": "سلسلة القيادة"},
}
BUNDLE_NAMES = {
    "en": {"starter": "The First Four Books (Starter Set)", "shadi": "Marriage Collection",
           "walidain": "Parenting Collection", "ghar": "Home, Relationships & Character",
           "dil": "Heart, Mind & the Times", "community": "Community & Welfare",
           "qiyadat": "Leadership Series", "full": "The Complete Catalogue"},
    "ar": {"starter": "الكتب الأربعة الأولى (مجموعة البداية)", "shadi": "مجموعة الزواج",
           "walidain": "مجموعة الوالدية", "ghar": "البيت والعلاقات والخُلق",
           "dil": "القلب والعقل والعصر", "community": "المجتمع والرعاية",
           "qiyadat": "سلسلة القيادة", "full": "الفهرس الكامل"},
}
AUTHOR_NAMES = {
    "en": {"عمران اسلم": "Imran Aslam", "عمران اسلم و سیدہ عمارہ زیدی": "Imran Aslam & Syeda Ammara Zaidi",
           "عمران اسلم و عرفان اسلم": "Imran Aslam & Irfan Aslam", "عمران اسلم و حلیمہ سعدیہ": "Imran Aslam & Halima Sadia",
           "Imran Aslam": "Imran Aslam"},
    "ar": {"عمران اسلم": "عمران أسلم", "عمران اسلم و سیدہ عمارہ زیدی": "عمران أسلم والسيدة عمارة زيدي",
           "عمران اسلم و عرفان اسلم": "عمران أسلم وعرفان أسلم", "عمران اسلم و حلیمہ سعدیہ": "عمران أسلم وحليمة سعدية",
           "Imran Aslam": "عمران أسلم"},
}
PROG_TITLES = {
    "en": {"pldp": "Prophetic Leadership Development Program", "habits": "Habit Architecture",
           "sales": "Behavioural Sales Excellence", "teach": "Teach With Heart",
           "homes": "Strong Homes, Steady Hearts", "rise": "RISE: Youth Life Design"},
    "ur": {"pldp": "نبوی قیادت کی تربیت کا پروگرام", "habits": "عادت سازی کا نظام",
           "sales": "رویے پر مبنی سیلز مہارت", "teach": "دل سے تدریس",
           "homes": "گھر کی بنیاد", "rise": "اُٹھو اور بنو"},
    "ar": {"pldp": "برنامج تطوير القيادة النبوية", "habits": "هندسة العادات",
           "sales": "التميّز السلوكي في المبيعات", "teach": "التعليم بقلب",
           "homes": "بيوت قوية، قلوب مطمئنة", "rise": "انهض وكُن: تصميم حياة الشباب"},
}
# cluster -> programme slug for the ladder's third rung
LADDER_PROG = {
    "شادی مجموعہ": "homes", "گھر، رشتے اور کردار": "homes", "والدین مجموعہ": "teach",
    "دل، ذہن اور زمانہ": "habits", "کمیونٹی و فلاح": None, "قیادت سیریز": "pldp",
}


def esc(s):
    return html.escape(str(s), quote=True)


def fmt(n):
    return f"{int(n):,}"


def wa_link(msg):
    return f"https://wa.me/{WA_NUM}?text=" + urllib.parse.quote(msg)


def cover_of(n):
    return COVERS_1_4.get(n, f"covers/b{n}.webp")


def cluster_name(loc, cluster):
    return cluster if loc == "ur" else CLUSTER_NAMES[loc][cluster]


def bundle_name(loc, bundle):
    key = BUNDLE_KEY[bundle["name"]]
    return bundle["name"] if loc == "ur" else BUNDLE_NAMES[loc][key]


def author_name(loc, b):
    return b["author"] if loc == "ur" else AUTHOR_NAMES[loc].get(b["author"], b["author"])


def price_fallback(loc, reg, op):
    if loc == "ur":
        return f"افتتاحی قیمت: {fmt(op)} روپے (14 نومبر تا 31 دسمبر 2026) · معمول کی قیمت: {fmt(reg)} روپے"
    if loc == "ar":
        return f"سعر الافتتاح: {fmt(op)} روبية (14 نوفمبر – 31 ديسمبر 2026) · السعر المعتاد: {fmt(reg)} روبية"
    return f"Opening price: Rs {fmt(op)} (14 November – 31 December 2026) · Regular price: Rs {fmt(reg)}"


def price_html(loc, reg, op, cls="bk-price rv js-price"):
    return (f'<p class="{cls}" data-fmt="sentence" data-loc="{loc}" data-regular="{reg}" '
            f'data-opening="{op}">{price_fallback(loc, reg, op)}</p>')


def split_hook(copy):
    """First sentence = problem hook; the rest = who-it-is-for."""
    m = re.split(r"(?<=[۔.؟?])\s+", copy.strip(), maxsplit=1)
    if len(m) == 2 and len(m[0]) >= 12:
        return m[0].strip(), m[1].strip()
    return copy.strip(), copy.strip()


def hook_who(loc, b):
    n = b["n"]
    if loc == "en":
        return book_i18n.EN[n]
    if loc == "ar":
        return book_i18n.AR[n]
    if n == 3:  # the English book: Urdu page gets an Urdu rendering
        return book_i18n.UR3
    return split_hook(b["copy"])


def toc_html(n):
    lis = []
    for it in CH_BY_N[n]["items"]:
        t = it["title"]
        if it.get("kind") == "appendix":
            t = "ضمیمہ: " + t
        if it.get("closing_note"):
            t += f" (اختتامی: {it['closing_note']})"
        lis.append(f"      <li>{esc(t)}</li>")
    return "\n".join(lis)


TXT = {
    "en": dict(
        books="Books", aide_books="AIDE Books", read_sample="Read the opening pages",
        get_book="Get this book on WhatsApp", add_cart="Add to cart",
        includes="Every price includes print + mobile PDF, EPUB, DOCX and a free workbook.",
        digital="Digital edition · delivered on WhatsApp after payment is confirmed.",
        pages="pages", chapters="chapters", workbook_pages="page workbook",
        lang_ur="Urdu", lang_en="English",
        who="Who this book is for", inside="Inside the book", how="How to get this book",
        steps=[("Read the opening pages free", "The introduction and first chapters are open for reading — decide with the book in front of you, not on a promise."),
               ("Order on WhatsApp", "Send the order on WhatsApp and pay by JazzCash, Easypaisa, or bank transfer."),
               ("Receive your files", "Print PDF, mobile PDF, EPUB, DOCX and the free workbook reach you on WhatsApp, usually within hours.")],
        formats="Formats included", price_h="Price",
        founder_titles="Founder, AIDE · Coach and Counsellor",
        founder_line="Written from real coaching rooms and Pakistani homes — no imported theory, no lecture tone.",
        ladder_h="Where this book sits", ladder_p="AIDE works as a ladder. Each step is complete on its own, and each one opens the next.",
        rung1_t="Free assessment", rung1_p="Begin with a short self-assessment and see your own pattern clearly.", rung1_a="Take a free assessment",
        rung2_t="This book", rung2_p="Work through the pattern at your own pace, with the free workbook.", rung2_a="You are here",
        rung3_p="Learn it live, in a cohort, with practice and feedback.", rung3_a="See the programme",
        rung3_all_t="AIDE programmes", rung3_all_p="Learn it live, in a cohort, with practice and feedback.", rung3_all_a="See all programmes",
        rung4_t="1:1 coaching", rung4_p="Work on your own situation directly, one conversation at a time.", rung4_a="Book a free discovery call",
        faq_h="Questions, answered",
        related="More from", bundle_cta="Save with the bundle:", bundle_view="View the bundle",
        final_h="Begin with the opening pages", final_p="Read first. If the book speaks to your home, order it on WhatsApp — and if you would rather talk it through, the first 15-minute discovery call is free.",
        final_call="Book a free discovery call",
        sample_note="The opening pages of this book are open for reading.",
        wa_msg=lambda t: f"Assalam-o-Alaikum! I would like to get the book '{t}'.",
        faq=[
            ("Is this medical or psychological treatment?", "No. This is a book for reflection and daily practice, written from coaching experience. It does not diagnose or treat any condition. If you need clinical care, please see a qualified professional — and if anyone at home is in danger, contact your local emergency services first."),
            ("How do I receive the book?", "Order on WhatsApp and pay by JazzCash, Easypaisa, or bank transfer. Once payment is confirmed, your files are sent on WhatsApp — usually within hours, on busy days the next working day."),
            ("What do I receive?", "Four formats of the same book — print PDF, mobile PDF, EPUB, and DOCX — plus the free workbook. The files are watermarked for your personal use."),
            ("Can I read before buying?", "Yes. The opening pages — the introduction and the first chapters — are open for reading on this site, free."),
            ("Is the workbook included?", "Yes. A free workbook comes with every AIDE book, with exercises for each chapter."),
            ("What if a file is faulty?", "If a file is damaged or the wrong book arrives, a fresh copy is sent first. If our mistake cannot be fixed, the full amount is refunded within 7 days."),
        ],
    ),
    "ur": dict(
        books="کتابیں", aide_books="AIDE کتب", read_sample="ابتدائی صفحات پڑھیں",
        get_book="واٹس ایپ پر کتاب حاصل کریں", add_cart="کارٹ میں ڈالیں",
        includes="قیمت میں پرنٹ و موبائل پی ڈی ایف، EPUB، DOCX اور مفت مشق نامہ شامل ہے۔",
        digital="ڈیجیٹل نسخہ · ادائیگی کی تصدیق کے بعد واٹس ایپ پر پہنچے گا۔",
        pages="صفحات", chapters="ابواب", workbook_pages="صفحات کا مشق نامہ",
        lang_ur="اردو", lang_en="انگریزی",
        who="کس کے لیے", inside="اندر کیا ہے", how="کتاب کیسے حاصل کریں",
        steps=[("ابتدائی صفحات مفت پڑھیں", "تعارف اور پہلے ابواب مطالعے کے لیے کھلے ہیں — فیصلہ کتاب سامنے رکھ کر کریں، وعدے پر نہیں۔"),
               ("واٹس ایپ پر آرڈر کریں", "آرڈر واٹس ایپ پر بھیجیں اور ادائیگی جاز کیش، ایزی پیسہ یا بینک سے کریں۔"),
               ("فائلیں وصول کریں", "پرنٹ پی ڈی ایف، موبائل پی ڈی ایف، EPUB، DOCX اور مفت مشق نامہ واٹس ایپ پر پہنچے گا، عام طور پر چند گھنٹوں میں۔")],
        formats="شامل فارمیٹس", price_h="قیمت",
        founder_titles="بانی، AIDE · کوچ اور کونسلر",
        founder_line="اصل کوچنگ کے کمروں اور پاکستانی گھروں سے لکھی گئی — کوئی درآمدی نظریہ نہیں، کوئی لیکچر کا لہجہ نہیں۔",
        ladder_h="یہ کتاب کہاں کھڑی ہے", ladder_p="AIDE ایک سیڑھی کی طرح کام کرتا ہے۔ ہر درجہ اپنے آپ میں مکمل ہے، اور ہر درجہ اگلے کا دروازہ کھولتا ہے۔",
        rung1_t="مفت تشخیص", rung1_p="مختصر خود جائزے سے شروع کریں اور اپنا نمونہ صاف دیکھیں۔", rung1_a="مفت تشخیص کریں",
        rung2_t="یہ کتاب", rung2_p="اپنی رفتار سے نمونے پر کام کریں، مفت مشق نامے کے ساتھ۔", rung2_a="آپ یہیں ہیں",
        rung3_p="لائیو سیکھیں، کوہورٹ میں، مشق اور رائے کے ساتھ۔", rung3_a="پروگرام دیکھیں",
        rung3_all_t="AIDE پروگرامز", rung3_all_p="لائیو سیکھیں، کوہورٹ میں، مشق اور رائے کے ساتھ۔", rung3_all_a="تمام پروگرامز دیکھیں",
        rung4_t="انفرادی کوچنگ", rung4_p="اپنی صورت پر براہ راست کام کریں، ایک گفتگو ایک وقت میں۔", rung4_a="مفت ڈسکوری کال بک کریں",
        faq_h="سوالات کے جواب",
        related="مزید اس مجموعے سے:", bundle_cta="بنڈل کے ساتھ بچت کریں:", bundle_view="بنڈل دیکھیں",
        final_h="ابتدائی صفحات سے شروع کریں", final_p="پہلے پڑھیں۔ اگر کتاب آپ کے گھر سے بات کرے تو واٹس ایپ پر آرڈر کریں — اور اگر بات کر کے سمجھنا چاہیں تو پہلی 15 منٹ کی ڈسکوری کال مفت ہے۔",
        final_call="مفت ڈسکوری کال بک کریں",
        sample_note="اس کتاب کے ابتدائی صفحات، مطالعہ کے لئے کھلے ہیں۔",
        wa_msg=lambda t: f"السلام علیکم! مجھے کتاب «{t}» حاصل کرنی ہے۔",
        faq=[
            ("کیا یہ طبی یا نفسیاتی علاج ہے؟", "نہیں۔ یہ غور اور روزمرہ مشق کی کتاب ہے، کوچنگ کے تجربے سے لکھی گئی۔ یہ کسی بیماری کی تشخیص یا علاج نہیں کرتی۔ اگر طبی دیکھ بھال درکار ہو تو اہل ماہر سے رجوع کریں — اور اگر گھر میں کوئی خطرے میں ہو تو پہلے مقامی ہنگامی خدمات سے رابطہ کریں۔"),
            ("کتاب مجھے کیسے ملے گی؟", "واٹس ایپ پر آرڈر کریں اور ادائیگی جاز کیش، ایزی پیسہ یا بینک سے کریں۔ ادائیگی کی تصدیق کے بعد فائلیں واٹس ایپ پر بھیجی جائیں گی — عام طور پر چند گھنٹوں میں، مصروف دنوں میں اگلے کاروباری دن۔"),
            ("مجھے کیا ملے گا؟", "ایک ہی کتاب کے چار فارمیٹ — پرنٹ پی ڈی ایف، موبائل پی ڈی ایف، EPUB اور DOCX — ساتھ مفت مشق نامہ۔ فائلیں آپ کے ذاتی استعمال کے لیے واٹر مارک کے ساتھ ہوں گی۔"),
            ("کیا خریدنے سے پہلے پڑھ سکتا ہوں؟", "جی ہاں۔ ابتدائی صفحات — تعارف اور پہلے ابواب — اسی سائٹ پر مفت مطالعے کے لیے کھلے ہیں۔"),
            ("کیا مشق نامہ شامل ہے؟", "جی ہاں۔ ہر AIDE کتاب کے ساتھ مفت مشق نامہ آتا ہے، ہر باب کی مشقوں کے ساتھ۔"),
            ("اگر فائل خراب ہو تو؟", "خراب فائل یا غلط کتاب پر پہلے نئی کاپی بھیجی جائے گی۔ ہماری غلطی حل نہ ہو تو 7 دن میں مکمل رقم واپس۔"),
        ],
    ),
    "ar": dict(
        books="الكتب", aide_books="كتب AIDE", read_sample="اقرأ الصفحات الأولى",
        get_book="احصل على الكتاب عبر واتساب", add_cart="أضف إلى السلة",
        includes="كل سعر يشمل PDF للطباعة وPDF للهاتف وEPUB وDOCX وكراسة تمارين مجانية.",
        digital="نسخة رقمية · تُسلَّم عبر واتساب بعد تأكيد الدفع.",
        pages="صفحة", chapters="فصلًا", workbook_pages="صفحة من كراسة التمارين",
        lang_ur="الأردية", lang_en="الإنجليزية",
        who="لمن هذا الكتاب", inside="داخل الكتاب", how="كيف تحصل على هذا الكتاب",
        steps=[("اقرأ الصفحات الأولى مجانًا", "المقدمة والفصول الأولى مفتوحة للقراءة — قرّر والكتاب أمامك، لا على وعد."),
               ("اطلب عبر واتساب", "أرسل الطلب عبر واتساب وادفع بـ JazzCash أو Easypaisa أو تحويل بنكي."),
               ("استلم ملفاتك", "يصل إليك PDF للطباعة وPDF للهاتف وEPUB وDOCX وكراسة التمارين المجانية عبر واتساب، عادة خلال ساعات.")],
        formats="الصيغ المشمولة", price_h="السعر",
        founder_titles="مؤسس AIDE · مدرّب ومرشد",
        founder_line="مكتوبة من غرف توجيه حقيقية وبيوت باكستانية — دون نظرية مستوردة ودون نبرة محاضرة.",
        ladder_h="أين يقف هذا الكتاب", ladder_p="يعمل AIDE كسلّم. كل درجة كاملة بذاتها، وكل درجة تفتح باب التالية.",
        rung1_t="تقييم مجاني", rung1_p="ابدأ بتقييم ذاتي قصير وانظر نمطك بوضوح.", rung1_a="خذ تقييمًا مجانيًا",
        rung2_t="هذا الكتاب", rung2_p="اعمل على النمط بإيقاعك، مع كراسة التمارين المجانية.", rung2_a="أنت هنا",
        rung3_p="تعلّم مباشرة، في دفعة، مع ممارسة وملاحظات.", rung3_a="شاهد البرنامج",
        rung3_all_t="برامج AIDE", rung3_all_p="تعلّم مباشرة، في دفعة، مع ممارسة وملاحظات.", rung3_all_a="شاهد كل البرامج",
        rung4_t="توجيه فردي", rung4_p="اعمل على وضعك مباشرة، محادثة واحدة في كل مرة.", rung4_a="احجز مكالمة استكشاف مجانية",
        faq_h="أسئلة وإجابات",
        related="المزيد من", bundle_cta="وفّر مع الحزمة:", bundle_view="شاهد الحزمة",
        final_h="ابدأ بالصفحات الأولى", final_p="اقرأ أولًا. إن خاطب الكتاب بيتك، اطلبه عبر واتساب — وإن فضّلت الحديث، فمكالمة الاستكشاف الأولى لخمس عشرة دقيقة مجانية.",
        final_call="احجز مكالمة استكشاف مجانية",
        sample_note="الصفحات الأولى من هذا الكتاب مفتوحة للقراءة.",
        wa_msg=lambda t: f"السلام عليكم! أرغب في الحصول على كتاب «{t}».",
        faq=[
            ("هل هذا علاج طبي أو نفسي؟", "لا. هذا كتاب للتأمل والممارسة اليومية، مكتوب من خبرة التوجيه. لا يشخّص أي حالة ولا يعالجها. إن احتجت رعاية سريرية، فراجع مختصًا مؤهلًا — وإن كان أحد في البيت في خطر، فاتصل بخدمات الطوارئ المحلية أولًا."),
            ("كيف يصلني الكتاب؟", "اطلب عبر واتساب وادفع بـ JazzCash أو Easypaisa أو تحويل بنكي. بعد تأكيد الدفع تُرسل ملفاتك عبر واتساب — عادة خلال ساعات، وفي الأيام المزدحمة في يوم العمل التالي."),
            ("ماذا أستلم؟", "أربع صيغ للكتاب نفسه — PDF للطباعة وPDF للهاتف وEPUB وDOCX — إضافة إلى كراسة تمارين مجانية. الملفات تحمل علامة مائية لاستخدامك الشخصي."),
            ("هل يمكنني القراءة قبل الشراء؟", "نعم. الصفحات الأولى — المقدمة والفصول الأولى — مفتوحة للقراءة على هذا الموقع مجانًا."),
            ("هل كراسة التمارين مشمولة؟", "نعم. تأتي كراسة تمارين مجانية مع كل كتاب من كتب AIDE، بتمارين لكل فصل."),
            ("ماذا لو كان ملف تالفًا؟", "إن كان ملف تالفًا أو وصل كتاب خاطئ، تُرسل نسخة جديدة أولًا. وإن تعذّر إصلاح خطئنا، يُسترد المبلغ كاملًا خلال 7 أيام."),
        ],
    ),
}


def _pfx(loc):
    return "" if loc == "en" else "../"


def _title_lang(b):
    return "en" if b["lang"] == "en" else "ur"


def _meta_chips(loc, b):
    t = TXT[loc]
    lang = t["lang_en"] if b["lang"] == "en" else t["lang_ur"]
    ch = b.get("chapters_label") or f"{b['chapters']} {t['chapters']}"
    chips = [f"{b['pages']} {t['pages']}", str(ch),
             f"{b['workbook_pages']} {t['workbook_pages']}", lang]
    return "".join(f'<span class="chip">{esc(c)}</span>' for c in chips)


def _actions(loc, b, hero=False):
    t = TXT[loc]
    n = b["n"]
    wa = wa_link(t["wa_msg"](b["title"]))
    sample = f"{_pfx(loc)}samples/b{n}.html"
    parts = [f'<a class="btn magnetic" href="{sample}">{t["read_sample"]}</a>',
             f'<a class="btn ghost magnetic" href="{wa}" target="_blank" rel="noopener">{t["get_book"]}</a>']
    if loc == "ur":
        parts.append(f'<button class="btn magnetic cart-add" type="button" data-add="{n}">{t["add_cart"]}</button>')
    return f'<div class="bk-actions rv">{"".join(parts)}</div>'


def _ladder(loc, b):
    t = TXT[loc]
    slug = LADDER_PROG.get(b["cluster"])
    if slug:
        r3 = (f'<div class="bp-rung"><span class="bp-rung-k">3</span><h3>{esc(PROG_TITLES[loc][slug])}</h3>'
              f'<p>{t["rung3_p"]}</p><a href="programme-{slug}.html">{t["rung3_a"]}</a></div>')
    else:
        r3 = (f'<div class="bp-rung"><span class="bp-rung-k">3</span><h3>{t["rung3_all_t"]}</h3>'
              f'<p>{t["rung3_all_p"]}</p><a href="programmes.html">{t["rung3_all_a"]}</a></div>')
    return f"""<div class="bp-ladder rv">
      <div class="bp-rung"><span class="bp-rung-k">1</span><h3>{t["rung1_t"]}</h3><p>{t["rung1_p"]}</p><a href="assessments.html">{t["rung1_a"]}</a></div>
      <div class="bp-rung here"><span class="bp-rung-k">2</span><h3>{t["rung2_t"]}</h3><p>{t["rung2_p"]}</p><span class="bp-here">{t["rung2_a"]}</span></div>
      {r3}
      <div class="bp-rung"><span class="bp-rung-k">4</span><h3>{t["rung4_t"]}</h3><p>{t["rung4_p"]}</p><a href="coaching.html">{t["rung4_a"]}</a></div>
    </div>"""


def _faq(loc, b):
    t = TXT[loc]
    items = []
    for q, a in t["faq"]:
        items.append(f"""<div class="faq-item"><button class="faq-q" type="button" aria-expanded="false">{esc(q)}<span class="arr">+</span></button><div class="faq-a"><div>{esc(a)}</div></div></div>""")
    return "".join(items)


def _related(loc, b):
    t = TXT[loc]
    same = [x for x in BOOKS if x["cluster"] == b["cluster"] and x["n"] != b["n"]]
    # next three in cluster order, wrapping
    idx = [x["n"] for x in same]
    start = next((i for i, x in enumerate(same) if x["n"] > b["n"]), 0)
    picks = [same[(start + k) % len(same)] for k in range(min(3, len(same)))]
    cards = []
    for x in picks:
        tl = _title_lang(x)
        cards.append(f"""<article class="bk-card rv">
        <a class="bk-card-cover" href="book-{x["n"]}.html"><img src="{cover_of(x["n"])}" alt="{esc(x["title"])}"></a>
        <div class="bk-card-body">
          <span class="bk-card-k">{esc(cluster_name(loc, x["cluster"]))}</span>
          <h3 lang="{tl}"><a href="book-{x["n"]}.html">{esc(x["title"])}</a></h3>
          <p class="bk-card-sub" lang="{tl}">{esc(x["subtitle"])}</p>
          {price_html(loc, x["price"], x["opening_price"], cls="bk-card-price js-price")}
        </div>
      </article>""")
    return "".join(cards)


def _bundle_for(b):
    for bd in BUNDLES:
        if bd["members"] != "all" and b["n"] in bd["members"] and bd["name"] == b["bundle"]:
            return bd
    for bd in BUNDLES:
        if bd["members"] != "all" and b["n"] in bd["members"]:
            return bd
    return None


def catalog_json():
    books = {str(b["n"]): {"t": b["title"], "p": b["price"], "o": b["opening_price"]} for b in BOOKS}
    bundles = {}
    for bd in BUNDLES:
        key = "bnd-" + BUNDLE_KEY[bd["name"]]
        bundles[key] = {"t": bd["name"], "p": bd["price"], "o": bd["opening_price"]}
    return json.dumps({"opening": {"start": "2026-11-14", "end": "2026-12-31"},
                       "books": books, "bundles": bundles}, ensure_ascii=False)


def cart_html():
    return f"""<div class="cart-bar" id="cartBar" hidden>
  <button class="cart-bar-btn" id="cartOpen" type="button">کارٹ دیکھیں — <span id="cartCount">0</span> آئٹم · <span id="cartTotal">0</span> روپے<span id="cartGiftNote"></span></button>
</div>
<div class="cart-panel" id="cartPanel" hidden role="dialog" aria-modal="true" aria-labelledby="cartTitle">
  <div class="rd-backdrop" id="cartBackdrop"></div>
  <div class="cart-box">
    <div class="rd-head">
      <div class="rd-titles"><span class="rd-k">آپ کا انتخاب</span><h3 id="cartTitle">کارٹ</h3></div>
      <button class="rd-x" type="button" id="cartClose" aria-label="کارٹ بند کریں">✕</button>
    </div>
    <div class="cart-lines" id="cartLines"></div>
    <p class="cart-next" id="cartNext"></p>
    <div class="cart-sums" id="cartSums"></div>
    <ul class="cart-trust">
      <li>ہر کتاب چار فارمیٹ میں — پرنٹ، موبائل، ای بک، اور قابلِ تدوین فائل — ساتھ مفت مشق نامہ۔</li>
      <li>ترسیل عام طور پر چند گھنٹوں میں، مصروف دنوں میں اگلے کاروباری دن۔</li>
      <li>خراب فائل یا غلط کتاب پر پہلے نئی کاپی؛ ہماری غلطی حل نہ ہو تو 7 دن میں مکمل رقم واپس۔</li>
    </ul>
    <p class="cart-note">ادائیگی جاز کیش / ایزی پیسہ (<bdi>0317 9222029</bdi>) یا بینک سے ہوگی۔ آرڈر واٹس ایپ پر بھیجیں — رقم اکاؤنٹ میں دیکھ کر منظوری کے بعد کتابیں واٹس ایپ پر پہنچیں گی۔</p>
    <div class="bk-actions">
      <a class="btn magnetic" id="cartWa" href="#" target="_blank" rel="noopener">واٹس ایپ پر آرڈر بھیجیں</a>
      <button class="btn ghost" id="cartClear" type="button">کارٹ خالی کریں</button>
    </div>
  </div>
</div>
<script type="application/json" id="bookCatalog">{catalog_json()}</script>"""


def book_body(loc, b):
    t = TXT[loc]
    n = b["n"]
    hook, who = hook_who(loc, b)
    tl = _title_lang(b)
    cl = cluster_name(loc, b["cluster"])
    reg, op = b["price"], b["opening_price"]
    bd = _bundle_for(b)
    bundle_cta = ""
    if bd:
        key = BUNDLE_KEY[bd["name"]]
        bundle_cta = f"""<div class="bp-bundle-cta rv"><div><h3>{t["bundle_cta"]} {esc(bundle_name(loc, bd))}</h3>{price_html(loc, bd["price"], bd["opening_price"])}</div><a class="btn magnetic" href="bundle-{key}.html">{t["bundle_view"]}</a></div>"""
    steps = "".join(f'<li><b>{esc(s[0])}</b><p>{esc(s[1])}</p></li>' for s in t["steps"])
    cart = cart_html() if loc == "ur" else ""
    return f"""<main>
<section class="page-hero bp-hero"><div class="wrap">
  <p class="bp-crumb rv"><a href="books.html">{t["books"]}</a> · <a href="books.html#cat-{CLUSTER_SLUG[b["cluster"]]}">{esc(cl)}</a></p>
  <div class="bp-hero-grid">
    <div class="bp-hero-main">
      <span class="eyebrow rv">{esc(cl)} · {t["aide_books"]}</span>
      <p class="bp-problem rv">{esc(hook)}</p>
      <h1 class="rv" lang="{tl}">{esc(b["title"])}</h1>
      <p class="bp-promise rv" lang="{tl}">{esc(b["subtitle"])}</p>
      <div class="chips rv">{_meta_chips(loc, b)}</div>
      <div class="bp-buy rv">
        {price_html(loc, reg, op)}
        <p class="bp-includes">{t["includes"]}</p>
        {_actions(loc, b, hero=True)}
        <p class="bp-digital">{t["digital"]}</p>
      </div>
    </div>
    <div class="bp-hero-cover rv"><img src="{cover_of(n)}" alt="{esc(b["title"])}"></div>
  </div>
  <div class="bp-founder rv">
    <img src="imran-warm.webp" alt="{esc(author_name(loc, b))}">
    <div><b>{esc(author_name(loc, b))}</b><span>{t["founder_titles"]}</span><p>{t["founder_line"]}</p></div>
  </div>
</div></section>
<section style="padding-top:14px"><div class="wrap detail-grid">
  <div>
    <div class="sec-head rv"><h2>{t["who"]}</h2></div>
    <p class="bp-who rv">{esc(who)}</p>
    <div class="sec-head rv" style="margin-top:36px"><h2>{t["inside"]}</h2></div>
    <ol class="bk-toc rv" lang="{tl}">
{toc_html(n)}
    </ol>
    <div class="sec-head rv" style="margin-top:36px"><h2>{t["how"]}</h2></div>
    <ol class="bp-steps rv">{steps}</ol>
  </div>
  <aside class="fact-box rv">
    <h4>{t["formats"]}</h4>
    <div class="chips"><span class="chip">Print PDF</span><span class="chip">Mobile PDF</span><span class="chip">EPUB</span><span class="chip">DOCX</span><span class="chip">{esc(t["workbook_pages"].split()[0] if loc == "en" else "")}Free workbook</span></div>
    <h4>{t["price_h"]}</h4>
    {price_html(loc, reg, op)}
    <p class="bp-includes">{t["includes"]}</p>
    {_actions(loc, b)}
    <p class="bp-digital">{t["sample_note"]}</p>
  </aside>
</div></section>
<section style="padding-top:20px"><div class="wrap">
  <div class="sec-head rv"><h2>{t["ladder_h"]}</h2><p>{t["ladder_p"]}</p></div>
  {_ladder(loc, b)}
</div></section>
<section style="padding-top:20px"><div class="wrap bk-faq">
  <div class="sec-head rv"><h2>{t["faq_h"]}</h2></div>
  {_faq(loc, b)}
</div></section>
<section style="padding-top:20px"><div class="wrap">
  <div class="sec-head rv"><h2>{t["related"]} {esc(cl)}</h2></div>
  <div class="bk-grid">{_related(loc, b)}</div>
  {bundle_cta}
</div></section>
<section style="padding-top:8px"><div class="wrap"><div class="closing rv">
  <div class="closing-in"><h2>{t["final_h"]}</h2><p>{t["final_p"]}</p>
  <div class="cta-row"><a class="btn magnetic" href="{_pfx(loc)}samples/b{n}.html">{t["read_sample"]}</a><a class="btn ghost magnetic" href="coaching.html">{t["final_call"]}</a></div></div>
</div></div></section>
{cart}
</main>
"""


def bundle_body(loc, bd):
    t = TXT[loc]
    key = BUNDLE_KEY[bd["name"]]
    members = BOOKS if bd["members"] == "all" else [BOOK_BY_N[n] for n in bd["members"]]
    reg, op = bd["price"], bd["opening_price"]
    ind_sum = sum(x["price"] for x in members)
    ind_open = sum(x["opening_price"] for x in members)
    save = ind_open - op
    name = bundle_name(loc, bd)
    wa = wa_link(t["wa_msg"](name))
    cards = []
    for x in members:
        tl = _title_lang(x)
        cards.append(f"""<article class="bk-card rv">
        <a class="bk-card-cover" href="book-{x["n"]}.html"><img src="{cover_of(x["n"])}" alt="{esc(x["title"])}"></a>
        <div class="bk-card-body">
          <span class="bk-card-k">{esc(cluster_name(loc, x["cluster"]))}</span>
          <h3 lang="{tl}"><a href="book-{x["n"]}.html">{esc(x["title"])}</a></h3>
          <p class="bk-card-sub" lang="{tl}">{esc(x["subtitle"])}</p>
          {price_html(loc, x["price"], x["opening_price"], cls="bk-card-price js-price")}
        </div>
      </article>""")
    if loc == "ur":
        save_line = f"الگ الگ خریدنے پر افتتاحی قیمت {fmt(ind_open)} روپے — بنڈل میں {fmt(save)} روپے کی بچت۔"
        count_line = f"{len(members)} کتابیں · ہر کتاب کے ساتھ مفت مشق نامہ"
        buy_btns = f'<button class="btn magnetic" type="button" data-bundle="bnd-{key}">کارٹ میں ڈالیں</button><a class="btn ghost magnetic" href="{wa}" target="_blank" rel="noopener">واٹس ایپ پر بنڈل حاصل کریں</a>'
    elif loc == "ar":
        save_line = f"سعرها منفردة بسعر الافتتاح {fmt(ind_open)} روبية — توفير {fmt(save)} روبية في الحزمة."
        count_line = f"{len(members)} كتابًا · كراسة تمارين مجانية مع كل كتاب"
        buy_btns = f'<a class="btn magnetic" href="{wa}" target="_blank" rel="noopener">احصل على الحزمة عبر واتساب</a>'
    else:
        save_line = f"Bought one by one at opening prices: Rs {fmt(ind_open)} — the bundle saves Rs {fmt(save)}."
        count_line = f"{len(members)} books · a free workbook with every book"
        buy_btns = f'<a class="btn magnetic" href="{wa}" target="_blank" rel="noopener">Get this bundle on WhatsApp</a>'
    cart = cart_html() if loc == "ur" else ""
    return f"""<main>
<section class="page-hero bp-hero"><div class="wrap">
  <p class="bp-crumb rv"><a href="books.html">{t["books"]}</a> · {esc(name)}</p>
  <span class="eyebrow rv">{t["aide_books"]}</span>
  <h1 class="rv">{esc(name)}</h1>
  <p class="bp-promise rv">{esc(count_line)}</p>
  <div class="bp-buy rv">
    {price_html(loc, reg, op)}
    <p class="bp-includes">{esc(save_line)}</p>
    <p class="bp-includes">{t["includes"]}</p>
    <div class="bk-actions rv">{buy_btns}</div>
    <p class="bp-digital">{t["digital"]}</p>
  </div>
</div></section>
<section style="padding-top:14px"><div class="wrap">
  <div class="sec-head rv"><h2>{t["inside"]}</h2></div>
  <div class="bk-grid">{"".join(cards)}</div>
</div></section>
<section style="padding-top:20px"><div class="wrap bk-faq">
  <div class="sec-head rv"><h2>{t["faq_h"]}</h2></div>
  {_faq(loc, members[0])}
</div></section>
<section style="padding-top:8px"><div class="wrap"><div class="closing rv">
  <div class="closing-in"><h2>{t["final_h"]}</h2><p>{t["final_p"]}</p>
  <div class="cta-row"><a class="btn magnetic" href="{wa}" target="_blank" rel="noopener">{t["get_book"]}</a><a class="btn ghost magnetic" href="books.html">{t["books"]}</a></div></div>
</div></div></section>
{cart}
</main>
"""


# ---------- catalogue (books.html) for EN/AR; UR catalogue stays in build_books.py ----------
CAT_TXT = {
    "en": dict(
        eyebrow="Books", h1="Books that change homes.",
        lead="55 books: marriage, home, parenting, heart and mind, community, and leadership. Written from real coaching rooms and Pakistani homes — no imported theory, no lecture tone. The opening pages of every book are open for reading.",
        digital="Digital books available. The print edition is not available at the moment.",
        opening="<b>Opening offer — 14 November to 31 December 2026:</b> 20% off every book and bundle. Bundles carry a permanent 40% discount, and the opening 20% applies on top of it. Regular prices apply from 1 January 2027.",
        jump_bundles="Bundles", jump_faq="Questions",
        bundles_eyebrow="Bundles", bundles_h="Themed bundles — a permanent 40% saving",
        bundles_p="Every bundle is priced permanently below the sum of its books. <span data-open-only>During the opening period, a further 20% applies on top.</span>",
        books_word="books", indiv="Bought singly", bundle_price="Bundle price", opening_save="Opening saving",
        opening_price="Opening price — until 31 December 2026", perbook="About", perbook2="per book",
        bundle_note="A free workbook comes with every book.",
        view_bundle="View the bundle", get_bundle="Get it on WhatsApp",
        show_books="See the books included", all_books="All 55 books in the catalogue — across all six themed sections.",
        view_book="View the book page", get_book="Get it",
        author_eyebrow="The Author", author_h="Imran Aslam",
        author_p="Founder of AIDE — life coach & trainer. These books grow out of his coaching rooms and AIDE's marriage and parenting work: the same rooms, the same questions, now on paper.",
        author_a="More about Imran",
        cluster_intro={
            "شادی مجموعہ": "The conversations before nikah, the first year of marriage, searching for a match, delay, the journey after separation, and making marriage easier.",
            "گھر، رشتے اور کردار": "Leading a home, forbearance, financial calm, in-laws, the manners of conversation, gratitude and affection, apology, envy, reconciliation, and the rights of relatives.",
            "والدین مجموعہ": "A child's anger, the first five years, the school years, adolescence, raising daughters and sons, the only child, special needs, and grandparents.",
            "دل، ذہن اور زمانہ": "Leadership as a trust, mental tiredness, work outside the home, beginning again after crisis, a man's burden, screens, social media, youth, culture, food, worship, and the family in crisis.",
            "کمیونٹی و فلاح": "Festivals and occasions, family documents, the threshold of old age, neighbourhood and hospitality, caring for orphans, zakat and charity, and the rights of domestic workers.",
            "قیادت سیریز": "The art of selling, corporate culture, business leadership, team building, and customer trust — a joint series by Irfan Aslam and Imran Aslam.",
        },
    ),
    "ar": dict(
        eyebrow="الكتب", h1="كتب تغيّر البيوت.",
        lead="55 كتابًا: الزواج والبيت والوالدية والقلب والعقل والمجتمع والقيادة. مكتوبة من غرف توجيه حقيقية وبيوت باكستانية — دون نظرية مستوردة ودون نبرة محاضرة. الصفحات الأولى من كل كتاب مفتوحة للقراءة.",
        digital="الكتب الرقمية متاحة. الطبعة المطبوعة غير متاحة حاليًا.",
        opening="<b>عرض الافتتاح — 14 نوفمبر إلى 31 ديسمبر 2026:</b> خصم 20% على كل كتاب وكل حزمة. تحمل الحزم خصمًا دائمًا قدره 40%، وينطبق خصم الافتتاح 20% فوقه. تسري الأسعار المعتادة من 1 يناير 2027.",
        jump_bundles="الحزم", jump_faq="الأسئلة",
        bundles_eyebrow="الحزم", bundles_h="حزم موضوعية — توفير دائم 40%",
        bundles_p="كل حزمة مسعّرة دائمًا دون مجموع كتبها. <span data-open-only>وخلال فترة الافتتاح ينطبق خصم إضافي 20% فوقه.</span>",
        books_word="كتابًا", indiv="منفردة", bundle_price="سعر الحزمة", opening_save="توفير الافتتاح",
        opening_price="سعر الافتتاح — حتى 31 ديسمبر 2026", perbook="نحو", perbook2="لكل كتاب",
        bundle_note="كراسة تمارين مجانية مع كل كتاب.",
        view_bundle="شاهد الحزمة", get_bundle="احصل عليها عبر واتساب",
        show_books="شاهد الكتب المشمولة", all_books="كل الكتب الـ55 في الفهرس — عبر الأقسام الموضوعية الستة.",
        view_book="شاهد صفحة الكتاب", get_book="احصل عليه",
        author_eyebrow="المؤلف", author_h="عمران أسلم",
        author_p="مؤسس AIDE — مدرّب حياة ومدرّب. تنمو هذه الكتب من غرف توجيهه ومن عمل AIDE في الزواج والوالدية: الغرف نفسها، والأسئلة نفسها، الآن على الورق.",
        author_a="المزيد عن عمران",
        cluster_intro={
            "شادی مجموعہ": "المحادثات قبل النكاح، والسنة الأولى من الزواج، والبحث عن شريك، والتأخر، والرحلة بعد الانفصال، وتيسير الزواج.",
            "گھر، رشتے اور کردار": "قيادة البيت، والحِلم، والسكون المالي، والأصهار، وآداب المحادثة، والشكر والمودة، والاعتذار، والحسد، والإصلاح، وحقوق الأقارب.",
            "والدین مجموعہ": "غضب الطفل، والسنوات الخمس الأولى، وسنوات المدرسة، والمراهقة، وتربية البنات والأبناء، والطفل الوحيد، والاحتياجات الخاصة، والأجداد.",
            "دل، ذہن اور زمانہ": "القيادة أمانة، والتعب الذهني، والعمل خارج البيت، والبداية بعد الأزمة، وعبء الرجل، والشاشات، ووسائل التواصل، والشباب، والثقافة، والطعام، والعبادة، والعائلة في الأزمة.",
            "کمیونٹی و فلاح": "الأعياد والمناسبات، ووثائق العائلة، وعتبة الشيخوخة، والجوار والضيافة، وكفالة اليتيم، والزكاة والصدقات، وحقوق خدم البيوت.",
            "قیادت سیریز": "فن البيع، وثقافة الشركات، وقيادة الأعمال، وبناء الفريق، وثقة الزبون — سلسلة مشتركة لعرفان أسلم وعمران أسلم.",
        },
    ),
}


def _cat_card(loc, b):
    t = TXT[loc]
    ct = CAT_TXT[loc]
    n = b["n"]
    tl = _title_lang(b)
    hook, who = hook_who(loc, b)
    lang = t["lang_en"] if b["lang"] == "en" else t["lang_ur"]
    facts = f"{b['pages']} {t['pages']} · {b['chapters']} {t['chapters']}"
    wa = wa_link(t["wa_msg"](b["title"]))
    return f"""<article class="bk-card rv" id="card-{n}">
  <a class="bk-card-cover" href="book-{n}.html"><img src="{cover_of(n)}" alt="{esc(b["title"])}"></a>
  <div class="bk-card-body">
    <p class="bk-card-k">{lang} · {esc(cluster_name(loc, b["cluster"]))}</p>
    <h3 lang="{tl}"><a href="book-{n}.html">{esc(b["title"])}</a></h3>
    <p class="bk-card-sub" lang="{tl}">{esc(b["subtitle"])}</p>
    <p class="bk-card-copy">{esc(who)}</p>
    <p class="bk-card-facts">{esc(facts)}</p>
    <p class="bk-card-author">{esc(author_name(loc, b))}</p>
    {price_html(loc, b["price"], b["opening_price"], cls="bk-card-price js-price")}
    <div class="bk-card-actions">
      <a class="btn sm" href="book-{n}.html">{ct["view_book"]}</a>
      <a class="btn ghost sm" href="{wa}" target="_blank" rel="noopener">{ct["get_book"]}</a>
    </div>
    <p class="bk-card-links"><a class="lnk" href="samples/b{n}.html">{t["read_sample"]}</a></p>
  </div>
</article>"""


def _cat_bundle(loc, bd):
    t = TXT[loc]
    ct = CAT_TXT[loc]
    key = BUNDLE_KEY[bd["name"]]
    members = BOOKS if bd["members"] == "all" else [BOOK_BY_N[n] for n in bd["members"]]
    count = len(members)
    indiv = sum(x["price"] for x in members)
    saving = indiv - bd["opening_price"]
    pb = int(bd["opening_price"] / count + 0.5)
    featured = " bk-bundle-feat" if key == "full" else ""
    if bd["members"] == "all":
        titles_html = f'<p class="bk-bundle-all">{ct["all_books"]}</p>'
    else:
        lis = "".join(f'<li><a href="book-{x["n"]}.html">{esc(x["title"])}</a></li>' for x in members)
        titles_html = f'<details class="bk-bundle-titles"><summary>{ct["show_books"]}</summary><ul>{lis}</ul></details>'
    wa = wa_link(t["wa_msg"](bundle_name(loc, bd)))
    return f"""<article class="bk-bundle rv{featured}">
    <h3><a href="bundle-{key}.html">{esc(bundle_name(loc, bd))}</a></h3>
    <p class="bk-bundle-count">{count} {ct["books_word"]}</p>
    {titles_html}
    <div class="js-bundle" data-loc="{loc}" data-indiv="{indiv}" data-regular="{bd["price"]}" data-opening="{bd["opening_price"]}" data-count="{count}">
    <p class="bk-bundle-sums">{ct["indiv"]}: <s>{fmt(indiv)}</s> · {ct["bundle_price"]}: {fmt(bd["price"])} · {ct["opening_save"]}: {fmt(saving)}</p>
    <p class="bk-bundle-price"><b>{fmt(bd["opening_price"])}</b> <span>{ct["opening_price"]}</span></p>
    <p class="bk-perbook">{ct["perbook"]} <b>{fmt(pb)}</b> {ct["perbook2"]}</p>
    </div>
    <p class="bk-bundle-note">{ct["bundle_note"]}</p>
    <div class="bk-actions">
      <a class="btn magnetic" href="bundle-{key}.html">{ct["view_bundle"]}</a>
      <a class="btn ghost magnetic" href="{wa}" target="_blank" rel="noopener">{ct["get_bundle"]}</a>
    </div>
  </article>"""


def catalogue_body(loc):
    t = TXT[loc]
    ct = CAT_TXT[loc]
    jump = "".join(f'<a href="#cat-{CLUSTER_SLUG[c]}">{esc(cluster_name(loc, c))}</a>' for c in GROUPING)
    bundles_html = "".join(_cat_bundle(loc, bd) for bd in BUNDLES)
    sections = []
    for cluster in GROUPING:
        members = [b for b in BOOKS if b["cluster"] == cluster]
        cards = "".join(_cat_card(loc, b) for b in members)
        sections.append(f"""<section id="cat-{CLUSTER_SLUG[cluster]}" style="padding-top:34px"><div class="wrap">
  <div class="sec-head rv"><span class="eyebrow">{esc(cluster_name(loc, cluster))}</span><h2 style="font-size:30px">{esc(cluster_name(loc, cluster))} — {len(members)} {ct["books_word"]}</h2>
  <p class="bk-sec-lead">{esc(ct["cluster_intro"][cluster])}</p></div>
  <div class="bk-grid">{cards}</div>
</div></section>""")
    return f"""<main>
<section class="page-hero light"><div class="wrap">
  <span class="eyebrow rv">{ct["eyebrow"]}</span>
  <h1 class="rv">{ct["h1"]}</h1>
  <p class="lead rv">{ct["lead"]}</p>
  <p class="rv" style="font-size:13px;color:#3A4552;margin-top:14px">{ct["digital"]}</p>
</div></section>
<section style="padding-top:6px"><div class="wrap">
  <div class="bk-open rv" data-open-only>{ct["opening"]}</div>
  <nav class="bk-jump rv"><a href="#bundles">{ct["jump_bundles"]}</a>{jump}<a href="#faq">{ct["jump_faq"]}</a></nav>
</div></section>
<section id="bundles" style="padding-top:34px"><div class="wrap">
  <div class="sec-head rv"><span class="eyebrow">{ct["bundles_eyebrow"]}</span><h2 style="font-size:30px">{ct["bundles_h"]}</h2>
  <p class="bk-sec-lead">{ct["bundles_p"]}</p></div>
  <div class="bk-bundle-grid">{bundles_html}</div>
</div></section>
{"".join(sections)}
<section id="faq" style="padding-top:34px"><div class="wrap">
  <div class="sec-head rv"><span class="eyebrow">{ct["jump_faq"]}</span><h2 style="font-size:30px">{t["faq_h"]}</h2></div>
  <div class="bk-faq">{_faq(loc, BOOKS[0])}</div>
</div></section>
<section style="padding-top:8px"><div class="wrap">
  <div class="big-cta rv"><span class="eyebrow">{ct["author_eyebrow"]}</span><h2>{ct["author_h"]}</h2><p>{ct["author_p"]}</p><a class="btn ghost magnetic" href="about.html">{ct["author_a"]}</a></div>
</div></section>
</main>
<script>
(function(){{function go(){{var m=/^#book(\\d+)$/.exec(location.hash||'');if(m){{var q=location.search||'';location.replace('book-'+m[1]+'.html'+q);}}}}go();window.addEventListener('hashchange',go);}})();
</script>
"""
