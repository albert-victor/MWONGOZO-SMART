/**
 * SAM — Smart Admission Mate for MWONGOZO SMART.
 * OpenRouter AI when configured (POST /assistant/chat); rule-based fallback offline.
 */
(function (global) {
  "use strict";

  var SYSTEM_CONTEXT = {
    name_sw: "MWONGOZO SMART",
    name_en: "MWONGOZO SMART",
    role_sw:
      "Mfumo wa mwongozo wa kujiunga vyuo nchini Tanzania: matokeo (NECTA), mapendekezo kulingana na Mwongozo wa TCU, orodha ya vyuo, na mwongozo wa mkopo HESLB.",
    role_en:
      "Tanzania university admission guide: NECTA results, TCU guidebook-based recommendations, institution directory, and HESLB loan guidance.",
    apis: [
      "GET / — ukurasa wa nyumbani",
      "GET /health — hali ya mfumo",
      "GET /meta — idadi ya programme na vyuo",
      "POST /recommend — mapendekezo kutoka matokeo",
      "POST /student/results/lookup — CSEE/ACSEE kutoka NECTA au TETEA",
      "POST /student/results/recommend — lookup + mapendekezo",
      "GET /institutions — orodha ya vyuo",
      "POST /loan/track — fuatilia mkopo (demo)",
    ],
    data_sw:
      "Programme ~558, vyuo ~65, SQLite cache kwa matokeo yaliyotafutwa awali, Mwongozo TCU 2025/2026.",
    data_en: "~558 programmes, ~65 institutions, SQLite cache for past exam lookups, TCU 2025/2026 guidebook.",
    limits_sw:
      "Si tovuti rasmi ya TCU/NECTA/HESLB. Akaunti na OLAS halisi ni demo. Mapendekezo ni mwongozo wa eligibility, si uhakika wa kuchaguliwa.",
    limits_en:
      "Not the official TCU/NECTA/HESLB site. Login and OLAS tracking are demo. Recommendations are eligibility guidance, not admission guarantees.",
  };

  var TOPICS = [
    {
      id: "results-how",
      icon: "fa-file-lines",
      chip_sw: "Ninapataje matokeo?",
      chip_en: "How do I get results?",
      title_sw: "Kupata matokeo yako",
      title_en: "Getting your results",
      keywords: [
        "results",
        "matokeo",
        "get my",
        "get results",
        "how can i get",
        "ninpateje",
        "ninaweza kupata",
        "weka matokeo",
        "ingiza matokeo",
        "view results",
        "my grades",
        "my marks",
      ],
      answer_sw:
        "Ili kupata matokeo yako kwenye MWONGOZO SMART:\n\n" +
        "Hatua 1: Fungua kichupo cha Matokeo kwenye menyu kuu.\n" +
        "Hatua 2: Chagua kiwango chako — Form 4 (CSEE) au Form 6 (ACSEE).\n" +
        "Hatua 3: Weka mwaka wa mtihani na nambari yako ya mtihani (mfano S0140/0012/2024).\n" +
        "Hatua 4: Bofya Pakua matokeo kutoka NECTA ili mfumo vijaze alama kiotomatiki — au jaza masomo kwa mkono.\n" +
        "Hatua 5: Hakikisha masomo yameonekana kwenye fomu, kisha bofya Pata mapendekezo ili uone programme zinazofaa.\n\n" +
        "Huhitaji kuingia kwa akaunti ili kuanza. Ikiwa NECTA haipatikani mara moja, jaribu tena baada ya dakika chache au tumia alama ulizojaza mwenyewe.",
      answer_en:
        "To get your results in MWONGOZO SMART:\n\n" +
        "Step 1: Open the Results section from the main menu.\n" +
        "Step 2: Choose your level — Form 4 (CSEE) or Form 6 (ACSEE).\n" +
        "Step 3: Enter your exam year and index number (for example S0140/0012/2024).\n" +
        "Step 4: Click Fetch from NECTA to fill in your grades automatically — or type your subjects and grades manually.\n" +
        "Step 5: Check that your subjects appear on the form, then click Get Recommendations to see matching programmes.\n\n" +
        "You do not need to log in to start. If NECTA is slow, wait a moment and try again, or enter your grades manually.",
    },
    {
      id: "start",
      icon: "fa-rocket",
      chip_sw: "Jinsi ya kuanza?",
      chip_en: "How to start?",
      title_sw: "Jinsi ya kuanza",
      title_en: "How to get started",
      keywords: ["anza", "start", "begin", "karibu", "kuanza", "hatua"],
      answer_sw:
        "Hatua 1: Fungua Matokeo na chagua Form 4 au Form 6.\n" +
        "Hatua 2: Pakua kutoka NECTA au jaza alama kwa mkono.\n" +
        "Hatua 3: Bofya Pata mapendekezo.\n" +
        "Hatua 4: Kwa mkopo fungua Mkopo na HESLB. Kwa vyuo fungua Vyuo na programme.",
      answer_en:
        "Step 1: Open Results and choose Form 4 or Form 6.\n" +
        "Step 2: Fetch from NECTA or enter grades manually.\n" +
        "Step 3: Click Get Recommendations.\n" +
        "Step 4: For loans open Loan and HESLB. For universities open Universities and programmes.",
    },
    {
      id: "greeting",
      chip_sw: "SAM ni nani?",
      chip_en: "Who is SAM?",
      title_sw: "SAM ni nani",
      title_en: "Who is SAM",
      keywords: ["sam", "msaidizi", "bot", "nani", "who"],
      answer_sw:
        "Mimi ni SAM (Smart Admission Mate) — msaidizi wa ndani wa MWONGOZO SMART. Ninajibu kuhusu NECTA, TCU, mapendekezo, vyuo, na HESLB kwa mujibu wa mfumo huu — si ChatGPT wa nje.",
      answer_en:
        "I'm SAM (Smart Admission Mate), the in-app guide for MWONGOZO SMART. I explain NECTA, TCU, recommendations, universities, and HESLB based on this system — not an external AI.",
    },
    {
      id: "necta",
      chip_sw: "Jinsi ya pakua NECTA?",
      chip_en: "Fetch NECTA how?",
      title_sw: "Kupakia matokeo NECTA",
      title_en: "Loading NECTA results",
      keywords: [
        "necta",
        "cno",
        "nambari",
        "index",
        "tetea",
        "matokeo",
        "pakua",
        "form 4",
        "form 6",
        "fetch",
        "download",
      ],
      answer_sw:
        "Chagua Form 4 au Form 6, weka mwaka halisi, kisha nambari ya mtihani (mf. S0123/0027/2024). Bofya Pakua matokeo kutoka NECTA. Mfumo hutumia NECTA online (miaka mipya) au TETEA (miaka ya zamani). Matokeo yaliyotafutwa hifadhiwa kwenye cache — ukishapakia mara moja, yanapatikana hata mtandao ukichelewa.",
      answer_en:
        "Pick Form 4 or Form 6, enter the correct year, then index number (e.g. S0123/0027/2024). Click Fetch from NECTA. Uses NECTA online (recent years) or TETEA (archive). Past lookups are cached for offline fallback.",
    },
    {
      id: "necta-format",
      chip_sw: "Muundo wa nambari NECTA",
      chip_en: "NECTA number format",
      title_sw: "Nambari ya mtihani (CNO)",
      title_en: "Exam index number",
      keywords: ["muundo", "format", "s0140", "namba", "cno", "index"],
      answer_sw:
        "Muundo: KITUO/NAMBA/MWAKA — mfano `S0140/0012/2024` au `S0140-0012`. Kituo ni herufi + namba (S0140), namba ya mtihani ndani ya shule, mwaka wa mtihani.",
      answer_en:
        "Format: CENTRE/NUMBER/YEAR — e.g. `S0140/0012/2024`. Centre code + candidate serial + exam year.",
    },
    {
      id: "recommend",
      chip_sw: "Mapendekezo yanafanyaje?",
      chip_en: "How recommendations work?",
      title_sw: "Mapendekezo ya programu",
      title_en: "Programme recommendations",
      keywords: ["recommend", "programme", "eligible", "tcu", "alama", "points", "pata"],
      answer_sw:
        "Baada ya kuweka matokeo, mfumo hulinganisha alama zako na Mwongozo wa TCU: masomo, pointi, na combination. Unaona programme zilizokidhi na zile karibu na kufaa. Hii ni mwongozo tu — si uhakiko wa kuchaguliwa.",
      answer_en:
        "After you enter your results, the app compares your grades to the TCU guidebook: subjects, points, and combination. You see programmes you match and borderline options. This is guidance only — not a guarantee of admission.",
    },
    {
      id: "combination",
      chip_sw: "Combination (PCM, HGK)",
      chip_en: "Combinations (PCM, HGK)",
      title_sw: "Combination na masomo",
      title_en: "Combination and subjects",
      keywords: ["combination", "pcm", "hgk", "pcb", "hgk", "masomo", "a-level"],
      answer_sw:
        "Kwa A-Level chagua combination (PCM, PCB, HGK, n.k.). Combination ya sanaa/humanities haiwezi kufungua baadhi ya programme za STEM/health — mfumo huonyesha hilo kwenye mapendekezo.",
      answer_en:
        "For A-Level pick your combination (PCM, PCB, HGK, etc.). Arts/humanities combos block some STEM/health routes — the engine reflects that in results.",
    },
    {
      id: "o-level",
      chip_sw: "Form 4 na degree",
      chip_en: "Form 4 and degree",
      title_sw: "O-Level na shahada",
      title_en: "O-Level and bachelor routes",
      keywords: ["form 4", "o-level", "csee", "degree", "bachelor", "shahada", "division"],
      answer_sw:
        "Kwa CSEE (Form 4), mfumo hulinganisha zaidi njia za certificate/diploma — si kuingia moja kwa moja shahada kama A-Level. Angalia division na masomo kwenye fomu.",
      answer_en:
        "For CSEE (Form 4), matching focuses on certificate/diploma pathways — not direct bachelor entry like A-Level. Check division and subjects on the form.",
    },
    {
      id: "directory",
      chip_sw: "Tofauti vyuo vs mapendekezo",
      chip_en: "Directory vs recommendations",
      title_sw: "Vyuo & programme",
      title_en: "University directory",
      keywords: ["chuo", "university", "directory", "vyuo", "orodha", "institution"],
      answer_sw:
        "Vyuo & programme = orodha ya kuchunguza (mkoa, umma/binafsi). Mapendekezo = kulingana na matokeo yako. API: `GET /institutions`.",
      answer_en:
        "Universities & programmes = browse list by region/ownership. Recommendations = based on your grades. API: `GET /institutions`.",
    },
    {
      id: "heslb",
      chip_sw: "Mkopo HESLB / OLAS",
      chip_en: "HESLB loan / OLAS",
      title_sw: "Mkopo wa HESLB",
      title_en: "HESLB loan",
      keywords: ["heslb", "mkopo", "olas", "loan", "nida", "rita", "batch"],
      answer_sw:
        "Fungua Mkopo & HESLB → Mwongozo (viungo rasmi: heslb.go.tz, OLAS, NIDA, RITA). Fuatilia (demo) si OLAS halisi — ni mfano tu. Thibitisha deadline kila mwaka kwenye tovuti ya HESLB.",
      answer_en:
        "Open Loan & HESLB → Guidance (official links). Track (demo) is not live OLAS. Always confirm deadlines on HESLB's site.",
    },
    {
      id: "names",
      chip_sw: "Majina na NIDA",
      chip_en: "Names and NIDA",
      title_sw: "Majina na vyeti",
      title_en: "Names and certificates",
      keywords: ["jina", "name", "nida", "rita", "nin", "cheti"],
      answer_sw:
        "Makosa ya kawaida: majina tofauti kwenye NIDA, RITA, na NECTA. Rekebisha kabla ya OLAS. NIN tarakimu 20.",
      answer_en:
        "Common issue: mismatched names on NIDA, RITA, and NECTA. Fix before OLAS. NIN is 20 digits.",
    },
    {
      id: "account",
      chip_sw: "Kuingia / akaunti",
      chip_en: "Login / account",
      title_sw: "Akaunti",
      title_en: "Account",
      keywords: ["ingia", "login", "account", "akaunti", "demo"],
      answer_sw:
        "Unaweza kutumia mfumo bila kuingia. Kitufe cha Ingia ni demo ya UI — hakuna akaunti halisi ya backend bado.",
      answer_en:
        "You can use the app without logging in. Login is a UI demo — no real backend accounts yet.",
    },
    {
      id: "errors",
      chip_sw: "NECTA haifanyi kazi",
      chip_en: "NECTA not working",
      title_sw: "Hitilafu / NECTA",
      title_en: "Errors / NECTA",
      keywords: ["error", "hitilafu", "fail", "mtandao", "offline", "cache"],
      answer_sw:
        "Angalia intaneti, mwaka na CNO. Jaribu tena baada ya dakika — matokeo yaliyopatikana hapo awali yanaweza kutoka cache. Onyesha upya ukurasa (Ctrl+Shift+R).",
      answer_en:
        "Check internet, year, and CNO. Retry later — previous successful lookups may load from cache. Hard refresh (Ctrl+Shift+R).",
    },
    {
      id: "official",
      chip_sw: "Viungo rasmi",
      chip_en: "Official links",
      title_sw: "Viungo rasmi",
      title_en: "Official links",
      keywords: ["rasmi", "official", "tovuti", "link", "necta.go", "tcu"],
      answer_sw:
        "NECTA: necta.go.tz · TCU: tcu.go.tz · HESLB: heslb.go.tz · OLAS: olas.heslb.go.tz · NIDA · RITA. MWONGOZO SMART haibadili sera zao.",
      answer_en:
        "NECTA, TCU, HESLB, OLAS, NIDA, RITA — use their official sites for binding decisions.",
    },
    {
      id: "tcu",
      chip_sw: "TCU Guidebook ni nini?",
      chip_en: "What is TCU Guidebook?",
      title_sw: "TCU Guidebook",
      title_en: "TCU Guidebook",
      keywords: ["tcu", "guidebook", "mwongozo", "viwango"],
      answer_sw:
        "TCU inachapisha Mwongozo wa Uchaguzi wa Vyuo. MWONGOZO SMART hutumia data ya programme na masharti kutoka mwongozo huo (2025/2026) — si badala ya portal rasmi ya TCU.",
      answer_en:
        "TCU publishes the university admission guidebook. This app uses programme requirements from that guide — not a replacement for TCU's official portal.",
    },
    {
      id: "points",
      chip_sw: "Alama za TCU (points)",
      chip_en: "TCU points",
      title_sw: "Alama za TCU",
      title_en: "TCU points",
      keywords: ["point", "alama", "principal", "gpa", "aggregate"],
      answer_sw:
        "A-Level: huhesabu point kutoka masomo kuu (kawaida hadi 3). O-Level: division na idadi ya masomo yaliyopita. Kila programme ina minimum points kwenye orodha.",
      answer_en:
        "A-Level: points from principal subjects (typically top 3). O-Level: passes and division. Each programme has a minimum points threshold.",
    },
    {
      id: "saved",
      chip_sw: "Kuhifadhi mapendekezo",
      chip_en: "Save recommendations",
      title_sw: "Kuhifadhi",
      title_en: "Saving",
      keywords: ["save", "hifadhi", "bookmark", "penda"],
      answer_sw:
        "Unaweza kuhifadhi programme kutoka jedwali la matokeo (hifadhi kwenye kivinjari chako). Angalia Nyumbani kwa shughuli za hivi karibuni.",
      answer_en:
        "You can save programmes from the results table (stored in your browser). Check Home for recent activity.",
    },
    {
      id: "loan-priority",
      icon: "fa-scale-balanced",
      chip_sw: "Kwa nini mkopo wa chini?",
      chip_en: "Why low loan priority?",
      title_sw: "Kipaumbele cha mkopo HESLB",
      title_en: "HESLB loan priority",
      keywords: [
        "priority",
        "kipaumbele",
        "batch",
        "kataliwa",
        "rejected",
        "delay",
        "chelewa",
        "chanzo",
        "low",
        "priority",
      ],
      answer_sw:
        "HESLB haidhinishi kila maombi kwa wakati mmoja. Sababu za kuchelewa au kipaumbele cha chini:\n" +
        "• Nyaraka zisizo wazi, zilizokatwa, au PDF isiyosomeka\n" +
        "• Majina yasiyolingana (NIDA, RITA, NECTA, OLAS)\n" +
        "• Uwasilishaji wa marehe au dirisha limefungwa\n" +
        "• NIN isiyo sahihi (tarakimu 20)\n" +
        "• Uthibitisho wa kipato cha mzazi/mlezi haukamiliki\n" +
        "• Programu/chuo kisichostahili kwa mwongozo wa mwaka husika\n" +
        "• Batch One / Batch Two — makundi ya uchakataji (angalia OLAS)\n\n" +
        "Fungua Mkopo & HESLB → Mwongozo kwa FAQ na viungo rasmi. Thibitisha kila mwaka kwenye heslb.go.tz.",
      answer_en:
        "HESLB does not approve every application at once. Common reasons for delay or lower priority:\n" +
        "• Unclear documents (blurry PDF, cropped scan)\n" +
        "• Name mismatches across NIDA, RITA, NECTA, OLAS\n" +
        "• Late submission or closed window\n" +
        "• Invalid NIN (must be 20 digits)\n" +
        "• Incomplete guardian income verification\n" +
        "• Ineligible programme/institution for that year\n" +
        "• Batch One / Batch Two processing groups — check OLAS\n\n" +
        "Open Loan & HESLB → Guidance for FAQs and official links. Confirm annually on heslb.go.tz.",
    },
    {
      id: "universities-region",
      icon: "fa-map-location-dot",
      chip_sw: "Vyuo kwa mkoa",
      chip_en: "Universities by region",
      title_sw: "Orodha ya vyuo kwa mkoa",
      title_en: "Universities by region",
      keywords: ["mkoa", "region", "dar", "mwanza", "arusha", "dodoma", "mahali", "location"],
      answer_sw:
        "Fungua Vyuo & programme → chuja kwa mkoa (Dar es Salaam, Mwanza, Arusha, Dodoma, Mbeya, n.k.). " +
        "Hii ni orodha ya kuchunguza — si mapendekezo ya matokeo yako. " +
        "Kwa mapendekezo kulingana na alama: Matokeo → Pata mapendekezo (TCU Guidebook).",
      answer_en:
        "Open Universities & programmes → filter by region (Dar es Salaam, Mwanza, Arusha, Dodoma, Mbeya, etc.). " +
        "This is a browse list — not based on your grades. " +
        "For grade-based matches: Results → Get Recommendations (TCU guidebook).",
    },
    {
      id: "heslb-site",
      icon: "fa-globe",
      chip_sw: "Tovuti ya HESLB",
      chip_en: "HESLB website",
      title_sw: "Miongozo ya HESLB na OLAS",
      title_en: "HESLB guidelines and OLAS",
      keywords: ["heslb.go", "olas", "guideline", "miongozo", "website", "tovuti"],
      answer_sw:
        "Viungo rasmi: heslb.go.tz (miongozo, tangazo), olas.heslb.go.tz (maombi). " +
        "MWONGOZO SMART ina Mwongozo ndani ya programu (FAQ, checklist, hatua) — haibadili sera za HESLB. " +
        "Soma deadline na orodha ya vyuo vinavyostahili kila mwaka.",
      answer_en:
        "Official: heslb.go.tz (guidelines, notices), olas.heslb.go.tz (applications). " +
        "MWONGOZO SMART provides in-app Guidance (FAQ, checklist, steps) — it does not replace HESLB policy. " +
        "Read deadlines and eligible institutions each year.",
    },
    {
      id: "tcu-rules",
      icon: "fa-book",
      chip_sw: "Sheria za TCU",
      chip_en: "TCU rules",
      title_sw: "Vigezo vya TCU Guidebook",
      title_en: "TCU guidebook criteria",
      keywords: ["minimum", "point", "subject", "somo", "requirement", "vigezo", "eligible"],
      answer_sw:
        "Kila programme ina masharti: masomo (mf. PCM, HGK), alama za chini, combination, na wakati mwingine division (O-Level). " +
        "Mfumo unalinganisha matokeo yako na orodha ya TCU 2025/2026 kisha kukuonyesha zilizofaa na borderline.",
      answer_en:
        "Each programme has requirements: subjects, minimum points, combination, and sometimes division (O-Level). " +
        "The engine matches your results to the TCU 2025/2026 list and shows eligible and borderline options.",
    },
    {
      id: "parallel",
      icon: "fa-layer-group",
      chip_sw: "Parallel courses",
      chip_en: "Parallel courses",
      title_sw: "Kozi za parallel",
      title_en: "Parallel programmes",
      keywords: ["parallel", "self", "kulipa", "fee", "private"],
      answer_sw:
        "Parallel = njia ya kujiunga kwa kulipa ada wewe mwenyewe (mara nyingi chuo binafsi au nafasi ya ziada). " +
        "HESLB inaweza isifadhili kozi zote za parallel — soma mwongozo wa mwaka. Mapendekezo ya mfumo yanaonyesha eligibility ya kuingia, si ufadhili.",
      answer_en:
        "Parallel routes often mean self-sponsored entry (extra fee places). " +
        "HESLB may not fund all parallel routes — read the year's guideline. Recommendations show entry eligibility, not funding.",
    },
    {
      id: "language",
      chip_sw: "Lugha SW / EN",
      chip_en: "Language SW / EN",
      title_sw: "Lugha",
      title_en: "Language",
      keywords: ["lugha", "language", "english", "kiswahili", "sw", "en"],
      answer_sw:
        "Badilisha SW / EN juu ya ukurasa. SAM hujibu kwa lugha uliyochagua.",
      answer_en:
        "Switch SW / EN at the top. SAM replies in your selected language.",
    },
    {
      id: "privacy",
      chip_sw: "Faragha ya data",
      chip_en: "Data privacy",
      title_sw: "Faragha",
      title_en: "Privacy",
      keywords: ["faragha", "privacy", "data", "salama"],
      answer_sw:
        "Matokeo unayoweka hutumika kwa mapendekezo na cache ya lookup kwenye seva yako/mahali pa kutekeleza. Usishiriki nambari ya mtihani na watu usiowaamini.",
      answer_en:
        "Grades you enter are used for recommendations and local lookup cache on your deployment. Do not share index numbers with untrusted parties.",
    },
  ];

  var INTENT_LABELS_SW = {
    "results-how": "kupata matokeo yako",
    start: "jinsi ya kuanza",
    necta: "kupakia matokeo kutoka NECTA",
    recommend: "mapendekezo ya programme",
    heslb: "mkopo wa HESLB",
    tcu: "Mwongozo wa TCU",
  };

  var INTENT_LABELS_EN = {
    "results-how": "getting your results",
    start: "getting started",
    necta: "loading NECTA results",
    recommend: "programme recommendations",
    heslb: "HESLB loan",
    tcu: "TCU guidebook",
  };

  var GREETINGS = [
    {
      test: function (t) {
        return /^(hujambo|habari|mambo|salama|shikamoo|jambo|niaje|sasa|uko je|habari yako)/i.test(t);
      },
      sw: "Hujambo! Mimi ni SAM — niko salama na tayari kukusaidia kuhusu NECTA, TCU, mapendekezo, vyuo, na HESLB. Una swali gani?",
      en: "Hello! I'm SAM — I'm here and ready to help with NECTA, TCU, recommendations, universities, and HESLB. What would you like to know?",
    },
    {
      test: function (t) {
        return /^(hi|hello|hey|good morning|good afternoon|good evening|how are you|how r u)/i.test(t);
      },
      sw: "Hello! I'm SAM — niko tayari (I'm ready). How can I help you with university admission in Tanzania today?",
      en: "Hi! I'm SAM — doing well and ready to help. Ask me about NECTA, TCU, programmes, or HESLB loans.",
    },
    {
      test: function (t) {
        return /(habari yako|how are you|hali gani|unaendeleaje|uko poa)/i.test(t);
      },
      sw: "Nzuri, asante! Mimi ni msaidizi wa kompyuta — sina hisia kama mtu, lakini mfumo unafanya kazi vizuri. Nikusaidieje kuhusu maombi ya chuo?",
      en: "I'm doing well, thanks! I'm a guided assistant — the system is running fine. How can I help with your admission steps?",
    },
    {
      test: function (t) {
        return /^(asante|thanks|thank you|nashukuru)/i.test(t);
      },
      sw: "Karibu sana! Ukiwa na swali lingine kuhusu matokeo, TCU, au mkopo, andika tu.",
      en: "You're welcome! Ask anytime about results, TCU, or loans.",
    },
    {
      test: function (t) {
        return /^(kwaheri|bye|goodbye|baadaye|see you)/i.test(t);
      },
      sw: "Kwaheri! Kila la heri na maombi yako ya elimu ya juu.",
      en: "Goodbye! Best of luck with your higher education applications.",
    },
  ];

  function lang() {
    return document.body && document.body.getAttribute("data-ui-lang") === "en" ? "en" : "sw";
  }

  function t(sw, en) {
    return lang() === "en" ? en : sw;
  }

  function escapeHtml(s) {
    return String(s || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function sanitizeText(text) {
    return String(text || "")
      .replace(/\*\*([^*]*)\*\*/g, "$1")
      .replace(/\*([^*]*)\*/g, "$1")
      .replace(/`([^`]*)`/g, "$1")
      .replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}\u{1F600}-\u{1F64F}]/gu, "")
      .replace(/^[#]+\s*/gm, "")
      .replace(/[ \t]+\n/g, "\n")
      .replace(/\n{3,}/g, "\n\n")
      .trim();
  }

  function formatAnswer(text) {
    var plain = sanitizeText(text);
    return escapeHtml(plain).replace(/\n/g, "<br />");
  }

  function packTopic(topic) {
    var answer = lang() === "en" ? topic.answer_en : topic.answer_sw;
    return {
      id: topic.id,
      title: lang() === "en" ? topic.title_en : topic.title_sw,
      chip: lang() === "en" ? topic.chip_en : topic.chip_sw,
      answer: sanitizeText(answer),
      keywords: topic.keywords || [],
    };
  }

  function matchGreeting(text) {
    var trimmed = String(text || "").trim().toLowerCase();
    if (!trimmed) return null;
    for (var i = 0; i < GREETINGS.length; i++) {
      if (GREETINGS[i].test(trimmed)) {
        return lang() === "en" ? GREETINGS[i].en : GREETINGS[i].sw;
      }
    }
    return null;
  }

  function detectPriorityTopic(lower) {
    if (
      /result|matokeo|alama|marks|grades/i.test(lower) &&
      /how|what|nini|get|pata|weka|ingiza|fetch|pakua|obtain|view|see|ninapataje|ninaweza/i.test(lower)
    ) {
      return TOPICS.filter(function (t) {
        return t.id === "results-how";
      })[0];
    }
    return null;
  }

  function scoreTopic(text, topic) {
    var lower = String(text || "").toLowerCase();
    var score = 0;
    (topic.keywords || []).forEach(function (kw) {
      if (kw.length < 4) return;
      if (lower.indexOf(kw) !== -1) score += 2;
    });
    var hay = (
      topic.title_sw +
      " " +
      topic.title_en +
      " " +
      (topic.chip_sw || "") +
      " " +
      (topic.chip_en || "")
    ).toLowerCase();
    if (hay.indexOf(lower) !== -1) score += 3;
    return score;
  }

  function matchTopic(text, minScore) {
    var threshold = typeof minScore === "number" ? minScore : 1;
    var lower = String(text || "").toLowerCase();
    var priority = detectPriorityTopic(lower);
    if (priority) return priority;
    var best = null;
    var bestScore = 0;
    TOPICS.forEach(function (topic) {
      var score = scoreTopic(lower, topic);
      if (score > bestScore) {
        bestScore = score;
        best = topic;
      }
    });
    return bestScore >= threshold ? best : null;
  }

  var RULE_KEYWORDS =
    "necta tetea csee acsee cno index combination pcm pcb hgk points division tcu guidebook recommend eligibility heslb olas batch nin nida rita parallel capacity muundo format s0140 alama programme program chuo vyuo certificate diploma bachelor form 4 form 6 o-level a-level kipaumbele priority";

  function isRuleBasedQuery(text) {
    var lower = String(text || "").toLowerCase();
    if (!lower.trim()) return false;
    var tokens = RULE_KEYWORDS.split(/\s+/);
    var hits = 0;
    tokens.forEach(function (tok) {
      if (tok && lower.indexOf(tok) !== -1) hits += 1;
    });
    if (hits >= 2) return true;
    if (/\bs\d{3,5}[\/-]\d{2,5}/i.test(text)) return true;
    if (/result|matokeo/.test(lower) && /how|get|pata|weka|ingiza/i.test(lower)) return true;
    if (/(how does (the )?app|mfumo unafanyaje|what is mwongozo|about this app)/i.test(lower)) return true;
    return matchTopic(text, 3) !== null;
  }

  function isCasualConversation(text) {
    var trimmed = String(text || "").trim();
    if (!trimmed) return false;
    if (matchGreeting(trimmed)) return true;
    if (isRuleBasedQuery(trimmed)) return false;
    if (/^(asante|thanks|thank you|nashukuru|sawa|okay|ok|poa|nzuri|good|great|cool)$/i.test(trimmed)) {
      return true;
    }
    if (trimmed.length <= 48 && !/\d{4}/.test(trimmed)) {
      return true;
    }
    return false;
  }

  function resolveRoute(text, opts) {
    opts = opts || {};
    if (opts.forceTopic) return "rules";
    var trimmed = String(text || "").trim();
    if (matchGreeting(trimmed)) return "casual";
    if (isRuleBasedQuery(trimmed)) return "rules";
    if (isCasualConversation(trimmed)) return "casual";
    if (matchTopic(trimmed, 2)) return "rules";
    if (aiEnabled !== false) return "ai";
    return "rules";
  }

  function composeReply(text, opts) {
    opts = opts || {};
    var greeting = matchGreeting(text);
    if (greeting) {
      return { html: formatAnswer(greeting), plain: greeting, kind: "greeting" };
    }
    var topic = opts.forceTopic || matchTopic(text);
    if (topic) {
      var p = packTopic(topic);
      return { html: formatAnswer(p.answer), plain: p.answer, kind: "topic", topicId: topic.id };
    }
    var lower = String(text || "").toLowerCase();
    if (
      lower.indexOf("mfumo") !== -1 ||
      lower.indexOf("system") !== -1 ||
      lower.indexOf("backend") !== -1 ||
      lower.indexOf("api") !== -1
    ) {
      var human = humanSystemReply();
      return { html: formatAnswer(human), plain: human, kind: "context" };
    }
    var fallback = t(
      "Samahani, sijaelewa kabisa. Chagua swali hapa chini, au jaribu maneno: NECTA, TCU, combination, HESLB, vyuo. Unaweza pia kuandika hujambo.",
      "I did not quite catch that. Tap a quick question below, or try: NECTA, TCU, combination, HESLB, universities. You can also say hello."
    );
    return { html: formatAnswer(fallback), plain: fallback, kind: "fallback" };
  }

  function humanSystemReply() {
    return t(
      "MWONGOZO SMART ni mwongozo wa kujiunga vyuo nchini Tanzania — si tovuti rasmi ya TCU, NECTA, au HESLB.\n\n" +
        "Unaweza kufanya hivi hapa:\n" +
        "• Matokeo — pakua kutoka NECTA au jaza alama, kisha pata mapendekezo kulingana na Mwongozo wa TCU\n" +
        "• Vyuo & programme — chunguza orodha kwa mkoa na aina ya chuo\n" +
        "• Mkopo & HESLB — soma miongozo, FAQ, na viungo rasmi (OLAS ni demo hapa)\n\n" +
        "Nina data ya takriban 558 programme na 65 vyuo (TCU 2025/2026). Mapendekezo ni mwongozo wa eligibility — si uhakiko wa kuchaguliwa.",
      "MWONGOZO SMART is a Tanzania university admission guide — not the official TCU, NECTA, or HESLB website.\n\n" +
        "Here's what you can do here:\n" +
        "• Results — fetch from NECTA or enter grades, then get TCU guidebook matches\n" +
        "• Universities & programmes — browse by region and institution type\n" +
        "• Loan & HESLB — read guidance, FAQs, and official links (OLAS tracking here is demo)\n\n" +
        "I draw on about 558 programmes and 65 institutions (TCU 2025/2026). Recommendations are eligibility guidance — not a guarantee of admission."
    );
  }

  function summarizeIntent(text) {
    var trimmed = String(text || "").trim();
    if (!trimmed) return t("swali lako", "your question");
    var topic = matchTopic(trimmed);
    if (topic) {
      var labels = lang() === "en" ? INTENT_LABELS_EN : INTENT_LABELS_SW;
      if (labels[topic.id]) return labels[topic.id];
      return packTopic(topic).title;
    }
    var greeting = matchGreeting(trimmed);
    if (greeting) return t("salamu / mazungumzo", "a greeting");
    var lower = trimmed.toLowerCase();
    if (/mfumo|system|backend|api|app/.test(lower)) {
      return t("jinsi mfumo unavyofanya kazi", "how the app works");
    }
    if (/necta|matokeo|csee|acsee|tetea/.test(lower)) {
      return t("matokeo ya mitihani (NECTA)", "exam results (NECTA)");
    }
    if (/tcu|guidebook|mapendekezo|recommend/.test(lower)) {
      return t("mapendekezo / TCU Guidebook", "recommendations / TCU guidebook");
    }
    if (/heslb|mkopo|olas|loan/.test(lower)) {
      return t("mkopo wa HESLB", "HESLB loan");
    }
    if (/chuo|vyuo|university|programme/.test(lower)) {
      return t("vyuo na programme", "universities and programmes");
    }
    if (trimmed.length > 64) return trimmed.slice(0, 62) + "…";
    return trimmed;
  }

  function typingDelayMs(text) {
    var len = String(text || "").length;
    return Math.min(2200, Math.max(520, 380 + len * 5));
  }

  var aiEnabled = null;
  var chatHistory = [];

  function checkAiStatus() {
    return fetch("/assistant/status")
      .then(function (res) {
        return res.json();
      })
      .then(function (data) {
        aiEnabled = !!(data && data.ai_enabled);
        return data;
      })
      .catch(function () {
        aiEnabled = false;
        return null;
      });
  }

  function fetchSamReply(text) {
    if (aiEnabled === false) return Promise.resolve(null);
    return fetch("/assistant/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: text,
        language: lang(),
        history: chatHistory.slice(-8),
      }),
    })
      .then(function (res) {
        if (!res.ok) return null;
        return res.json();
      })
      .then(function (data) {
        if (!data || !data.reply) return null;
        var clean = sanitizeText(data.reply);
        chatHistory.push({ role: "user", content: text });
        chatHistory.push({ role: "assistant", content: clean });
        if (chatHistory.length > 12) chatHistory = chatHistory.slice(-12);
        return {
          html: formatAnswer(clean),
          plain: clean,
          source: data.source || "ai",
        };
      })
      .catch(function () {
        return null;
      });
  }

  var DOCK_FEATURED_IDS = ["results-how", "start", "necta", "recommend", "heslb"];

  function createMessenger(logEl, typingEl, scrollEl) {
    if (!logEl) {
      return {
        pushUser: function () {},
        showTyping: function () {},
        hideTyping: function () {},
        reply: function () {},
      };
    }

    var scrollTarget = scrollEl || logEl;
    var typingTimer = null;
    var typingPhaseTimer = null;

    function scroll() {
      if (!scrollTarget) return;
      scrollTarget.scrollTop = scrollTarget.scrollHeight;
    }

    function clearTypingTimers() {
      if (typingTimer) {
        clearTimeout(typingTimer);
        typingTimer = null;
      }
      if (typingPhaseTimer) {
        clearInterval(typingPhaseTimer);
        typingPhaseTimer = null;
      }
    }

    function setTypingLabel(text) {
      if (!typingEl) return;
      var label = typingEl.querySelector(".sam-typing__label");
      if (label) label.textContent = text;
    }

    function showTyping(mode) {
      if (!typingEl) return;
      typingEl.hidden = false;
      typingEl.classList.toggle("sam-typing-row--think", mode === "think");
      typingEl.classList.toggle("sam-typing-row--write", mode === "write");
      scroll();
    }

    function hideTyping() {
      clearTypingTimers();
      if (!typingEl) return;
      typingEl.hidden = true;
      typingEl.classList.remove("sam-typing-row--think", "sam-typing-row--write");
    }

    function runTypingPhases(phases, onComplete) {
      var index = 0;
      showTyping("think");
      setTypingLabel(phases[0] || t("SAM anaandika…", "SAM is typing…"));
      typingPhaseTimer = setInterval(function () {
        index += 1;
        if (index >= phases.length) {
          clearInterval(typingPhaseTimer);
          typingPhaseTimer = null;
          showTyping("write");
          setTypingLabel(t("SAM anaandika…", "SAM is typing…"));
          if (typeof onComplete === "function") onComplete();
          return;
        }
        setTypingLabel(phases[index]);
      }, 680);
    }

    function pushUser(text) {
      var wrap = document.createElement("div");
      wrap.className = "sam-msg sam-msg--user";
      wrap.innerHTML =
        '<div class="sam-msg__bubble">' +
        escapeHtml(text) +
        '</div><span class="sam-msg__meta">' +
        escapeHtml(t("Wewe", "You")) +
        " · " +
        escapeHtml(new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })) +
        "</span>";
      logEl.appendChild(wrap);
      scroll();
    }

    function pushBotHtml(html, metaExtra) {
      hideTyping();
      var wrap = document.createElement("div");
      wrap.className = "sam-msg sam-msg--bot";
      wrap.innerHTML =
        '<div class="sam-msg__bubble">' +
        html +
        '</div><span class="sam-msg__meta">SAM · ' +
        escapeHtml(t("mwongozo", "guide")) +
        (metaExtra ? " · " + escapeHtml(metaExtra) : "") +
        "</span>";
      logEl.appendChild(wrap);
      scroll();
      return wrap;
    }

    function pushBotTypewriter(plain, html, metaExtra, done) {
      hideTyping();
      var wrap = document.createElement("div");
      wrap.className = "sam-msg sam-msg--bot sam-msg--streaming";
      var bubble = document.createElement("div");
      bubble.className = "sam-msg__bubble";
      bubble.setAttribute("aria-busy", "true");
      var meta = document.createElement("span");
      meta.className = "sam-msg__meta";
      meta.textContent = "SAM · " + t("anaandika", "typing") + "…";
      wrap.appendChild(bubble);
      wrap.appendChild(meta);
      logEl.appendChild(wrap);
      scroll();

      var pos = 0;
      var step = plain.length > 400 ? 4 : plain.length > 180 ? 3 : 2;
      var tick = setInterval(function () {
        pos = Math.min(plain.length, pos + step);
        bubble.textContent = plain.slice(0, pos);
        scroll();
        if (pos >= plain.length) {
          clearInterval(tick);
          bubble.innerHTML = html;
          bubble.removeAttribute("aria-busy");
          wrap.classList.remove("sam-msg--streaming");
          meta.textContent =
            "SAM · " + t("mwongozo", "guide") + (metaExtra ? " · " + metaExtra : "");
          scroll();
          if (typeof done === "function") done();
        }
      }, 22);
    }

    function deliverReply(plain, html, metaExtra, done) {
      showTyping("write");
      setTypingLabel(t("SAM anaandika…", "SAM is typing…"));
      typingTimer = setTimeout(function () {
        pushBotTypewriter(plain, html, metaExtra, function () {
          if (typeof done === "function") done();
        });
      }, 380);
    }

    function converse(text, opts, done) {
      opts = opts || {};
      var trimmed = String(text || "").trim();
      if (!trimmed) return;

      pushUser(trimmed);
      var isGreeting = !opts.forceTopic && matchGreeting(trimmed);

      var phases = isGreeting
        ? [t("Inakupakia salamu…", "Preparing a greeting…")]
        : [
            t("Inasoma swali lako…", "Reading your question…"),
            t("Inafikiria jibu bora…", "Thinking of the best answer…"),
          ];

      var route = resolveRoute(trimmed, opts);

      runTypingPhases(phases, function () {
        function finishComposed(composed, meta) {
          deliverReply(composed.plain, composed.html, meta, function () {
            if (typeof done === "function") done(composed);
          });
        }

        if (route === "rules") {
          var composed = composeReply(trimmed, opts);
          finishComposed(composed, t("mwongozo wa mfumo", "system guide"));
          return;
        }

        if (route === "casual" || route === "ai") {
          fetchSamReply(trimmed).then(function (aiResult) {
            if (aiResult && aiResult.html) {
              deliverReply(
                aiResult.plain,
                aiResult.html,
                t("Gemini", "Gemini"),
                function () {
                  if (typeof done === "function") done({ kind: "ai", source: aiResult.source });
                }
              );
              return;
            }
            var fallback = composeReply(trimmed, opts);
            finishComposed(fallback, t("ndani ya programu", "in-app"));
          });
          return;
        }

        var offline = composeReply(trimmed, opts);
        finishComposed(offline, t("ndani ya programu", "in-app"));
      });
    }

    function reply(text, opts, done) {
      converse(text, opts, done);
    }

    function replyFromTopicId(topicId, done) {
      var topic = TOPICS.filter(function (x) {
        return x.id === topicId;
      })[0];
      if (!topic) return;
      var p = packTopic(topic);
      pushUser(p.chip || p.title);
      var phases = [
        t("Inatafuta mada iliyochaguliwa…", "Loading the selected topic…"),
        t("Inaandaa jibu…", "Preparing the answer…"),
      ];
      runTypingPhases(phases, function () {
        typingTimer = setTimeout(function () {
          pushBotTypewriter(p.answer, formatAnswer(p.answer), t("mada", "topic"), function () {
            if (typeof done === "function") done({ kind: "topic", topicId: topicId });
          });
        }, 280);
      });
    }

    return {
      pushUser: pushUser,
      showTyping: showTyping,
      hideTyping: hideTyping,
      pushBotHtml: pushBotHtml,
      pushBotTypewriter: pushBotTypewriter,
      reply: reply,
      replyFromTopicId: replyFromTopicId,
      scroll: scroll,
    };
  }

  function shortLabel(topic) {
    var p = packTopic(topic);
    var chip = p.chip || p.title;
    if (chip.length > 28) return chip.slice(0, 26) + "…";
    return chip;
  }

  function renderChips(container, onPick) {
    if (!container) return;
    container.innerHTML = "";
    var strip = document.createElement("div");
    strip.className = "sam-quick__strip";
    TOPICS.slice(0, 8).forEach(function (topic) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "sam-chip";
      btn.textContent = shortLabel(topic);
      btn.addEventListener("click", function () {
        if (typeof onPick === "function") onPick(topic.id, shortLabel(topic));
      });
      strip.appendChild(btn);
    });
    container.appendChild(strip);
  }

  function renderDockQuick(container, onPick) {
    if (!container) return;
    container.innerHTML = "";

    var strip = document.createElement("div");
    strip.className = "sam-quick__strip";
    strip.setAttribute("role", "group");
    strip.setAttribute("aria-label", t("Maswali ya haraka", "Quick questions"));

    DOCK_FEATURED_IDS.forEach(function (id) {
      var topic = TOPICS.filter(function (x) {
        return x.id === id;
      })[0];
      if (!topic) return;
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "sam-quick__btn";
      btn.textContent = shortLabel(topic);
      btn.addEventListener("click", function () {
        if (typeof onPick === "function") onPick(topic.id);
      });
      strip.appendChild(btn);
    });

    var moreBtn = document.createElement("button");
    moreBtn.type = "button";
    moreBtn.className = "sam-quick__btn sam-quick__btn--more";
    moreBtn.textContent = t("Zaidi", "More");
    moreBtn.setAttribute("aria-expanded", "false");

    var morePanel = document.createElement("div");
    morePanel.className = "sam-quick__more";

    TOPICS.forEach(function (topic) {
      if (DOCK_FEATURED_IDS.indexOf(topic.id) !== -1) return;
      var link = document.createElement("button");
      link.type = "button";
      link.className = "sam-quick__link";
      link.textContent = shortLabel(topic);
      link.addEventListener("click", function () {
        morePanel.classList.remove("is-open");
        moreBtn.classList.remove("is-open");
        moreBtn.setAttribute("aria-expanded", "false");
        if (typeof onPick === "function") onPick(topic.id);
      });
      morePanel.appendChild(link);
    });

    moreBtn.addEventListener("click", function () {
      var open = !morePanel.classList.contains("is-open");
      morePanel.classList.toggle("is-open", open);
      moreBtn.classList.toggle("is-open", open);
      moreBtn.setAttribute("aria-expanded", open ? "true" : "false");
    });

    container.appendChild(strip);
    container.appendChild(moreBtn);
    container.appendChild(morePanel);
  }

  function entryStartersHtml() {
    var starters = [
      { id: "greeting", label: t("Hujambo", "Hello"), text: t("Hujambo", "Hello") },
      {
        id: "results-how",
        label: t("Ninapataje matokeo?", "How do I get results?"),
        topicId: "results-how",
      },
      { id: "start", label: t("Jinsi ya kuanza", "How to start"), topicId: "start" },
      { id: "necta", label: t("Pakua NECTA", "Fetch NECTA"), topicId: "necta" },
      { id: "heslb", label: t("Mkopo HESLB", "HESLB loan"), topicId: "heslb" },
    ];
    var btns = starters
      .map(function (s) {
        if (s.topicId) {
          return (
            '<button type="button" class="sam-entry__btn" data-sam-entry-topic="' +
            escapeHtml(s.topicId) +
            '">' +
            escapeHtml(s.label) +
            "</button>"
          );
        }
        return (
          '<button type="button" class="sam-entry__btn" data-sam-entry-text="' +
          escapeHtml(s.text) +
          '">' +
          escapeHtml(s.label) +
          "</button>"
        );
      })
      .join("");
    return (
      '<div class="sam-entry-card">' +
      "<strong>" +
      escapeHtml(t("Anza hapa", "Start here")) +
      "</strong>" +
      "<p class=\"sam-entry-card__lead\">" +
      escapeHtml(
        t(
          "Chagua moja au andika swali lako hapa chini.",
          "Pick one below or type your question."
        )
      ) +
      "</p>" +
      '<div class="sam-entry-card__actions">' +
      btns +
      "</div></div>"
    );
  }

  function welcomeHtml() {
    var aiNote =
      aiEnabled === true
        ? t("Nimeunganishwa na mwongozo wa TCU, HESLB, na FAQ.", "I'm connected to TCU, HESLB, and in-app FAQs.")
        : t("Ninajibu kwa mada zilizowekwa ndani ya programu.", "I'll use built-in topics and guidance.");
    return (
      formatAnswer(
        t(
          "Hujambo! Mimi ni SAM (Smart Admission Mate) — rafiki yako wa mwongozo wa kujiunga vyuo Tanzania.",
          "Hello! I'm SAM (Smart Admission Mate) — your guide for Tanzania university admission."
        )
      ) +
      '<p class="sam-welcome-note">' +
      escapeHtml(aiNote) +
      "</p>" +
      entryStartersHtml()
    );
  }

  function wireEntryStarters(logEl, messenger) {
    if (!logEl) return;
    logEl.querySelectorAll("[data-sam-entry-topic]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        messenger.replyFromTopicId(btn.getAttribute("data-sam-entry-topic"));
      });
    });
    logEl.querySelectorAll("[data-sam-entry-text]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        messenger.reply(btn.getAttribute("data-sam-entry-text"));
      });
    });
  }

  function pushWelcome(messenger, log) {
    messenger.pushBotHtml(welcomeHtml());
    wireEntryStarters(log, messenger);
  }

  function initDock(options) {
    options = options || {};
    var fab = document.getElementById(options.fabId || "fabChat");
    var dock = document.getElementById(options.dockId || "chatDock");
    var closeBtn = document.getElementById(options.closeId || "chatDockClose");
    var sendBtn = document.getElementById(options.sendId || "chatDockSend");
    var input = document.getElementById(options.inputId || "chatDockInput");
    var log = document.getElementById(options.logId || "chatDockMessages");
    var quick = document.getElementById(options.quickId || "chatDockQuick");
    var typing = document.getElementById(options.typingId || "chatDockTyping");
    var body = dock.querySelector(".chat-dock__body");
    if (!fab || !dock) return null;

    var messenger = createMessenger(log, typing, body);
    var introKey = "mwongozo-sam-dock-v4";

    function onQuickPick(topicId) {
      messenger.replyFromTopicId(topicId);
      if (input) input.focus();
    }

    renderDockQuick(quick, onQuickPick);
    checkAiStatus().then(function () {
      if (log && !log.querySelector(".sam-msg, .sam-entry-card")) {
        pushWelcome(messenger, log);
      }
    });

    function openDock() {
      dock.classList.add("is-open");
      dock.setAttribute("aria-hidden", "false");
      fab.setAttribute("aria-expanded", "true");
      var empty = log && !log.querySelector(".sam-msg");
      if (!sessionStorage.getItem(introKey) || empty) {
        sessionStorage.setItem(introKey, "1");
        if (empty) pushWelcome(messenger, log);
      }
      if (input) input.focus();
    }

    function closeDock() {
      dock.classList.remove("is-open");
      dock.setAttribute("aria-hidden", "true");
      fab.setAttribute("aria-expanded", "false");
    }

    fab.addEventListener("click", function () {
      if (dock.classList.contains("is-open")) closeDock();
      else openDock();
    });
    if (closeBtn) closeBtn.addEventListener("click", closeDock);
    dock.querySelectorAll("[data-chat-close]").forEach(function (el) {
      el.addEventListener("click", closeDock);
    });

    function send() {
      if (!input) return;
      var text = input.value.trim();
      if (!text) return;
      input.value = "";
      messenger.reply(text);
    }

    if (sendBtn) sendBtn.addEventListener("click", send);
    if (input) {
      input.addEventListener("keydown", function (e) {
        if (e.key === "Enter" && !e.shiftKey) {
          e.preventDefault();
          send();
        }
      });
    }

    return { messenger: messenger, open: openDock, close: closeDock };
  }

  global.SamChat = {
    SYSTEM_CONTEXT: SYSTEM_CONTEXT,
    TOPICS: TOPICS,
    lang: lang,
    t: t,
    formatAnswer: formatAnswer,
    packTopic: packTopic,
    composeReply: composeReply,
    fetchSamReply: fetchSamReply,
    checkAiStatus: checkAiStatus,
    matchTopic: matchTopic,
    createMessenger: createMessenger,
    renderChips: renderChips,
    renderDockQuick: renderDockQuick,
    welcomeHtml: welcomeHtml,
    humanSystemReply: humanSystemReply,
    summarizeIntent: summarizeIntent,
    pushWelcome: pushWelcome,
    wireEntryStarters: wireEntryStarters,
    initDock: initDock,
    sanitizeText: sanitizeText,
    resolveRoute: resolveRoute,
    onUiLangChange: function () {
      chatHistory = [];
    },
    getQuickQuestions: function () {
      return TOPICS.map(function (topic) {
        return packTopic(topic);
      });
    },
  };
})(typeof window !== "undefined" ? window : globalThis);
