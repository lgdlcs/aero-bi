import base64
import re
from pathlib import Path
import pymupdf
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).parent
TEMPLATES_DIR = BASE_DIR / "templates"
OUTPUT_DIR = BASE_DIR
HEADER = (TEMPLATES_DIR / "header.html").read_text(encoding="utf-8")
A4_VIEWPORT = {"width": 794, "height": 1123}
PX_TO_PT = 0.75
TEXT_FIELD_HEIGHT_PT = 13
TEXT_SELECTOR = ".line, .form-field, .blank, .qty"
CHECKBOX_SELECTOR = ".checkbox, .box"
FIELD_BOXES_JS = """([textSelector, checkboxSelector]) =>
  [...document.querySelectorAll(`${textSelector}, ${checkboxSelector}`)].map(element => {
    const r = element.getBoundingClientRect();
    const kind = element.matches(checkboxSelector) ? "checkbox" : "text";
    return {kind, left: r.left, top: r.top + window.scrollY, right: r.right, bottom: r.bottom + window.scrollY};
  })"""
LOGO_URI = "data:image/png;base64," + base64.b64encode((TEMPLATES_DIR / "logo.png").read_bytes()).decode()

TANDEM_PRICES = [
    {"label_fr": "Formule Classique (enfant)", "label_en": "Classic (child)", "price": 100},
    {"label_fr": "Formule Classique (adulte)", "label_en": "Classic (adult)", "price": 110},
    {"label_fr": "Formule Performance", "label_en": "Performance", "price": 125},
    {"label_fr": "Formule Sport", "label_en": "Sport", "price": 125},
    {"label_fr": "Formule Pédagogique", "label_en": "Educational", "price": 125},
    {"label_fr": "Formule Must", "label_en": "Must", "price": 135},
    {"label_fr": "Formule La Totale", "label_en": "The Full Experience", "price": 145},
]

SPEEDRIDING_PRICES = [
    {"sessions_fr": "1 séance *", "sessions_en": "1 session *", "group": 115, "individual": 240},
    {"sessions_fr": "2 séances *", "sessions_en": "2 sessions *", "group": 210, "individual": 480},
    {"sessions_fr": "3 séances *", "sessions_en": "3 sessions *", "group": 290, "individual": 720},
    {"sessions_fr": "4 séances *", "sessions_en": "4 sessions *", "group": 360, "individual": 960},
    {"sessions_fr": "5 séances *", "sessions_en": "5 sessions *", "group": 420, "individual": 1200},
]

STRINGS = {
    "fr": {
        "bon_cadeau": {
            "reservation_title": "BON DE RÉSERVATION",
            "send_to_email": "À renvoyer par e-mail à : AERO-BI@HOTMAIL.FR",
            "instructions_text": "À réception, nous vous envoyons par mail un RIB pour le règlement. Vous payez.<br>À réception du paiement, nous vous faisons parvenir le bon suivant votre souhait :",
            "email_delivery_option": "Je veux recevoir par e-mail le bon à imprimer",
            "email_label": "Mon adresse e-mail :",
            "post_delivery_option": "Je veux recevoir le bon par la poste à mon adresse :",
            "beneficiary_title": "BÉNÉFICIAIRE DU BON CADEAU",
            "beneficiary_note": "! Ce nom sera inscrit sur le bon cadeau",
            "name_label": "NOM / PRÉNOM :",
            "address_label": "ADRESSE :",
            "postal_code_label": "CODE POSTAL :",
            "city_label": "VILLE :",
            "tandem_title": "VOL BIPLACE PARAPENTE",
            "speedriding_title": "SPEED RIDING",
            "check_boxes_text": "(Cochez la ou les cases correspondantes et la quantité désirée)",
            "total_label": "TOTAL",
            "group_label": "En groupe",
            "individual_label": "En individuel",
            "quantity_label": "(Quantité)",
            "footnote_text": "* Une séance correspond à une demi-journée, le matin ou l'après-midi",
            "xl_line1": "FORMULE XL",
            "xl_line2": "REPORTAGE PHOTO + VIDÉO OFFERT",
        },
        "inscription": {
            "title": "Formulaire d'inscription",
            "name_label": "NOM :",
            "firstname_label": "PRÉNOM :",
            "gender_label": "SEXE :",
            "male_label": "MASCULIN",
            "female_label": "FÉMININ",
            "address_label": "ADRESSE :",
            "postal_code_label": "CODE POSTAL :",
            "city_label": "VILLE :",
            "email_label": "E-MAIL :",
            "phone_label": "PORTABLE :",
            "weight_label": "POIDS :",
            "period_label": "PÉRIODE CHOISIE :",
            "from_label": "du",
            "to_label": "au",
            "date_label": "DATE :",
            "signature_label": "SIGNATURE :",
            "form_instructions_title": "Formulaire à renvoyer rempli,",
            "form_instructions": "par mail à : aero-bi@hotmail.fr<br>ou<br>par courrier à : Pascal Leclerc, 64 chemin des plaines, 74430 Seytroux",
            "deposit_instructions": "Pour valider votre inscription 50 euros d'arrhes vous sont demandés.",
            "bank_transfer_option": "je paye les arrhes par virement, j'attends donc votre RIB.",
            "cheque_option": "je vous envoie un chèque de 50 euros, à l'ordre de AERO-BI, à l'adresse suivante : Pascal Leclerc, 64 chemin des plaines, 74430 Seytroux.",
        },
    },
    "en": {
        "bon_cadeau": {
            "reservation_title": "BOOKING FORM",
            "send_to_email": "Send by email to: AERO-BI@HOTMAIL.FR",
            "instructions_text": "Upon receipt, we will email you our bank details for payment. You pay.<br>Once payment is received, we will send you the voucher as you wish:",
            "email_delivery_option": "I want to receive the voucher by email to print",
            "email_label": "My email address:",
            "post_delivery_option": "I want to receive the voucher by post at my address:",
            "beneficiary_title": "GIFT VOUCHER RECIPIENT",
            "beneficiary_note": "! This name will be written on the gift voucher",
            "name_label": "SURNAME / FIRST NAME:",
            "address_label": "ADDRESS:",
            "postal_code_label": "POSTCODE:",
            "city_label": "CITY:",
            "tandem_title": "TANDEM PARAGLIDING FLIGHT",
            "speedriding_title": "SPEED RIDING",
            "check_boxes_text": "(Check the corresponding box(es) and desired quantity)",
            "total_label": "TOTAL",
            "group_label": "Group",
            "individual_label": "Individual",
            "quantity_label": "(Quantity)",
            "footnote_text": "* One session corresponds to a half-day, morning or afternoon",
            "xl_line1": "XL PACKAGE",
            "xl_line2": "FREE PHOTO + VIDEO SHOOT",
        },
        "inscription": {
            "title": "Registration form",
            "name_label": "SURNAME:",
            "firstname_label": "FIRST NAME:",
            "gender_label": "GENDER:",
            "male_label": "MALE",
            "female_label": "FEMALE",
            "address_label": "ADDRESS:",
            "postal_code_label": "POSTCODE:",
            "city_label": "CITY:",
            "email_label": "EMAIL:",
            "phone_label": "MOBILE:",
            "weight_label": "WEIGHT:",
            "period_label": "CHOSEN DATES:",
            "from_label": "from",
            "to_label": "to",
            "date_label": "DATE:",
            "signature_label": "SIGNATURE:",
            "form_instructions_title": "Please return this completed form",
            "form_instructions": "by email to: aero-bi@hotmail.fr<br>or<br>by post to: Pascal Leclerc, 64 chemin des plaines, 74430 Seytroux, France",
            "deposit_instructions": "A 50 euro deposit is required to confirm your booking.",
            "bank_transfer_option": "I will pay the deposit by bank transfer, please send me your bank details.",
            "cheque_option": "I am sending a 50 euro cheque payable to AERO-BI to: Pascal Leclerc, 64 chemin des plaines, 74430 Seytroux, France.",
        },
    },
}


INSCRIPTION_FORMS = {
    "inscription-stage": {
        "fr": {
            "subtitle": 'Stage : <span class="choice"><span class="box"></span>Parapente</span><span class="choice"><span class="box"></span>Mini voile</span>',
            "extra_option": "",
            "extra_field": "",
        },
        "en": {
            "subtitle": 'Course: <span class="choice"><span class="box"></span>Paragliding</span><span class="choice"><span class="box"></span>Mini-wing</span>',
            "extra_option": "",
            "extra_field": "",
        },
    },
    "inscription-speedriding": {
        "fr": {
            "subtitle": "Stage Speed Riding",
            "extra_option": '<div class="indent"><span class="box"></span>J\'OPTE POUR L\'OPTION FORMATION INDIVIDUELLE</div>',
            "extra_field": '<div class="indent">NOMBRE DE DEMI-JOURNÉES : <span class="blank"></span></div>',
        },
        "en": {
            "subtitle": "Speed Riding Course",
            "extra_option": '<div class="indent"><span class="box"></span>I WOULD LIKE PRIVATE TUITION</div>',
            "extra_field": '<div class="indent">NUMBER OF HALF-DAYS: <span class="blank"></span></div>',
        },
    },
}


def simple_render(template, context):
    result = template
    for key, value in context.items():
        if isinstance(value, list):
            list_pattern = re.compile(
                r'\{\{#' + key + r'\}\}(.*?)\{\{/' + key + r'\}\}',
                re.DOTALL
            )
            match = list_pattern.search(result)
            if match:
                item_template = match.group(1)
                rendered_items = []
                for item in value:
                    rendered_item = item_template
                    for item_key, item_value in item.items():
                        rendered_item = rendered_item.replace(f"{{{{{item_key}}}}}", str(item_value))
                    rendered_items.append(rendered_item)
                result = list_pattern.sub(lambda _: "".join(rendered_items), result)
        else:
            result = result.replace(f"{{{{{key}}}}}", str(value))
    return result


def render_template(name, context):
    template = (TEMPLATES_DIR / name).read_text(encoding="utf-8")
    html = simple_render(simple_render(template, {"header": HEADER, **context}), {"logo_uri": LOGO_URI})
    leftover = re.findall(r"\{\{[^}]*\}\}", html)
    if leftover:
        raise ValueError(f"{name}: unfilled placeholders {sorted(set(leftover))}")
    return html


def generate_bon_cadeau(lang):
    strings = STRINGS[lang]["bon_cadeau"]

    tandem_prices = []
    for item in TANDEM_PRICES:
        tandem_prices.append({
            "label": item[f"label_{lang}"],
            "price": item["price"],
        })

    speedriding_prices = []
    for item in SPEEDRIDING_PRICES:
        speedriding_prices.append({
            "sessions": item[f"sessions_{lang}"],
            "group_label": strings["group_label"],
            "group_price": item["group"],
            "individual_label": strings["individual_label"],
            "individual_price": item["individual"],
            "quantity_label": strings["quantity_label"],
        })

    return render_template("bon-cadeau.html", {
        **strings,
        "tandem_prices": tandem_prices,
        "speedriding_prices": speedriding_prices,
    })


def generate_inscription(form, lang):
    return render_template("inscription.html", {
        **STRINGS[lang]["inscription"],
        **INSCRIPTION_FORMS[form][lang],
    })


def field_widget(box, index):
    widget = pymupdf.Widget()
    left, right, bottom = (box[key] * PX_TO_PT for key in ("left", "right", "bottom"))
    if box["kind"] == "checkbox":
        widget.field_type = pymupdf.PDF_WIDGET_TYPE_CHECKBOX
        widget.rect = pymupdf.Rect(left, box["top"] * PX_TO_PT, right, bottom)
    else:
        widget.field_type = pymupdf.PDF_WIDGET_TYPE_TEXT
        widget.rect = pymupdf.Rect(left, bottom - TEXT_FIELD_HEIGHT_PT, right, bottom)
        widget.text_fontsize = 9
    widget.field_name = f"{box['kind']}_{index}"
    widget.border_width = 0
    return widget


def render_pdf(page, html_content, output_path):
    page.set_content(html_content)
    boxes = page.evaluate(FIELD_BOXES_JS, [TEXT_SELECTOR, CHECKBOX_SELECTOR])
    document = pymupdf.open(stream=page.pdf(format="A4", print_background=True), filetype="pdf")
    if len(document) != 1:
        raise ValueError(f"{output_path}: expected 1 page, got {len(document)}")
    for index, box in enumerate(boxes):
        document[0].add_widget(field_widget(box, index))
    document.save(output_path)


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport=A4_VIEWPORT)
        page.emulate_media(media="print")
        for lang, suffix in (("fr", ""), ("en", "-en")):
            outputs = {
                "bon-cadeau": generate_bon_cadeau(lang),
                "inscription-stage": generate_inscription("inscription-stage", lang),
                "inscription-speedriding": generate_inscription("inscription-speedriding", lang),
            }
            for name, html in outputs.items():
                output = OUTPUT_DIR / f"{name}{suffix}.pdf"
                render_pdf(page, html, str(output))
                print(f"Generated: {output}")
        browser.close()


if __name__ == "__main__":
    main()
