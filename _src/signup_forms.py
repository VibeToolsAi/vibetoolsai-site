# MailerLite sign-up forms embedded on free product pages (rule 22.11: every free product collects emails).
# Two MailerLite forms per lead magnet: one without marketing consent (delivery only), one with consent.
# The page's JS posts to the consent form only when the visitor ticks the separate, unticked box.
# Endpoint: https://assets.mailerlite.com/jsonp/<account>/forms/<form_id>/subscribe (double opt-in on).
ML_ACCOUNT = "2745036"
SIGNUP = {
    "hlzeqi": {  # Where It All Is (Kept Kindly, EN) -> groups "KK – Checklist (all)" / + "KK – Emails OK (consent v1.2)"
        "plain": "204846007616275594",
        "consent": "204846008281072930",
        "lang": "en",
        "button": "Email me the free sheet",
        "consent_text": ("Yes, also send me Kept Kindly emails: a short welcome series, one practical email a week, "
                         "news about new planners and occasional offers. I can unsubscribe at any time."),
    },
    "free-ksef-licznik-10k": {
        "plain": "205191071391548946",
        "consent": "205191072771475245",
        "lang": "pl",
        "button": "Wyślij mi licznik na e-mail",
        "consent_text": ("Tak, wysyłajcie mi też maile VibeToolsAI o KSeF i narzędziach dla JDG: praktyczne wskazówki, "
                         "nowe produkty i okazjonalne oferty. Mogę się wypisać w każdej chwili."),
    },
    "dmiiwi": {  # The 10-Job AI Test (EN) -> groups "10-Job AI Test (all)" / + "VibeToolsAI EN – Emails OK (consent v1)"
        "plain": "207330061841336278",
        "consent": "207330063411054102",
        "lang": "en",
        "button": "Get the free test",
        # No delivery email (MailerLite Free: 3 active automations already in use): the download page opens right after sign-up.
        "direct": "/free/10-job-ai-test/",
        "consent_text": ("Yes, also send me VibeToolsAI emails: practical tips on using AI in a small business, "
                         "new tools and occasional offers. I can unsubscribe at any time."),
    },
}
