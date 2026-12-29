#!/usr/bin/env python3
"""P0/P1/P2 SEO/GEO, conversion, curation, and HyperOS 4 + iOS UI/UX upgrades for udcemon.me."""
import html as _html
import json
import re

SITE_ORIGIN = "https://udcemon.me"
LASTMOD = "2026-12-29"
CONTACT_EMAIL = "emonbaluahat@gmail.com"
WHATSAPP_URL = "https://wa.me/8801336710020"
WHATSAPP_NUM = "01336710020"
LINKEDIN_URL = "https://www.linkedin.com/in/emon-repdoc"

# Private, client-specific, or WIP/preview pages removed from public index & redirected
REMOVED_SLUGS = {
    "project-private-br-dataset",
    "project-arif-vai-account-report",
    "project-unpaid-amount-script",
    "project-homepage-redesign-preview",
    "project-this-portfolio-preview",
    "experience-dataset-maintainer-private-br-dataset",
}

FLAGSHIP_SLUGS = [
    "project-repdoc",
    "project-bdris-tools",
    "project-vidgrab",
    "project-bdris-pdf-download",
    "project-pocketserver",
    "project-design-skill",
]

OPERATOR_TOOL_SLUGS = {
    "project-birth-book-converter",
    "project-birth-correction-form-tool",
    "project-birth-registration-form-tool",
    "project-death-registration-form-tool",
    "project-prottoyon-collection",
    "project-smart-nid-tool",
    "project-voter-list-converter",
    "project-office-files-library",
    "project-pdf-tools",
    "project-cv-maker",
    "project-operator-support-desk",
    "project-saved-drafts-system",
    "project-template-showcase",
    "project-extension-dashboard",
    "project-extension-print-download",
    "project-draft-relay-link",
    "project-temp-mail-tool",
}

PROJ_LOGOS = {
    "project-repdoc": ("/assets/img/logo-repdoc.webp", "Repdoc logo"),
    "project-vidgrab": ("/assets/img/logo-vidgrab.webp", "VidGrab logo"),
    "project-bdris-pdf-download": ("/assets/img/logo-bdris-pdf.webp", "BDRIS PDF Download logo"),
}

# Upgraded EN SEO titles & descriptions blending personal brand + Bangladesh problem-intent
EN_SEO_OVERRIDES = {
    "index.html": (
        "Md Abdullah Al Emon — UDC & BDRIS Tools, Repdoc & Web/Android Developer (Bogura, Bangladesh)",
        "Founder of Repdoc & BDRIS Tools in Bogura, Bangladesh. Field-tested Union Parishad & UDC software, Bangla prottoyon templates, birth registration helpers, and Android apps.",
    ),
    "projects.html": (
        "Projects — Repdoc, BDRIS Tools, VidGrab & UDC Software | Md Abdullah Al Emon",
        "Curated flagship products and Union Parishad / UDC operator tools built by Md Abdullah Al Emon in Bogura, Bangladesh — including Repdoc, BDRIS Tools, VidGrab, and Chrome extensions.",
    ),
    "services.html": (
        "Web, Android & UDC/BDRIS Software Services in Bangladesh — Md Abdullah Al Emon",
        "Field-tested web tools, BDRIS application helpers, Bangla prottoyon template systems, Android apps, and Chrome extensions for Union Parishad, UDC, and computer-shop operators in Bangladesh.",
    ),
    "project-repdoc.html": (
        "Repdoc — Bangla Prottoyon, Document Templates & UDC Operator Platform | Md Abdullah Al Emon",
        "Repdoc (repdoc.xyz) is a Bangla document-template, prottoyon (certificate), and operator tool platform built for Union Parishad, UDC, and computer-shop desks across Bangladesh.",
    ),
    "project-bdris-tools.html": (
        "BDRIS Tools — Birth, Death & Correction Application Helpers for Operators | Md Abdullah Al Emon",
        "BDRIS Tools (tools.repdoc.xyz) helps Union Parishad, UDC, and computer-shop operators in Bangladesh prepare birth registration, death registration, and correction forms faster.",
    ),
    "project-vidgrab.html": (
        "VidGrab — Android Video & Audio Downloader App (Kotlin) | Md Abdullah Al Emon",
        "VidGrab is an open-source Kotlin Android browser and media downloader app built by Md Abdullah Al Emon with download management, shields, and extension support.",
    ),
    "project-bdris-pdf-download.html": (
        "BDRIS PDF Download — Chrome Extension for BDRIS Operators | Md Abdullah Al Emon",
        "Chrome extension built for Union Parishad and UDC operators in Bangladesh to streamline printing and PDF saving workflows on the BDRIS portal.",
    ),
    "consultation.html": (
        "1-on-1 Bangla Consultation — BDRIS Tools, UDC Desk Setup & Web/Android | Md Abdullah Al Emon",
        "Book a plain-Bangla 1-on-1 desk consultation on BDRIS Tools setup, UDC operator workflows, Bangla SEO, hosting, or Android app ideas via WhatsApp.",
    ),
    "hire-me.html": (
        "Hire Md Abdullah Al Emon — PHP, JavaScript, Kotlin & AI Workflow Developer (Bangladesh)",
        "Hire a Bogura-based web and Android developer experienced in PHP, vanilla JS, Kotlin, Chrome extensions, and practical Bangla operator software.",
    ),
}

# 24 dedicated crawlable Bangla (/bn/) pages targeting Bangla + Banglish + English intent
BN_PAGES = {
    "index.html": (
        "মোঃ আব্দুল্লাহ আল ইমন — UDC ও BDRIS Tools, Repdoc, ওয়েব ও অ্যান্ড্রয়েড ডেভেলপার (বগুড়া)",
        "বগুড়ার বালুয়া ইউনিয়ন পরিষদ থেকে Repdoc ও BDRIS Tools-এর প্রতিষ্ঠাতা। ইউনিয়ন পরিষদ ও UDC অপারেটরদের জন্য বাংলা প্রত্যয়ন পত্র, জন্ম নিবন্ধন সহায়ক টুলস ও অ্যান্ড্রয়েড অ্যাপ।",
        "মোঃ আব্দুল্লাহ আল ইমন, UDC Emon, Repdoc, BDRIS Tools, জন্ম নিবন্ধন যাচাই টুলস, প্রত্যয়ন পত্র, ইউনিয়ন ডিজিটাল সেন্টার সফটওয়্যার, ওয়েব ডেভেলপার বগুড়া",
    ),
    "projects.html": (
        "প্রজেক্টসমূহ — Repdoc, BDRIS Tools, VidGrab ও UDC সফটওয়্যার | মোঃ আব্দুল্লাহ আল ইমন",
        "ইউনিয়ন পরিষদ, UDC এবং কম্পিউটার দোকানের অপারেটরদের দৈনন্দিন কাজের জন্য তৈরি Repdoc, BDRIS Tools, VidGrab এবং বাংলা ডেস্ক টুলস।",
        "Repdoc, BDRIS Tools, VidGrab, BDRIS PDF Download, UDC সফটওয়্যার, জন্ম নিবন্ধন ফর্ম টুল, প্রত্যয়ন কালেকশন",
    ),
    "services.html": (
        "সার্ভিসসমূহ — UDC ও BDRIS সফটওয়্যার, ওয়েব ও অ্যান্ড্রয়েড ডেভেলপমেন্ট | মোঃ আব্দুল্লাহ আল ইমন",
        "বাংলাদেশে ইউনিয়ন পরিষদ, UDC ও কম্পিউটার দোকানের জন্য BDRIS টুলস, বাংলা প্রত্যয়ন টেমপ্লেট, PHP ওয়েব অ্যাপ, অ্যান্ড্রয়েড অ্যাপ ও ক্রোম এক্সটেনশন সার্ভিস।",
        "UDC সফটওয়্যার বাংলাদেশ, BDRIS টুলস সেটআপ, প্রত্যয়ন টেমপ্লেট মেকার, বাংলা ওয়েবসাইট ডেভেলপার, ওয়েব ডেভেলপার বগুড়া",
    ),
    "about.html": (
        "আমার সম্পর্কে — মোঃ আব্দুল্লাহ আল ইমন (UDC Emon) | বগুড়া, বাংলাদেশ",
        "বগুড়ার সোনাতলা উপজেলার বালুয়া ইউনিয়ন পরিষদের অফিস স্টাফ এবং Repdoc ও BDRIS Tools-এর প্রতিষ্ঠাতা মোঃ আব্দুল্লাহ আল ইমনের পরিচিতি।",
        "মোঃ আব্দুল্লাহ আল ইমন, বালুয়া ইউনিয়ন পরিষদ, সোনাতলা বগুড়া, Repdoc প্রতিষ্ঠাতা, UDC উদ্যোক্তা",
    ),
    "contact.html": (
        "যোগাযোগ — হোয়াটসঅ্যাপ ও ইমেইল | মোঃ আব্দুল্লাহ আল ইমন (বগুড়া)",
        "Repdoc, BDRIS Tools, UDC সফটওয়্যার বা ওয়েব/অ্যান্ড্রয়েড প্রজেক্টের জন্য হোয়াটসঅ্যাপ (01336710020) অথবা ইমেইলে সরাসরি যোগাযোগ করুন।",
        "মোঃ আব্দুল্লাহ আল ইমন যোগাযোগ, Repdoc হোয়াটসঅ্যাপ সাপোর্ট, BDRIS Tools সাপোর্ট, বগুড়া ডেভেলপার",
    ),
    "hire-me.html": (
        "কাজের জন্য হায়ার করুন — PHP, JavaScript, Kotlin ও AI ওয়ার্কফ্লো ডেভেলপার | ইমন",
        "প্রোডাক্ট বিল্ড, অ্যান্ড্রয়েড অ্যাপ, ক্রোম এক্সটেনশন ও বাংলা অপারেটর সফটওয়্যার তৈরির জন্য মোঃ আব্দুল্লাহ আল ইমনকে হায়ার করুন।",
        "PHP ডেভেলপার বাংলাদেশ, অ্যান্ড্রয়েড অ্যাপ ডেভেলপার বগুড়া, ক্রোম এক্সটেনশন ডেভেলপার, ওয়েব ডেভেলপার হায়ার",
    ),
    "consultation.html": (
        "১-অন-১ পরামর্শ — BDRIS Tools সেটআপ, UDC ডেস্ক সিস্টেম ও বাংলা SEO | মোঃ আব্দুল্লাহ আল ইমন",
        "সহজ বাংলায় ১-অন-১ পরামর্শ: BDRIS Tools সেটআপ, অপারেটর ডেস্ক সিস্টেম, ডকুমেন্ট প্রিন্ট, বাংলা SEO ও হোস্টিং সহায়তা।",
        "BDRIS Tools সেটআপ, UDC ডেস্ক পরামর্শ, বাংলা SEO পরামর্শ, অপারেটর ট্রেনিং বাংলাদেশ",
    ),
    "tools.html": (
        "ফ্রি অনলাইন টুলস — জন্ম নিবন্ধন ফি, বয়স, জমি পরিমাপ ও UDC ক্যালকুলেটর | ইমন",
        "বাংলাদেশের নাগরিক ও UDC অপারেটরদের জন্য ফ্রি অনলাইন টুলস: জন্ম নিবন্ধন ফি ক্যালকুলেটর, বয়স ক্যালকুলেটর, NID বয়স যাচাই, জমি পরিমাপ ও হোয়াটসঅ্যাপ লিংক মেকার।",
        "জন্ম নিবন্ধন ফি ক্যালকুলেটর, বয়স ক্যালকুলেটর, জমি পরিমাপ ক্যালকুলেটর, NID বয়স চেকার, UDC ফ্রি টুলস",
    ),
    "blog.html": (
        "বাংলা ব্লগ ও গাইড — BDRIS, জন্ম নিবন্ধন, UDC ও ওয়েব ডেভেলপমেন্ট | মোঃ আব্দুল্লাহ আল ইমন",
        "জন্ম নিবন্ধন, BDRIS অপারেটর টিপস, ইউনিয়ন পরিষদ ডকুমেন্টেশন এবং ওয়েব ডেভেলপমেন্ট নিয়ে বাস্তব অভিজ্ঞতাভিত্তিক বাংলা গাইড।",
        "জন্ম নিবন্ধন গাইড, BDRIS ব্লগ, UDC টিপস, বাংলা টেক ব্লগ, Repdoc ব্লগ",
    ),
    "project-repdoc.html": (
        "Repdoc — বাংলা প্রত্যয়ন পত্র, ডকুমেন্ট টেমপ্লেট ও UDC অপারেটর প্ল্যাটফর্ম",
        "Repdoc (repdoc.xyz) হলো বাংলাদেশের ইউনিয়ন পরিষদ, UDC ও কম্পিউটার দোকানের অপারেটরদের জন্য তৈরি বাংলা প্রত্যয়ন পত্র ও ডকুমেন্ট টেমপ্লেট প্ল্যাটফর্ম।",
        "Repdoc, বাংলা প্রত্যয়ন পত্র, জাতীয়তা সনদ টেমপ্লেট, UDC ডকুমেন্ট সফটওয়্যার, ইউনিয়ন পরিষদ প্রত্যয়ন",
    ),
    "project-bdris-tools.html": (
        "BDRIS Tools — জন্ম নিবন্ধন, মৃত্যু নিবন্ধন ও সংশোধন আবেদন সহায়ক টুলস",
        "BDRIS Tools (tools.repdoc.xyz) ব্যবহার করে ইউনিয়ন পরিষদ ও UDC অপারেটররা দ্রুত ও নির্ভুলভাবে জন্ম-মৃত্যু নিবন্ধন ও সংশোধনের আবেদন প্রস্তুত করতে পারেন।",
        "BDRIS Tools, জন্ম নিবন্ধন আবেদন টুলস, জন্ম নিবন্ধন সংশোধন, মৃত্যু নিবন্ধন ফর্ম, UDC অপারেটর টুলস",
    ),
    "project-vidgrab.html": (
        "VidGrab — অ্যান্ড্রয়েড ভিডিও ও অডিও ডাউনলোডার অ্যাপ (Kotlin) | ইমন",
        "Kotlin-এ তৈরি ওপেন-সোর্স অ্যান্ড্রয়েড ব্রাউজার ও মিডিয়া ডাউনলোডার অ্যাপ VidGrab — ডাউনলোড ম্যানেজার ও শিল্ডস সুবিধাসহ।",
        "VidGrab, অ্যান্ড্রয়েড ভিডিও ডাউনলোডার, Kotlin Android অ্যাপ, ওপেন সোর্স অ্যান্ড্রয়েড অ্যাপ বাংলাদেশ",
    ),
    "project-bdris-pdf-download.html": (
        "BDRIS PDF Download — BDRIS পোর্টালের জন্য ক্রোম এক্সটেনশন | ইমন",
        "BDRIS ওয়েবসাইট থেকে দ্রুত PDF সেভ ও প্রিন্ট করার জন্য ইউনিয়ন পরিষদ ও UDC অপারেটরদের উপযোগী ক্রোম এক্সটেনশন।",
        "BDRIS PDF Download, BDRIS ক্রোম এক্সটেনশন, জন্ম নিবন্ধন PDF ডাউনলোড, UDC ব্রাউজার এক্সটেনশন",
    ),
    "project-pocketserver.html": (
        "PocketServer — লাইটওয়েট লোকাল সার্ভার প্রজেক্ট | মোঃ আব্দুল্লাহ আল ইমন",
        "অপারেটর ও ডেভেলপারদের কাজের জন্য তৈরি হালকা ও নির্ভরযোগ্য সার্ভার ইউটিলিটি PocketServer।",
        "PocketServer, লোকাল সার্ভার টুল, ডেভেলপার ইউটিলিটি, মোঃ আব্দুল্লাহ আল ইমন",
    ),
    "project-design-skill.html": (
        "Design Skill — AI ডিজাইন ও UI ওয়ার্কফ্লো সিস্টেম | মোঃ আব্দুল্লাহ আল ইমন",
        "দ্রুত ও মানসম্মত ওয়েব ইন্টারফেস তৈরির জন্য তৈরি AI এজেন্ট ডিজাইন স্কিল ও গাইডলাইন লাইব্রেরি।",
        "Design Skill, AI ডিজাইন ওয়ার্কফ্লো, UI সিস্টেম, মোঃ আব্দুল্লাহ আল ইমন",
    ),
    "service-bdris-application-tools.html": (
        "BDRIS আবেদন ও জন্ম নিবন্ধন টুলস সার্ভিস — বাংলাদেশ | মোঃ আব্দুল্লাহ আল ইমন",
        "ইউনিয়ন পরিষদ, UDC ও কম্পিউটার দোকানের জন্য BDRIS জন্ম-মৃত্যু নিবন্ধন ও সংশোধন আবেদন প্রস্তুতির কাস্টম টুলস ও সেটআপ।",
        "BDRIS আবেদন টুলস, জন্ম নিবন্ধন সফটওয়্যার বাংলাদেশ, UDC টুলস, everify bdris সহায়ক",
    ),
    "service-bdris-tools-for-operators.html": (
        "অপারেটরদের জন্য BDRIS Tools সেটআপ ও সাপোর্ট — বাংলাদেশ | ইমন",
        "দৈনিক জন্ম নিবন্ধন ও সংশোধনের কাজ দ্রুত করতে UDC ও কম্পিউটার শপ অপারেটরদের জন্য BDRIS Tools সাপোর্ট।",
        "BDRIS Tools অপারেটর, জন্ম নিবন্ধন অপারেটর টুলস, UDC সাপোর্ট বাংলাদেশ",
    ),
    "service-birth-registration-software-help.html": (
        "জন্ম নিবন্ধন সফটওয়্যার ও ফর্ম অটোমেশন সহায়তা — বাংলাদেশ | ইমন",
        "জন্ম নিবন্ধন ফর্ম পূরণ, প্রিন্ট ও ডকুমেন্ট প্রস্তুতির কাজ সহজ করতে বাস্তবভিত্তিক সফটওয়্যার সহায়তা।",
        "জন্ম নিবন্ধন সফটওয়্যার, জন্ম নিবন্ধন যাচাই ও প্রিন্ট, UDC অপারেটর সহায়তা",
    ),
    "service-prottoyon-template-maker.html": (
        "বাংলা প্রত্যয়ন পত্র টেমপ্লেট মেকার — জাতীয়তা, ওয়ারিশ ও ভোটার প্রত্যয়ন | ইমন",
        "ইউনিয়ন পরিষদ ও UDC-র জন্য জাতীয়তা সনদ, নতুন ভোটার প্রত্যয়ন, পুনঃবিবাহ না হওয়া সনদ ও অন্যান্য বাংলা প্রত্যয়ন টেমপ্লেট।",
        "প্রত্যয়ন পত্র টেমপ্লেট, জাতীয়তা সনদ, নতুন ভোটার প্রত্যয়ন, পুনঃবিবাহ না হওয়া সনদ, ইউনিয়ন পরিষদ প্রত্যয়ন",
    ),
    "service-udc-software-in-bangladesh.html": (
        "বাংলাদেশে UDC সফটওয়্যার ও ইউনিয়ন ডিজিটাল সেন্টার টুলস | মোঃ আব্দুল্লাহ আল ইমন",
        "বাংলাদেশের ইউনিয়ন ডিজিটাল সেন্টার (UDC) উদ্যোক্তাদের জন্য পরীক্ষিত বাংলা ডকুমেন্ট, প্রত্যয়ন ও BDRIS ডেস্ক সফটওয়্যার।",
        "UDC সফটওয়্যার বাংলাদেশ, ইউনিয়ন ডিজিটাল সেন্টার সফটওয়্যার, UDC উদ্যোক্তা টুলস",
    ),
    "service-union-parishad-software.html": (
        "ইউনিয়ন পরিষদ সফটওয়্যার ও ডেস্ক অটোমেশন — বাংলাদেশ | ইমন",
        "ইউনিয়ন পরিষদ অফিসের দৈনন্দিন প্রত্যয়ন, ফর্ম ও ডকুমেন্ট প্রিন্টের জন্য দ্রুত ও সহজ বাংলা সফটওয়্যার।",
        "ইউনিয়ন পরিষদ সফটওয়্যার, ইউপি অফিস টুলস, বাংলা প্রত্যয়ন সফটওয়্যার বাংলাদেশ",
    ),
    "service-web-developer-in-bogura.html": (
        "বগুড়ায় ওয়েব ডেভেলপার — PHP, JavaScript ও বাংলা ওয়েবসাইট | মোঃ আব্দুল্লাহ আল ইমন",
        "বগুড়া ও বাংলাদেশের ব্যবসা, প্রতিষ্ঠান ও অপারেটরদের জন্য দ্রুতগতির PHP, JavaScript ও মোবাইল-ফ্রেন্ডলি বাংলা ওয়েবসাইট ডেভেলপমেন্ট।",
        "ওয়েব ডেভেলপার বগুড়া, web developer in Bogura, PHP ডেভেলপার বগুড়া, বাংলা ওয়েবসাইট ডিজাইন",
    ),
    "service-bangla-website-developer.html": (
        "বাংলা ওয়েবসাইট ডেভেলপার — SEO ফ্রেন্ডলি বাংলা ওয়েব অ্যাপ | মোঃ আব্দুল্লাহ আল ইমন",
        "বাংলা ফন্ট, মোবাইল স্পিড ও বাংলা SEO মাথায় রেখে তৈরি কাস্টম বাংলা ওয়েবসাইট ও ওয়েব অ্যাপ্লিকেশন।",
        "বাংলা ওয়েবসাইট ডেভেলপার, Bangla website developer Bangladesh, বাংলা SEO ওয়েবসাইট",
    ),
    "service-android-app-developer-in-bogura.html": (
        "বগুড়ায় অ্যান্ড্রয়েড অ্যাপ ডেভেলপার (Kotlin) | মোঃ আব্দুল্লাহ আল ইমন",
        "হালকা, দ্রুত ও কম ডেটায় চলার উপযোগী Kotlin অ্যান্ড্রয়েড অ্যাপ ডেভেলপমেন্ট — বগুড়া, বাংলাদেশ।",
        "অ্যান্ড্রয়েড অ্যাপ ডেভেলপার বগুড়া, Android app developer Bogura, Kotlin ডেভেলপার বাংলাদেশ",
    ),
}

# Verified case study enrichments (strictly grounded in repo facts — zero fabricated metrics/testimonials)
CASE_STUDIES = {
    "project-repdoc.html": {
        "logo": ("/assets/img/logo-repdoc.webp", "Repdoc logo"),
        "extra_meta": ("Audience", "Union Parishad, UDC & Computer-Shop Operators"),
        "app_category": "BusinessApplication",
        "os": "Web",
        "live_url": "https://repdoc.xyz",
        "sections_html": (
            '<div class="case-grid">'
            '<div class="case-box"><h2>Problem Solved</h2>'
            '<p>Union Parishad desks, UDC entrepreneurs, and computer shops across Bangladesh repeatedly re-type Bangla certificates (<em>prottoyon</em>), citizenship certificates, and citizen forms in Word — leading to slow queues and formatting errors.</p></div>'
            '<div class="case-box"><h2>How Operators Use It</h2>'
            '<p>Operators open Repdoc in any browser, choose a standardized Bangla document or <em>prottoyon</em> template, enter citizen details once, and generate print-ready A4 output tuned for modest office PCs and mobile connections.</p></div>'
            '<div class="case-box"><h2>Verified Scope</h2>'
            '<ul><li>Founded 23 January 2024 in Baluahat, Sonatola, Bogura</li>'
            '<li>Used by 97 Union Parishad and UDC operators (as of December 2026)</li>'
            '<li>Built with lightweight PHP and vanilla JavaScript for low-bandwidth reliability</li>'
            '<li>Direct Bangla operator support via WhatsApp (01336710020) and Facebook</li></ul></div>'
            '</div>'
        ),
    },
    "project-bdris-tools.html": {
        "logo": None,
        "extra_meta": ("Audience", "BDRIS & UDC Desk Operators"),
        "app_category": "UtilitiesApplication",
        "os": "Web",
        "live_url": "https://tools.repdoc.xyz",
        "sections_html": (
            '<div class="case-grid">'
            '<div class="case-box"><h2>Problem Solved</h2>'
            '<p>Preparing birth registration, death registration, and correction applications for the official BDRIS workflow involves strict date formats, 17-digit BRN checks, and repeated bilingual data entry.</p></div>'
            '<div class="case-box"><h2>How Operators Use It</h2>'
            '<p>Operators use BDRIS Tools to prepare, validate, and organize application drafts before submitting them to the official portal, cutting down typos and counter wait times.</p></div>'
            '<div class="case-box"><h2>Verified Scope</h2>'
            '<ul><li>Part of the Repdoc operator ecosystem at tools.repdoc.xyz</li>'
            '<li>Covers birth registration, death registration, and correction preparation</li>'
            '<li>Designed around real Union Parishad desk workflows in Bangladesh</li></ul></div>'
            '</div>'
        ),
    },
    "project-vidgrab.html": {
        "logo": ("/assets/img/logo-vidgrab.webp", "VidGrab logo"),
        "extra_meta": ("Platform", "Android (Kotlin)"),
        "app_category": "MultimediaApplication",
        "os": "Android",
        "live_url": "https://github.com/emonbudc/VidGrab",
        "sections_html": (
            '<div class="case-grid">'
            '<div class="case-box"><h2>Problem Solved</h2>'
            '<p>Many Android media downloader apps are bloated with ads, unreliable on slower mobile networks, or lack clean download queue management.</p></div>'
            '<div class="case-box"><h2>How Operators Use It</h2>'
            '<p>VidGrab combines a clean Kotlin Android browser with built-in shields, extension support, and a dedicated download manager for video and audio saving.</p></div>'
            '<div class="case-box"><h2>Verified Scope</h2>'
            '<ul><li>Open-source Android application written in Kotlin</li>'
            '<li>Publicly maintained on GitHub (github.com/emonbudc/VidGrab)</li>'
            '<li>Modular architecture: Download Manager, Shields, and Extension Support</li></ul></div>'
            '</div>'
        ),
    },
    "project-bdris-pdf-download.html": {
        "logo": ("/assets/img/logo-bdris-pdf.webp", "BDRIS PDF Download logo"),
        "extra_meta": ("Platform", "Google Chrome Extension"),
        "app_category": "BrowserApplication",
        "os": "Chrome",
        "live_url": "https://tools.repdoc.xyz",
        "sections_html": (
            '<div class="case-grid">'
            '<div class="case-box"><h2>Problem Solved</h2>'
            '<p>Operators handling dozens of BDRIS printouts daily lose time manually adjusting browser print dialogs and saving PDF copies one by one.</p></div>'
            '<div class="case-box"><h2>How Operators Use It</h2>'
            '<p>Installed directly in Chrome, the extension streamlines print and PDF download steps right inside the operator’s existing BDRIS browser session.</p></div>'
            '<div class="case-box"><h2>Verified Scope</h2>'
            '<ul><li>Built with Chrome Extension APIs and vanilla JavaScript</li>'
            '<li>Tested directly at Balua Union Parishad and partner UDC desks</li></ul></div>'
            '</div>'
        ),
    },
}

# About page FIND ME ONLINE explicit labels (fixes unlabeled icons + removes self-link duplicate)
ABOUT_SOCIAL_LABELS = {
    "https://github.com/emonbudc": ("GitHub Profile", "GitHub"),
    "https://www.facebook.com/emon.baluahaat": ("Personal Facebook Profile", "Facebook"),
    "https://www.linkedin.com/in/emon-repdoc": ("LinkedIn Profile", "LinkedIn"),
    "https://www.facebook.com/Repdocbdofficial": ("Repdoc Official Facebook Page", "Repdoc FB"),
    "https://repdoc.xyz": ("Repdoc Platform", "Repdoc"),
    "https://tools.repdoc.xyz": ("BDRIS Tools", "BDRIS Tools"),
    "mailto:emonbaluahat@gmail.com": ("Send Email", "Email"),
    "https://wa.me/8801336710020": ("Message on WhatsApp", "WhatsApp"),
    "https://github.com/emonbudc/VidGrab": ("VidGrab on GitHub", "VidGrab"),
    "https://github.com/emonbudc/PocketServer": ("PocketServer on GitHub", "PocketServer"),
    "https://github.com/emonbudc/design-skill": ("Design Skill on GitHub", "Design Skill"),
    "/blog": ("Bangla Tech Blog", "Blog"),
    "/tools": ("Free Operator Tools", "Tools"),
    "/links": ("All Important Links", "All Links"),
}


def build_json_ld(fname, title, desc, canon, is_bn=False):
    """Build rich Schema.org JSON-LD graph tailored to page type."""
    slug = fname[:-5]
    lang = "bn-BD" if is_bn else "en"
    home_url = f"{SITE_ORIGIN}/bn/" if is_bn else f"{SITE_ORIGIN}/"
    graph = []

    person = {
        "@type": "Person",
        "@id": f"{SITE_ORIGIN}/#person",
        "name": "Md Abdullah Al Emon",
        "alternateName": [
            "Emon",
            "Imon",
            "Md Abdullah Al Imon",
            "UDC Emon",
            "ইমন",
            "মোঃ আব্দুল্লাহ আল ইমন",
        ],
        "url": f"{SITE_ORIGIN}/",
        "image": f"{SITE_ORIGIN}/assets/og-image.jpg",
        "jobTitle": "Web & Android Developer",
        "email": f"mailto:{CONTACT_EMAIL}",
        "telephone": "+8801336710020",
        "description": (
            "Md Abdullah Al Emon (Emon) is a web and Android developer from Baluahat, Sonatola, Bogura, Bangladesh, "
            "and the founder of Repdoc (repdoc.xyz) and BDRIS Tools. He works at Balua Union Parishad and builds "
            "practical Bangla tools for union parishad and UDC operators."
        ),
        "disambiguatingDescription": (
            "The Md Abdullah Al Emon of Baluahat, Sonatola, Bogura — founder of Repdoc and BDRIS Tools, "
            "Balua Union Parishad office staff, GitHub emonbudc, Facebook emon.baluahaat."
        ),
        "identifier": "emonbudc",
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Baluahat, Sonatola, Bogura",
            "addressRegion": "Bogura",
            "addressCountry": "BD",
        },
        "homeLocation": {"@type": "Place", "name": "Baluahat, Sonatola, Bogura, Bangladesh"},
        "worksFor": {
            "@type": "Organization",
            "name": "Balua Union Parishad",
            "address": {
                "@type": "PostalAddress",
                "addressLocality": "Baluahat, Sonatola, Bogura",
                "addressCountry": "BD",
            },
        },
        "founderOf": [
            {"@type": "Organization", "name": "Repdoc", "url": "https://repdoc.xyz"},
            {"@type": "Organization", "name": "BDRIS Tools", "url": "https://tools.repdoc.xyz"},
        ],
        "knowsAbout": [
            "Web development",
            "Android development",
            "PHP",
            "JavaScript",
            "Kotlin",
            "Chrome extensions",
            "Union parishad operator tools",
            "BDRIS birth registration tools",
            "Bangla prottoyon document templates",
            "UDC services Bangladesh",
        ],
        "knowsLanguage": ["bn", "en"],
        "sameAs": [
            "https://github.com/emonbudc",
            "https://www.facebook.com/emon.baluahaat",
            "https://repdoc.xyz",
            "https://www.facebook.com/Repdocbdofficial",
            "https://www.instagram.com/repdocbdofficial",
            LINKEDIN_URL,
            "https://about.me/alemonbalua",
        ],
    }

    website = {
        "@type": "WebSite",
        "@id": f"{SITE_ORIGIN}/#website",
        "url": f"{SITE_ORIGIN}/",
        "name": "Md Abdullah Al Emon",
        "alternateName": ["Emon", "ইমন", "UDC Emon"],
        "inLanguage": ["en", "bn-BD"],
        "author": {"@id": f"{SITE_ORIGIN}/#person"},
        "publisher": {"@id": f"{SITE_ORIGIN}/#person"},
        "potentialAction": {
            "@type": "SearchAction",
            "target": f"{SITE_ORIGIN}/search?q={{search_term_string}}",
            "query-input": "required name=search_term_string",
        },
    }

    local_service = {
        "@type": "ProfessionalService",
        "@id": f"{SITE_ORIGIN}/#service",
        "name": "Md Abdullah Al Emon — Web, Android & UDC/BDRIS Tools",
        "url": home_url,
        "image": f"{SITE_ORIGIN}/assets/og-image.jpg",
        "telephone": "+8801336710020",
        "email": CONTACT_EMAIL,
        "areaServed": {"@type": "Country", "name": "Bangladesh"},
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Baluahat, Sonatola, Bogura",
            "addressRegion": "Bogura",
            "addressCountry": "BD",
        },
        "founder": {"@id": f"{SITE_ORIGIN}/#person"},
        "availableLanguage": ["bn", "en"],
    }

    if fname in ("index.html", "about.html", "contact.html", "hire-me.html", "services.html", "consultation.html"):
        graph.extend([person, website, local_service])
        if fname == "index.html":
            graph.append({
                "@type": "ProfilePage",
                "@id": f"{canon}#profilepage",
                "url": canon,
                "name": title,
                "inLanguage": lang,
                "mainEntity": {"@id": f"{SITE_ORIGIN}/#person"},
                "isPartOf": {"@id": f"{SITE_ORIGIN}/#website"},
            })

    if fname in CASE_STUDIES:
        cs = CASE_STUDIES[fname]
        app_name = title.split("—")[0].strip()
        graph.append({
            "@type": "SoftwareApplication",
            "name": app_name,
            "description": desc,
            "url": cs["live_url"],
            "applicationCategory": cs["app_category"],
            "operatingSystem": cs["os"],
            "inLanguage": ["bn", "en"],
            "author": {"@id": f"{SITE_ORIGIN}/#person"},
        })

    if fname.startswith("service-"):
        graph.append({
            "@type": "Service",
            "name": title.split("—")[0].strip(),
            "description": desc,
            "url": canon,
            "provider": {"@id": f"{SITE_ORIGIN}/#person"},
            "areaServed": {"@type": "Country", "name": "Bangladesh"},
            "availableLanguage": ["bn", "en"],
        })

    if fname != "index.html":
        crumbs = [
            {"@type": "ListItem", "position": 1, "name": "হোম" if is_bn else "Home", "item": home_url},
        ]
        if fname.startswith("project-"):
            p_url = f"{SITE_ORIGIN}/bn/projects" if is_bn else f"{SITE_ORIGIN}/projects"
            crumbs.append({"@type": "ListItem", "position": 2, "name": "প্রজেক্ট" if is_bn else "Projects", "item": p_url})
        elif fname.startswith("service-"):
            s_url = f"{SITE_ORIGIN}/bn/services" if is_bn else f"{SITE_ORIGIN}/services"
            crumbs.append({"@type": "ListItem", "position": 2, "name": "সার্ভিস" if is_bn else "Services", "item": s_url})
        elif fname.startswith("tool-"):
            t_url = f"{SITE_ORIGIN}/bn/tools" if is_bn else f"{SITE_ORIGIN}/tools"
            crumbs.append({"@type": "ListItem", "position": 2, "name": "টুলস" if is_bn else "Tools", "item": t_url})
        elif fname.startswith("blog-"):
            b_url = f"{SITE_ORIGIN}/bn/blog" if is_bn else f"{SITE_ORIGIN}/blog"
            crumbs.append({"@type": "ListItem", "position": 2, "name": "ব্লগ" if is_bn else "Blog", "item": b_url})
        crumbs.append({
            "@type": "ListItem",
            "position": len(crumbs) + 1,
            "name": title.split("—")[0].strip(),
            "item": canon,
        })
        graph.append({"@type": "BreadcrumbList", "itemListElement": crumbs})

    if not graph:
        return ""
    payload = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    return f'<script type="application/ld+json">{payload}</script>'


def curate_projects_page(body):
    """Curate /projects into Flagship Products, Operator Tools, and Platform Systems; remove private/WIP cards."""
    m = re.search(r'(<section class="page-head">.*?</section>)\s*<section class="grid3">(.*?)</section>', body, re.S)
    if not m:
        return body
    page_head, grid_inner = m.group(1), m.group(2)
    cards = re.findall(r'<article class="card proj">.*?</article>', grid_inner, re.S)
    if not cards:
        return body

    flagship_map = {}
    operator_cards = []
    platform_cards = []

    for card in cards:
        sm = re.search(r'href="/(project-[a-z0-9-]+)"', card)
        if not sm:
            continue
        slug = sm.group(1)
        if slug in REMOVED_SLUGS:
            continue
        # Ensure uniform <h3> heading inside every project card
        card = re.sub(r'<h2([^>]*)>(<a href="/project-[^>]+>.*?</a>)</h2>', r'<h3\1>\2</h3>', card)
        card = card.replace('<h3 class="hh3">', '<h3>')
        # Inject real logos for flagship products consistently
        if slug in PROJ_LOGOS:
            logo_src, logo_alt = PROJ_LOGOS[slug]
            card = re.sub(
                r'<div class="pic"><svg[^>]*>.*?</svg></div>',
                f'<div class="pic"><img src="{logo_src}" alt="{logo_alt}" width="44" height="44" loading="lazy" decoding="async"></div>',
                card,
                count=1,
            )
        if slug in FLAGSHIP_SLUGS:
            flagship_map[slug] = card
        elif slug in OPERATOR_TOOL_SLUGS:
            operator_cards.append(card)
        else:
            platform_cards.append(card)

    flagship_ordered = [flagship_map[s] for s in FLAGSHIP_SLUGS if s in flagship_map]

    sections = []
    if flagship_ordered:
        sections.append(
            '<div class="sec-head proj-group-head"><h2 data-en="Flagship Products" data-bn="মূল প্রোডাক্টসমূহ">Flagship Products</h2>'
            '<span class="count-pill" data-en="6 live products" data-bn="৬টি মূল প্রোডাক্ট">6 live products</span></div>'
            '<section class="grid3 flagship-grid">' + "".join(flagship_ordered) + '</section>'
        )
    if operator_cards:
        sections.append(
            '<div class="sec-head proj-group-head"><h2 data-en="BDRIS &amp; Union Parishad Desk Tools" data-bn="BDRIS ও ইউনিয়ন পরিষদ ডেস্ক টুলস">BDRIS &amp; Union Parishad Desk Tools</h2>'
            f'<span class="count-pill">{len(operator_cards)} tools</span></div>'
            '<section class="grid3">' + "".join(operator_cards) + '</section>'
        )
    if platform_cards:
        sections.append(
            '<div class="sec-head proj-group-head"><h2 data-en="Platform Systems &amp; Engineering Utilities" data-bn="প্ল্যাটফর্ম সিস্টেম ও ইঞ্জিনিয়ারিং টুলস">Platform Systems &amp; Engineering Utilities</h2>'
            f'<span class="count-pill">{len(platform_cards)} utilities</span></div>'
            '<section class="grid3">' + "".join(platform_cards) + '</section>'
        )

    replacement = page_head + "\n" + "\n".join(sections)
    return body[: m.start()] + replacement + body[m.end() :]


def transform_body(body, fname):
    """Apply P0/P1/P2 markup, heading, CTA, curation, and case-study fixes."""
    # 1. Heading hierarchy: sidebar name must not be <h2> before page <h1>
    body = re.sub(
        r'(<aside[^>]*>.*?)<h2>Md Abdullah Al Emon</h2>',
        r'\1<p class="hh2 side-name">Md Abdullah Al Emon</p>',
        body,
        count=1,
        flags=re.S,
    )
    # Tools sidebar headings before <h1>: replace <h3> with <p class="hh3">
    body = body.replace('<h3>Categories</h3>', '<p class="hh3">Categories</p>')
    body = body.replace('<h3 style="font-size:15px">Need a desk tool?</h3>', '<p class="hh3" style="font-size:15px">Need a desk tool?</p>')
    # Popover headings: replace <h5> with <p class="hh5"> to avoid skipped levels
    body = body.replace('<h5>MY APPS &amp; TOOLS</h5>', '<p class="hh5">MY APPS &amp; TOOLS</p>')
    body = body.replace('<h5>MORE</h5>', '<p class="hh5">MORE</p>')
    # Normalize footer headings so no heading level is skipped after <h2>/<h3>
    fi = body.find('<footer')
    if fi >= 0:
        foot = body[fi:]
        foot = re.sub(r'<h[3-5]([^>]*)>(EXPLORE|DISCOVER|TOOLS|GET IN TOUCH)</h[3-5]>', r'<p class="hh4 foot-head">\2</p>', foot)
        body = body[:fi] + foot

    # 2. P1 WhatsApp CTA & copy polish
    body = body.replace(
        "Tell me the desk problem that keeps repeating. message me on WhatsApp.",
        "Tell me the desk problem that keeps repeating. Message me on WhatsApp.",
    )
    # Add prominent WhatsApp button right beside Email Me & Facebook in closing CTA
    body = re.sub(
        r'(<p>Tell me the desk problem that keeps repeating\. Message me on WhatsApp\.</p>\s*<div class="row">)'
        r'(<a class="btn btn-green" href="mailto:emonbaluahat@gmail\.com">)',
        r'\1<a class="btn btn-wa" href="' + WHATSAPP_URL + '" target="_blank" rel="noopener">'
        r'<svg class="icn" aria-hidden="true" focusable="false"><use href="#i-msg"/></svg>'
        r'<span data-en="Message on WhatsApp" data-bn="হোয়াটসঅ্যাপে মেসেজ দিন">Message on WhatsApp</span></a>'
        r'\2',
        body,
        count=1,
    )
    # Footer WhatsApp plain text -> direct clickable WhatsApp link
    body = body.replace(
        '<span>WhatsApp support via Repdoc</span>',
        f'<a href="{WHATSAPP_URL}" target="_blank" rel="noopener">WhatsApp: {WHATSAPP_NUM} (Repdoc Support)</a>',
    )
    # Fix duplicate Facebook CTA sentence
    body = body.replace(
        "Product updates, operator tips and new tool releases — new tools and operator tips, in Bangla.",
        "Product updates, operator tips, and new tool releases — shared regularly in Bangla.",
    )

    # 3. Remove any cards linking to REMOVED_SLUGS across related-projects & experience listings
    for rslug in REMOVED_SLUGS:
        body = re.sub(
            r'<article class="card[^"]*">.*?href="/' + re.escape(rslug) + r'".*?</article>',
            '',
            body,
            flags=re.S,
        )

    # 4. Curate /projects into Flagship vs Secondary groups
    if fname == "projects.html":
        body = curate_projects_page(body)

    # 5. Enrich flagship case study pages (verified facts only)
    if fname in CASE_STUDIES:
        cs = CASE_STUDIES[fname]
        if cs["logo"]:
            lsrc, lalt = cs["logo"]
            body = re.sub(
                r'<div class="proj-logo"><svg[^>]*>.*?</svg></div>',
                f'<div class="proj-logo has-logo"><img src="{lsrc}" alt="{lalt}" width="52" height="52" decoding="async"></div>',
                body,
                count=1,
            )
        # Fill 4th meta-box so 2x2 grid has zero empty slot
        lbl, val = cs["extra_meta"]
        body = body.replace(
            '</div><div class="btn-row">',
            f'<div class="meta-box"><small>{lbl}</small><b>{val}</b></div></div>'
            + cs["sections_html"]
            + '<div class="btn-row">',
            1,
        )
        # Add direct WhatsApp inquiry button in case study CTA row
        body = body.replace(
            '<a class="btn btn-ghost" href="/projects">All Projects</a>',
            f'<a class="btn btn-wa" href="{WHATSAPP_URL}" target="_blank" rel="noopener">'
            '<svg class="icn" aria-hidden="true" focusable="false"><use href="#i-msg"/></svg>'
            '<span data-en="Ask on WhatsApp" data-bn="হোয়াটসঅ্যাপে জিজ্ঞেস করুন">Ask on WhatsApp</span></a>'
            '<a class="btn btn-ghost" href="/projects">All Projects</a>',
            1,
        )

    # 6. Fix /about FIND ME ONLINE: descriptive aria-labels/titles & drop self-link duplicate
    if fname == "about.html":
        body = re.sub(
            r'<a class="soc" href="https://udcemon\.me"[^>]*>.*?</a>',
            '',
            body,
            flags=re.S,
        )
        def _label_soc(m):
            tag = m.group(0)
            hm = re.search(r'href="([^"]+)"', tag)
            if not hm:
                return tag
            href = hm.group(1)
            info = ABOUT_SOCIAL_LABELS.get(href)
            if not info:
                return tag
            aria, tip = info
            tag = re.sub(r'aria-label="[^"]*"', f'aria-label="{aria}" title="{tip}"', tag)
            if 'title="' not in tag:
                tag = tag.replace('<a ', f'<a title="{tip}" ', 1)
            return tag
        body = re.sub(
            r'(<div class="about-socials">)(.*?)(</div>)',
            lambda m: m.group(1) + re.sub(r'<a class="soc"[^>]*>.*?</a>', _label_soc, m.group(2), flags=re.S) + m.group(3),
            body,
            flags=re.S,
        )

    # 7. Standardize any remaining card heading anomalies on non-projects pages
    body = body.replace('<h2 class="hh3"><a href="/project-', '<h3><a href="/project-')
    body = re.sub(r'(<h3><a href="/project-[^>]+>[^<]+</a>)</h2>', r'\1</h3>', body)

    return body


def patch_init_js(init_js):
    init_js = init_js.replace("#7f1d1d,#c98a7d", "#0a66ff,#38bdf8").replace("#7f1d1d", "#0a66ff").replace("#5f1212", "#004ecc").replace("#991b1b", "#0284c7")
    """Clean .html links in init_js, remove private projects from search index, and wire /bn/ language switcher."""
    # Remove private/preview entries from SITE_INDEX
    for rslug in REMOVED_SLUGS:
        init_js = re.sub(r'\["[^"]*","[^"]*","' + re.escape(rslug) + r'\.html","[^"]*"\],?\s*', '', init_js)
        init_js = re.sub(r'\["[^"]*",\s*"[^"]*",\s*"' + re.escape(rslug) + r'\.html",\s*"[^"]*"\],?\s*', '', init_js)

    # Replace internal .html URLs in JS arrays/templates with clean canonical URLs
    init_js = init_js.replace('"index.html"', '"/"')
    init_js = re.sub(r'"([a-z0-9-]+)\.html"', r'"/\1"', init_js)
    init_js = re.sub(r"'([a-z0-9-]+)\.html'", r"'/\1'", init_js)

    # Fix bottom-nav active logic to also recognize /bn and /bn/<slug>
    init_js = init_js.replace(
        "const slug=(location.pathname.replace(/^\\//,'').replace(/\\.html$/,'')||'index');",
        "const slug=(location.pathname.replace(/^\\/bn(?:\\/|$)/,'').replace(/^\\//,'').replace(/\\.html$/,'').replace(/\\/$/,'')||'index');",
    )

    # Make /bn/ URL authoritative for Bangla mode + navigate cleanly on EN/বাং click
    bn_slugs_js = json.dumps(sorted([f[:-5] for f in BN_PAGES]))
    init_js = init_js.replace(
        "let bn=document.documentElement.lang==='bn';\n try{const saved=localStorage.getItem('emon-lang');if(saved)bn=saved==='bn'}catch(e){}\n setLang(bn);",
        "const isBnPath=/^\\/bn(\\/|$)/.test(location.pathname);\n"
        " let bn=isBnPath||document.documentElement.lang==='bn';\n"
        " try{if(!isBnPath){const saved=localStorage.getItem('emon-lang');if(saved)bn=saved==='bn';}else{localStorage.setItem('emon-lang','bn');}}catch(e){}\n"
        " setLang(bn);",
    )
    init_js += f"""
(function(){{
 if(window.__bnSwitchHooked)return;window.__bnSwitchHooked=true;
 var BN_SET=new Set({bn_slugs_js});
 document.addEventListener('click',function(e){{
  var btn=e.target&&e.target.closest?e.target.closest('.lang button[data-lang]'):null;
  if(!btn)return;
  var wantBn=btn.getAttribute('data-lang')==='bn';
  var p=location.pathname.replace(/\\.html$/,'').replace(/\\/$/,'')||'/';
  var inBn=(p==='/bn'||p.indexOf('/bn/')===0);
  var slug=inBn?(p.replace(/^\\/bn\\/?/,'')||'index'):(p.replace(/^\\//,'')||'index');
  if(!BN_SET.has(slug))return;
  try{{localStorage.setItem('emon-lang',wantBn?'bn':'en');}}catch(err){{}}
  if(wantBn&&!inBn){{
   e.preventDefault();e.stopImmediatePropagation();
   location.href=(slug==='index'?'/bn/':'/bn/'+slug);
  }}else if(!wantBn&&inBn){{
   e.preventDefault();e.stopImmediatePropagation();
   location.href=(slug==='index'?'/':'/'+slug);
  }}
 }},true);
}})();
(function(){{
 if(window.__a11yFormsHooked)return;window.__a11yFormsHooked=true;
 function validateField(el){{
  if(!el||el.disabled||el.type==='hidden'||el.type==='submit'||el.type==='button')return true;
  var wrap=el.closest('.field');if(!wrap)return true;
  var val=(el.value||'').trim();
  var isBn=document.documentElement.lang==='bn';
  var msg='';
  if(el.hasAttribute('required')&&!val){{
   msg=isBn?'এই ঘরটি পূরণ করা আবশ্যক।':'Please fill out this required field.';
  }}else if(el.type==='email'&&val&&!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(val)){{
   msg=isBn?'অনুগ্রহ করে একটি সঠিক ইমেইল ঠিকানা লিখুন।':'Please enter a valid email address.';
  }}
  var errId=(el.id||el.name||'field')+'-err';
  var errEl=wrap.querySelector('.field-err');
  if(msg){{
   if(!errEl){{errEl=document.createElement('p');errEl.className='field-err';errEl.id=errId;errEl.setAttribute('role','alert');wrap.appendChild(errEl);}}
   errEl.textContent=msg;
   el.setAttribute('aria-invalid','true');
   el.setAttribute('aria-describedby',errEl.id);
   return false;
  }}else{{
   if(errEl)errEl.remove();
   el.removeAttribute('aria-invalid');
   if(el.getAttribute('aria-describedby')===errId)el.removeAttribute('aria-describedby');
   return true;
  }}
 }}
 document.addEventListener('blur',function(e){{
  var t=e.target;
  if(t&&t.form&&(t.form.id==='contactForm'||t.form.id==='consultForm')&&(t.value||'').trim()){{validateField(t);}}
 }},true);
 document.addEventListener('input',function(e){{
  var t=e.target;
  if(t&&t.getAttribute&&t.getAttribute('aria-invalid')==='true'){{validateField(t);}}
 }},true);
 document.addEventListener('submit',function(e){{
  var form=e.target;
  if(!form||(form.id!=='contactForm'&&form.id!=='consultForm'))return;
  var fields=Array.prototype.slice.call(form.querySelectorAll('input,textarea,select'));
  var firstBad=null;
  fields.forEach(function(f){{if(!validateField(f)&&!firstBad)firstBad=f;}});
  var status=form.querySelector('.form-status');
  if(!status){{status=document.createElement('div');status.className='form-status';status.setAttribute('role','status');status.setAttribute('aria-live','polite');form.appendChild(status);}}
  var isBn=document.documentElement.lang==='bn';
  if(firstBad){{
   e.preventDefault();e.stopImmediatePropagation();
   status.textContent=isBn?'অনুগ্রহ করে চিহ্নিত ঘরগুলো সঠিকভাবে পূরণ করুন।':'Please fix the highlighted fields before sending.';
   firstBad.focus();
  }}else{{
   status.textContent=isBn?'আপনার বার্তা প্রস্তুত করা হচ্ছে…':'Opening your message…';
  }}
 }},true);
}})();
"""
    return init_js


def patch_router_js(router_js):
    """Add /bn/ route awareness and subtle HyperOS 4 / iOS 3D pointer micro-tilt on desktop cards."""
    # Support /bn/ paths cleanly in router_js
    router_js = router_js.replace(
        "function fileFor(path){var slug=path.replace(/^\\//,'').replace(/\\/$/,'');\n  if(!slug)return 'index.html'; if(/\\.html$/.test(slug))return slug; return slug+'.html';}",
        "function fileFor(path){var p=path.replace(/^\\//,'').replace(/\\/$/,'');\n"
        "  if(!p)return 'index.html';\n"
        "  if(p==='bn')return 'bn/index.html';\n"
        "  if(/\\.html$/.test(p))return p;\n"
        "  return p+'.html';}",
    )
    router_js = router_js.replace(
        "function cleanFor(file){return file==='index.html'?'/':'/'+file.replace(/\\.html$/,'');}",
        "function cleanFor(file){if(file==='index.html')return '/';if(file==='bn/index.html')return '/bn/';return '/'+file.replace(/\\.html$/,'');}",
    )
    router_js = router_js.replace(
        "var m=/^(?:\\/)?([a-z0-9-]+)(?:\\.html)?(?:#(.+))?$/.exec(href);",
        "var m=/^(?:\\/)?((?:bn\\/)?[a-z0-9-]+|bn)(?:\\.html)?(?:#(.+))?$/.exec(href);",
    )
    router_js = router_js.replace(
        "go(m[1]==='index'?'index.html':m[1]+'.html',m[2]||null,true);",
        "go(m[1]==='index'?'index.html':(m[1]==='bn'?'bn/index.html':m[1]+'.html'),m[2]||null,true);",
    )
    router_js = router_js.replace(
        "var f=m[1]==='index'?'index.html':m[1]+'.html';",
        "var f=m[1]==='index'?'index.html':(m[1]==='bn'?'bn/index.html':m[1]+'.html');",
    )
    router_js = router_js.replace(
        "document.body.className=doc.body.className;",
        "document.documentElement.lang=doc.documentElement.lang||'en';document.body.className=doc.body.className;",
    )
    # Add subtle HyperOS 4 / iOS dimensional 3D tilt micro-interaction on hover-capable desktop devices
    router_js += r"""
(function(){
 if(window.__tiltInit)return;window.__tiltInit=true;
 if(!window.matchMedia||!matchMedia('(hover:hover)').matches||matchMedia('(prefers-reduced-motion:reduce)').matches)return;
 var active=null;
 document.addEventListener('pointermove',function(e){
  var card=e.target&&e.target.closest?e.target.closest('.card.proj,.card.serv,.card.exp,.card.tile,.card.case-box'):null;
  if(active&&active!==card){active.style.removeProperty('--rx');active.style.removeProperty('--ry');active.classList.remove('is-tilting');active=null;}
  if(!card)return;
  active=card;
  var r=card.getBoundingClientRect();
  var px=(e.clientX-r.left)/r.width-.5;
  var py=(e.clientY-r.top)/r.height-.5;
  card.style.setProperty('--rx',(-py*5.5).toFixed(2)+'deg');
  card.style.setProperty('--ry',(px*5.5).toFixed(2)+'deg');
  card.classList.add('is-tilting');
 },{passive:true});
 document.addEventListener('pointerleave',function(){
  if(active){active.style.removeProperty('--rx');active.style.removeProperty('--ry');active.classList.remove('is-tilting');active=null;}
 },true);
})();
"""
    return router_js


# HyperOS 4 + iOS-inspired visual language + P1/P2 layout & overlap fixes
HYPEROS_CSS = """
/* ==========================================================================
   HYPEROS 4 SOFT LIGHT GLASS THEME + SF PRO (iOS 15.5) + iOS-STYLE SQUIRCLE ICONS
   Skin-only visual layer: preserves layout, section order, copy, logos & SEO
   ========================================================================== */
:root{
  --font-sans:-apple-system,BlinkMacSystemFont,"SF Pro Display","SF Pro Text","Kohinoor Bangla","Bangla Sangam MN","Hind Siliguri","Noto Sans Bengali","Segoe UI",system-ui,sans-serif;
  --bg:#f2f6fc;
  --card:#ffffff;
  --ink:#0f172a;
  --body:#334155;
  --muted:#52637a;
  --faint:#596980;
  --line:#dbe5f4;
  --line2:#e9f0fa;
  --green:#0058e6;
  --green-d:#0044b8;
  --teal:#0369a1;
  --tint:rgba(0,88,230,.10);
  --tint2:#e8f1ff;
  --soft:#f6f9fe;
  --soft2:#eaf1fb;
  --shadow:0 1px 2px rgba(15,23,42,.06);
  --glass-bg:rgba(255,255,255,.76);
  --glass-bg-strong:rgba(248,251,255,.88);
  --glass-border:rgba(10,102,255,.14);
  --glass-highlight:rgba(255,255,255,.94);
  --elev-1:0 8px 24px -10px rgba(10,102,255,.14),0 1px 2px rgba(15,23,42,.05);
  --elev-2:0 20px 44px -14px rgba(10,102,255,.24),0 4px 12px -4px rgba(15,23,42,.08);
  --spring:cubic-bezier(.22,1,.36,1);
}
body.dark{
  --bg:#080d1a;
  --card:#10192d;
  --ink:#f1f5ff;
  --body:#cbd5e8;
  --muted:#94a6c4;
  --faint:#7b8fb3;
  --line:#1e2d4d;
  --line2:#16223b;
  --green:#3b8bff;
  --green-d:#60a5fa;
  --teal:#38bdf8;
  --tint:rgba(59,139,255,.16);
  --tint2:#112242;
  --soft:#0d1526;
  --soft2:#13203a;
  --shadow:0 1px 2px rgba(0,0,0,.40);
  --glass-bg:rgba(16,25,45,.76);
  --glass-bg-strong:rgba(12,19,36,.88);
  --glass-border:rgba(96,165,250,.20);
  --glass-highlight:rgba(219,234,254,.12);
  --elev-1:0 10px 28px -12px rgba(0,0,0,.52),0 1px 2px rgba(0,0,0,.35);
  --elev-2:0 22px 46px -14px rgba(5,16,42,.72),0 6px 14px -4px rgba(0,0,0,.48);
}

/* SF Pro (iOS 15.5) + Kohinoor Bangla typography across English & Bengali */
html,body,button,input,select,textarea{
  font-family:var(--font-sans)!important;
  -webkit-font-smoothing:antialiased;
  -moz-osx-font-smoothing:grayscale;
  text-rendering:optimizeLegibility;
}
h1,h2,.hh1,.hh2,.side-name{letter-spacing:-0.022em}
html[lang="bn"] body,html[lang="bn"] p,html[lang="bn"] li,.bn-tx{line-height:1.68;letter-spacing:0}
.card.stat b{font-variant-numeric:tabular-nums;color:var(--green)}

/* HyperOS 4 ambient sky-blue light field + floating bottom dock clearance */
html{scroll-padding-bottom:116px}
body{
  padding-bottom:128px!important;
  background-color:var(--bg);
  background-image:
    radial-gradient(960px 540px at 12% -6%,rgba(10,102,255,.13),transparent 62%),
    radial-gradient(820px 520px at 92% 4%,rgba(56,189,248,.12),transparent 60%),
    radial-gradient(700px 460px at 50% 100%,rgba(59,130,246,.08),transparent 65%);
  background-attachment:fixed;
}
body.dark{
  background-image:
    radial-gradient(960px 540px at 12% -6%,rgba(59,139,255,.18),transparent 62%),
    radial-gradient(820px 520px at 92% 4%,rgba(14,165,233,.14),transparent 60%),
    radial-gradient(700px 460px at 50% 100%,rgba(37,99,235,.12),transparent 65%);
}
footer{margin-bottom:24px}

/* HyperOS 4 Soft Light Glass cards with specular inner top highlight & luminous hover */
.card{
  position:relative;
  background:var(--glass-bg);
  backdrop-filter:blur(18px) saturate(170%);
  -webkit-backdrop-filter:blur(18px) saturate(170%);
  border:1px solid var(--glass-border);
  border-radius:22px;
  box-shadow:var(--elev-1),inset 0 1px 0 var(--glass-highlight);
  min-width:0;
  transition:transform .34s var(--spring),box-shadow .34s var(--spring),border-color .28s ease;
}
.card.proj,.card.svc,.card.serv,.card.exp,.card.tile,.card.stat,.card.focus-card,.case-box{
  transform-style:preserve-3d;
  will-change:transform;
}
.card.proj:hover,.card.svc:hover,.card.serv:hover,.card.exp:hover,.card.tile:hover,.card.stat:hover,.card.focus-card:hover,.case-box:hover{
  border-color:rgba(10,102,255,.34);
  box-shadow:var(--elev-2),inset 0 1px 0 var(--glass-highlight);
  transform:perspective(900px) rotateX(var(--rx,0deg)) rotateY(var(--ry,0deg)) translateY(-4px);
}
body.dark .card.proj:hover,body.dark .card.svc:hover,body.dark .card.serv:hover,body.dark .card.exp:hover,body.dark .card.tile:hover,body.dark .card.stat:hover,body.dark .card.focus-card:hover{
  border-color:rgba(96,165,250,.45);
}
.card.is-tilting{transition:transform .12s ease-out,box-shadow .24s var(--spring),border-color .24s ease}

/* Sidebar avatar ring & availability pill */
aside.card .avatar{
  border:3px solid rgba(255,255,255,.92);
  box-shadow:0 10px 26px -8px rgba(10,102,255,.32),0 0 0 1px rgba(10,102,255,.18);
}
body.dark aside.card .avatar{
  border-color:rgba(96,165,250,.35);
  box-shadow:0 10px 26px -8px rgba(0,0,0,.6);
}
.avail{
  background:rgba(22,163,74,.10);
  border:1px solid rgba(22,163,74,.22);
  border-radius:999px;
}

/* Original iOS-Style Squircle Icon System (uniform shape, size, specular depth; preserves original logos) */
.card.stat .ic,
.card.svc .ic,
.card.serv .ic,
.card.exp .logo,
.tile .ic,
.card.focus-card .ic,
.fbcard .ic,
.cta-card .ic{
  width:42px;height:42px;min-width:42px;
  border-radius:13px!important;
  display:inline-flex;align-items:center;justify-content:center;
  background:linear-gradient(145deg,#0a66ff,#38bdf8)!important;
  color:#ffffff!important;
  border:1px solid rgba(255,255,255,.32)!important;
  box-shadow:0 8px 18px -6px rgba(10,102,255,.46),inset 0 1px 0 rgba(255,255,255,.45)!important;
  transition:transform .24s var(--spring),box-shadow .24s var(--spring);
}
.card.stat .ic svg,.card.svc .ic svg,.card.serv .ic svg,.card.exp .logo svg,.tile .ic svg,.card.focus-card .ic svg,.fbcard .ic svg,.cta-card .ic svg{
  width:20px;height:20px;stroke-width:1.9;color:#ffffff;stroke:currentColor;
}
/* Harmonious iOS-style squircle palette variations across grid cards */
.card.stat:nth-child(2) .ic,.card.svc:nth-child(2) .ic,.card.exp:nth-child(2) .logo,.tile:nth-child(2) .ic,.card.focus-card:nth-child(2) .ic{
  background:linear-gradient(145deg,#2563eb,#6366f1)!important;
  box-shadow:0 8px 18px -6px rgba(79,70,229,.42),inset 0 1px 0 rgba(255,255,255,.45)!important;
}
.card.stat:nth-child(3) .ic,.card.svc:nth-child(3) .ic,.card.exp:nth-child(3) .logo,.tile:nth-child(3) .ic,.card.focus-card:nth-child(3) .ic{
  background:linear-gradient(145deg,#0284c7,#06b6d4)!important;
  box-shadow:0 8px 18px -6px rgba(6,182,212,.42),inset 0 1px 0 rgba(255,255,255,.45)!important;
}
.card.stat:nth-child(4) .ic,.tile:nth-child(4) .ic{
  background:linear-gradient(145deg,#0d9488,#14b8a6)!important;
  box-shadow:0 8px 18px -6px rgba(13,148,136,.40),inset 0 1px 0 rgba(255,255,255,.45)!important;
}
.tile:nth-child(5) .ic{
  background:linear-gradient(145deg,#1d4ed8,#3b82f6)!important;
}
.tile:nth-child(6) .ic{
  background:linear-gradient(145deg,#0369a1,#38bdf8)!important;
}

/* Social & Connect iOS-style frosted glass squircle tiles */
.soc,#connectRow a,.circbtn{
  border-radius:13px!important;
  background:var(--glass-bg-strong)!important;
  border:1px solid var(--glass-border)!important;
  color:var(--green-d)!important;
  box-shadow:0 4px 12px -4px rgba(10,102,255,.14),inset 0 1px 0 var(--glass-highlight)!important;
  transition:transform .22s var(--spring),background-color .22s ease,border-color .22s ease,box-shadow .22s ease,color .22s ease;
}
.soc:hover,#connectRow a:hover,.circbtn:hover{
  transform:translateY(-2px);
  border-color:rgba(10,102,255,.38)!important;
  background:linear-gradient(145deg,#0a66ff,#2563eb)!important;
  color:#ffffff!important;
  box-shadow:0 10px 20px -6px rgba(10,102,255,.45)!important;
}
body.dark .soc,body.dark #connectRow a,body.dark .circbtn{color:#93c5fd!important}

/* Signature HyperOS 4 blue liquid-glass banners (.fbcard & .cta-card) */
.card.fbcard{
  background:linear-gradient(135deg,rgba(10,102,255,.10),rgba(56,189,248,.12),rgba(255,255,255,.82))!important;
  border-color:rgba(10,102,255,.22)!important;
}
body.dark .card.fbcard{
  background:linear-gradient(135deg,rgba(10,102,255,.24),rgba(56,189,248,.14),rgba(16,25,45,.84))!important;
  border-color:rgba(96,165,250,.32)!important;
}
.card.cta-card{
  background:linear-gradient(155deg,rgba(255,255,255,.86),rgba(232,241,255,.84))!important;
  border-color:rgba(10,102,255,.20)!important;
}
body.dark .card.cta-card{
  background:linear-gradient(155deg,rgba(16,25,45,.86),rgba(17,34,66,.84))!important;
  border-color:rgba(96,165,250,.28)!important;
}

/* Elevated tactile capsule buttons + HyperOS 4 Electric Blue primary & WhatsApp CTA */
.btn,.pill{
  border-radius:999px;
  transition:transform .24s var(--spring),box-shadow .24s var(--spring),background-color .2s ease,color .2s ease,border-color .2s ease;
}
.btn:active,.pill:active{transform:scale(.97)}
.btn.pri,.btn-pri,.btn.primary,.fbcard .btn{
  background:linear-gradient(135deg,#0a66ff,#0052d9)!important;
  color:#fff!important;
  border:1px solid rgba(255,255,255,.24)!important;
  box-shadow:0 10px 22px -8px rgba(10,102,255,.54),inset 0 1px 0 rgba(255,255,255,.32)!important;
}
.btn.pri:hover,.btn-pri:hover,.btn.primary:hover,.fbcard .btn:hover{
  background:linear-gradient(135deg,#1d74ff,#004ecc)!important;
  transform:translateY(-2px);
  box-shadow:0 14px 28px -8px rgba(10,102,255,.64)!important;
}
.btn-wa,.pill.g{
  background:linear-gradient(135deg,#16a34a,#15803d)!important;
  color:#fff!important;
  border:1px solid rgba(255,255,255,.20)!important;
  box-shadow:0 10px 20px -8px rgba(21,128,61,.50),inset 0 1px 0 rgba(255,255,255,.28)!important;
}
.btn-wa:hover,.pill.g:hover{
  background:linear-gradient(135deg,#15803d,#166534)!important;
  transform:translateY(-2px);
  box-shadow:0 14px 26px -8px rgba(21,128,61,.62)!important;
}

/* Frosted HyperOS 4 / iOS floating bottom dock */
.bottomnav{
  background:var(--glass-bg-strong)!important;
  backdrop-filter:blur(24px) saturate(190%)!important;
  -webkit-backdrop-filter:blur(24px) saturate(190%)!important;
  border:1px solid var(--glass-border)!important;
  border-radius:26px!important;
  box-shadow:0 18px 40px -12px rgba(10,102,255,.24),0 4px 12px rgba(15,23,42,.08),inset 0 1px 0 var(--glass-highlight)!important;
}
.bottomnav a,.bottomnav button{
  border-radius:16px!important;
  transition:transform .22s var(--spring),background-color .22s ease,color .22s ease;
}
.bottomnav a:active,.bottomnav button:active{transform:scale(.94)}
.bottomnav a.on,.bottomnav button.on{
  background:linear-gradient(135deg,rgba(10,102,255,.16),rgba(56,189,248,.14))!important;
  color:var(--green)!important;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.72)!important;
}
body.dark .bottomnav a.on,body.dark .bottomnav button.on{
  background:linear-gradient(135deg,rgba(59,139,255,.24),rgba(56,189,248,.16))!important;
  color:#93c5fd!important;
}

/* Frosted mobile/sticky headers & language switcher */
.mhead,.tools-head,.topbar{
  background:var(--glass-bg-strong);
  backdrop-filter:blur(18px) saturate(175%);
  -webkit-backdrop-filter:blur(18px) saturate(175%);
}
.lang button.on{
  background:linear-gradient(135deg,#0a66ff,#0052d9)!important;
  color:#ffffff!important;
  box-shadow:0 4px 12px -4px rgba(10,102,255,.55);
}

/* Sidebar brand name (replaces <h2> before <h1>) */
.side-name{
  font-size:20px;font-weight:700;line-height:1.25;margin:10px 0 4px;color:var(--ink);
}
.foot-head{
  font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;
  color:var(--muted);margin:0 0 10px;
}

/* P1/P2 FIX: Prevent 3-column desktop grid cramping & card action clipping inside sidebar layout */
.grid3{
  display:grid;
  grid-template-columns:repeat(3,minmax(0,1fr));
  gap:14px;
  padding:0;
}
@media(min-width:1025px) and (max-width:1379px){
  .grid3{grid-template-columns:repeat(2,minmax(0,1fr))!important}
}
@media(max-width:1024px) and (min-width:641px){
  .grid3{grid-template-columns:repeat(2,minmax(0,1fr))!important}
}
@media(max-width:640px){
  .grid3{grid-template-columns:minmax(0,1fr)!important}
}

/* P1/P2 FIX: Service/Project/Experience card overflow protection */
.svc,.serv,.proj,.exp{overflow:hidden;min-width:0;box-sizing:border-box}
.svc .row,.serv .acts,.serv .row,.card .row{
  display:flex;flex-wrap:wrap;gap:6px 8px;align-items:center;min-width:0;
}
.svc .row a,.serv .acts a,.serv .row a{white-space:nowrap;flex-shrink:0}
.serv .det,.serv .det2{margin-left:auto}

/* P1/P2 FIX: Experience card badges sit cleanly above title */
.exp .top,.exp .exp-top{
  display:flex;flex-direction:column;align-items:flex-start;gap:6px;
}
.exp .badge,.exp .tag,.exp .tag2,.svc .tag2{
  align-self:flex-start;max-width:100%;white-space:nowrap;
  background:var(--tint2);color:var(--green-d);border:1px solid var(--glass-border);
  border-radius:999px;
}
.exp h3,.exp .role{
  word-break:normal;overflow-wrap:break-word;line-height:1.28;
}

/* P2 FIX: Tighten vertical spacing below hero */
.hero{margin-bottom:14px;border-radius:24px;overflow:hidden}
.stats{min-height:0;margin-top:12px}
.connect{min-height:0;margin-top:12px}

/* Curated /projects section headings & original product logos preserved */
.proj-group-head{
  display:flex;align-items:center;justify-content:space-between;gap:12px;
  margin:24px 2px 12px;flex-wrap:wrap;
}
.proj-group-head h2{margin:0;font-size:20px;font-weight:700;color:var(--ink)}
.count-pill{
  display:inline-flex;align-items:center;padding:4px 12px;border-radius:999px;
  font-size:12px;font-weight:700;background:var(--tint2);color:var(--green-d);
  border:1px solid var(--glass-border);
}
.flagship-grid .card.proj{
  border-color:rgba(10,102,255,.24);
}
.card.proj .pic{
  border-radius:14px;
  background:var(--soft);
  border:1px solid var(--glass-border);
}
.card.proj .pic img{
  width:44px;height:44px;object-fit:contain;border-radius:10px;
}

/* Flagship Case Study detail layout */
.detail-hero .proj-logo.has-logo{
  background:var(--card);border:1px solid var(--glass-border);padding:6px;
  box-shadow:var(--elev-1);border-radius:16px;
}
.detail-hero .proj-logo.has-logo img{width:100%;height:100%;object-fit:contain;border-radius:10px}
.case-grid{
  display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));
  gap:14px;margin:20px 0;
}
.case-box{
  background:var(--soft);border:1px solid var(--glass-border);border-radius:18px;
  padding:16px 18px;
}
body.dark .case-box{background:rgba(59,139,255,.06)}
.case-box h2{font-size:15px;font-weight:700;margin:0 0 8px;color:var(--green-d)}
.case-box p,.case-box li{font-size:13.5px;line-height:1.6;color:var(--body);margin:0}
.case-box ul{padding-left:18px;margin:0;display:grid;gap:6px}

/* /about banner portrait head clearance & balanced FIND ME ONLINE grid */
.about-hero img,.about-banner img,.portrait img{object-position:center 14%}
.about-socials{
  display:grid;grid-template-columns:repeat(auto-fill,minmax(44px,1fr));
  gap:8px;max-width:100%;
}
.about-socials .soc{width:100%;height:44px;border-radius:13px}


/* ==========================================================================
   STANDALONE CENTERED GREETING BLOCK (.card.topbar) — DESKTOP & MOBILE
   Distinct HyperOS 4 Soft Light Glass pill above hero with smooth animations
   ========================================================================== */
@keyframes topbarRise{
  0%{opacity:0;transform:translateY(-8px) scale(.985)}
  100%{opacity:1;transform:translateY(0) scale(1)}
}
@keyframes topbarSheen{
  0%,100%{transform:translateX(-120%) skewX(-18deg);opacity:0}
  45%{opacity:0}
  52%{opacity:.55}
  65%{transform:translateX(220%) skewX(-18deg);opacity:0}
}
@keyframes dotPulse{
  0%,100%{box-shadow:0 0 0 0 rgba(10,102,255,.38)}
  50%{box-shadow:0 0 0 7px rgba(10,102,255,0)}
}

.card.topbar{
  position:sticky;top:14px;z-index:40;
  display:grid!important;
  grid-template-columns:1fr auto 1fr;
  align-items:center;
  gap:12px;
  padding:14px 20px!important;
  margin:0 0 16px!important;
  border-radius:22px!important;
  background:linear-gradient(135deg,rgba(10,102,255,.08),rgba(56,189,248,.07) 48%,rgba(255,255,255,.90))!important;
  border:1px solid rgba(10,102,255,.20)!important;
  box-shadow:0 12px 28px -12px rgba(10,102,255,.20),0 2px 6px rgba(15,23,42,.05),inset 0 1px 0 rgba(255,255,255,.96)!important;
  backdrop-filter:blur(22px) saturate(185%)!important;
  -webkit-backdrop-filter:blur(22px) saturate(185%)!important;
  overflow:hidden;
  animation:topbarRise .62s var(--spring) both;
}
body.dark .card.topbar{
  background:linear-gradient(135deg,rgba(59,139,255,.18),rgba(14,165,233,.12) 48%,rgba(16,25,45,.88))!important;
  border-color:rgba(96,165,250,.28)!important;
  box-shadow:0 14px 30px -12px rgba(0,0,0,.60),inset 0 1px 0 rgba(219,234,254,.14)!important;
}
.card.topbar::after{
  content:"";
  position:absolute;top:0;left:0;width:36%;height:100%;
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.55),transparent);
  pointer-events:none;
  animation:topbarSheen 7.5s ease-in-out infinite;
}
body.dark .card.topbar::after{
  background:linear-gradient(90deg,transparent,rgba(147,197,253,.16),transparent);
}
.card.topbar .dot{
  justify-self:start;
  width:10px;height:10px;border-radius:50%;
  background:linear-gradient(135deg,#0a66ff,#38bdf8);
  margin:0;
  animation:dotPulse 2.8s ease-in-out infinite;
}
.card.topbar > div:first-of-type{
  grid-column:2;
  text-align:center;
  min-width:0;
}
.card.topbar > div:first-of-type b{
  display:block;
  font-size:15.5px!important;
  font-weight:700!important;
  line-height:1.3;
  letter-spacing:-0.015em;
  color:var(--green-d)!important;
}
body.dark .card.topbar > div:first-of-type b{color:#93c5fd!important}
.card.topbar > div:first-of-type p{
  margin:3px auto 0!important;
  font-size:12.5px!important;
  line-height:1.45!important;
  color:var(--body)!important;
  max-width:46ch;
  text-wrap:balance;
}
.card.topbar .tools{
  grid-column:3;
  justify-self:end;
  display:flex;align-items:center;gap:8px;
}

/* Tablet & Mobile: standalone centered glass card with crisp breathing room above hero */
@media(max-width:1024px){
  .card.topbar{
    position:relative!important;top:auto!important;
    display:flex!important;flex-direction:column!important;
    align-items:center!important;justify-content:center!important;
    gap:4px!important;
    padding:14px 20px 15px!important;
    margin:10px 0 14px!important;
    border-radius:20px!important;
    text-align:center!important;
  }
  .card.topbar .dot{
    display:block!important;
    position:static!important;
    width:8px!important;height:8px!important;
    margin:0 auto 2px!important;
  }
  .card.topbar .tools{display:none!important}
  .card.topbar > div:first-of-type{width:100%;text-align:center!important}
  .card.topbar > div:first-of-type b{font-size:15px!important}
  .card.topbar > div:first-of-type p{font-size:12.5px!important;display:block!important}
}
@media(max-width:640px){
  .card.topbar{
    padding:13px 16px 14px!important;
    margin:8px 0 14px!important;
    border-radius:18px!important;
  }
  .card.topbar > div:first-of-type b{font-size:14.5px!important}
  .card.topbar > div:first-of-type p{font-size:12px!important;line-height:1.45!important}
}

/* Respect reduced motion for greeting block animations */
@media(prefers-reduced-motion:reduce){
  .card.topbar,.card.topbar::after,.card.topbar .dot{animation:none!important}
  .card.topbar::after{display:none!important}
}

/* Respect reduced motion */
@media(prefers-reduced-motion:reduce){
  .card,.card:hover,.btn,.pill,.soc,#connectRow a,.circbtn,.bottomnav a,.bottomnav button{transition:none!important;transform:none!important}
}

/* ==========================================================================
   UI/UX PRO MAX AUDIT POLISH: A11y, Touch Targets, >=12px Type, Form Errors
   ========================================================================== */
.sr-only{
  position:absolute;width:1px;height:1px;padding:0;margin:-1px;
  overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0;
}
.skip-link{
  position:fixed;top:-64px;left:12px;z-index:1000;
  padding:10px 16px;border-radius:12px;
  background:var(--green);color:#fff;font-weight:700;font-size:14px;
  text-decoration:none;box-shadow:0 8px 24px rgba(0,88,230,.32);
  transition:top .18s var(--spring);
}
.skip-link:focus{top:12px;outline:3px solid #fff;outline-offset:2px}
main:focus{outline:none}

/* Raise sub-12px micro-labels to >=12px for readability (especially Bangla) */
.chip,.tag2,.portrait .tag,.searchme,.exp .links a,
.bottomnav a,.bottomnav button,.pop h5,.pop .hh5,
.searchbox .res small,.mhead .prof span,.stat span,
.eyebrow,.meta-box small,.topbar p,.hero .badge{
  font-size:max(12px,0.75rem);
}

/* Touch target minimums (44x44px) with comfortable spacing */
.soc,.car-btns button{min-width:44px;min-height:44px}
.lang button{min-width:44px;min-height:36px}
.pill,.chip{min-height:36px;display:inline-flex;align-items:center}
@media(pointer:coarse),(max-width:768px){
  .soc,.car-btns button,.lang button,.pill,.chip,.circbtn{min-width:44px;min-height:44px}
  .soc-row,.car-btns,.pill-links{gap:8px}
}

/* Accessible inline form validation & status feedback */
.field [aria-invalid="true"]{
  border-color:#b42318!important;
  box-shadow:0 0 0 3px rgba(180,35,24,.14)!important;
}
body.dark .field [aria-invalid="true"]{
  border-color:#f87171!important;
  box-shadow:0 0 0 3px rgba(248,113,113,.18)!important;
}
.field-err{
  margin:5px 0 0;font-size:12.5px;line-height:1.4;font-weight:600;
  color:#b42318;
}
body.dark .field-err{color:#fca5a5}
.form-status{
  margin-top:12px;min-height:1.4em;font-size:13.5px;font-weight:600;
  color:var(--green-d);
}
body.dark .form-status{color:#93c5fd}
"""


def upgrade_css(css: str) -> str:
    replacements = [
        ("#7f1d1d", "#0058e6"), ("#7F1D1D", "#0058e6"),
        ("#5f1212", "#0044b8"), ("#5F1212", "#0044b8"),
        ("#991b1b", "#0369a1"), ("#991B1B", "#0369a1"),
        ("#b91c1c", "#2563eb"), ("#d98c7a", "#60a5fa"),
        ("#f7ecec", "#e8f1ff"), ("#fff7ea", "#f2f6fc"),
        ("#fffaf2", "#f6f9fe"), ("#f7ead9", "#eaf1fb"),
        ("#eadfce", "#dbe5f4"), ("#f3e9d7", "#e9f0fa"),
        ("#2b1214", "#112242"),
        ("rgba(127,29,29,", "rgba(0,88,230,"),
        ("rgba(95,18,18,", "rgba(0,68,184,"),
        ("rgba(153,27,27,", "rgba(3,105,161,"),
        ("rgba(217,140,122,", "rgba(96,165,250,"),
        ("height:min(868px,calc(100vh - 32px))",
         "height:min(868px,calc(100vh - 32px));height:min(868px,calc(100dvh - 32px))"),
    ]
    for old, new in replacements:
        css = css.replace(old, new)
    # Replace implicit `transition:.2s` (which animates all properties) with scoped GPU/paint props
    css = re.sub(
        r"transition\s*:\s*(0?\.\d+s)\s*([;}])",
        r"transition:transform \1,background-color \1,border-color \1,color \1,box-shadow \1,opacity \1\2",
        css,
    )
    if "HYPEROS 4 SOFT LIGHT GLASS THEME" not in css:
        css = css + "\n" + HYPEROS_CSS
    return css
