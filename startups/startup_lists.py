"""Two startup lists for the job search (built 2026-11-10).

GROWTH = 50 fastest-growing startups/scale-ups in NL / DK / SE / IE (not already in Visa_Sponsor_Companies_200.xlsx).
FUNDED = 50 smaller startups that raised pre-seed..Series B between Aug and Nov 2026.
Fields: country, company, city, sector, evidence, source, domain (for careers lookup)
"""
D_NL = "https://www.deloitte.com/nl/en/services/deloitte-private/perspectives/2026-technology-fast-50-winners.html"
LB_SE = "https://www.landbase.com/blog/stockholm-ai-startups-hiring-fastest"
SEED_DK = "https://seedtable.com/best-denmark-startups (Seedtable ranking: funding, round recency, momentum)"
D_IE = "https://www.deloitte.com/ie/en/about/press-room/fast-50-2025-winners-announcement.html"
KN = "Background knowledge (pre-2026 high-growth scale-up); not from a 2026 ranking - verify current status"

GROWTH = [
    # Netherlands
    ("NL", "Intelic", "Amsterdam", "Defence tech / autonomy software", "Deloitte Technology Fast 50 NL 2026 - #1", D_NL, "intelic.ai"),
    ("NL", "Sweav", "Amsterdam", "Marketplace for independent strategy & M&A professionals", "Deloitte Technology Fast 50 NL 2026 - #2", D_NL, "sweav.com"),
    ("NL", "Aquablu", "Amsterdam", "Smart hydration / beverage platform", "Deloitte Technology Fast 50 NL 2026 - #3", D_NL, "aquablu.com"),
    ("NL", "Fairphone", "Amsterdam", "Sustainable consumer electronics", "Deloitte Fast 50 NL 2026 - Sustainability Pioneer award", D_NL, "fairphone.com"),
    ("NL", "Selection Lab", "Amsterdam", "HR tech / AI candidate assessment", "Deloitte Fast 50 NL 2026 - Diverse & Inclusive Leadership award", D_NL, "selectionlab.nl"),
    ("NL", "LeydenJar", "Eindhoven", "Battery tech (silicon anodes)", "Deloitte Fast 50 NL 2026 - Deep Tech section", D_NL, "leyden-jar.com"),
    ("NL", "QuantWare", "Delft", "Quantum hardware", "Deloitte Fast 50 NL 2026 - recognised", "https://quantumzeitgeist.com/dutch-technology-companies-win-deloittes-fast-50-awards-with-quantware-and-qblox-recognized/", "quantware.com"),
    ("NL", "Qblox", "Delft", "Quantum control electronics", "Deloitte Fast 50 NL 2026 - recognised", "https://quantumzeitgeist.com/dutch-technology-companies-win-deloittes-fast-50-awards-with-quantware-and-qblox-recognized/", "qblox.com"),
    ("NL", "DataSnipper", "Amsterdam", "Audit & finance automation (B2B SaaS)", "Deloitte Technology Fast 50 NL 2024 winner", "https://www.accountancyvanmorgen.nl/2024/11/08/datasnipper-wint-jubileumeditie-deloitte-technology-fast-50-2024/", "datasnipper.com"),
    ("NL", "Axelera AI", "Eindhoven", "AI inference chips", KN, "https://en.wikipedia.org/wiki/Axelera_AI", "axelera.ai"),
    ("NL", "Mews", "Amsterdam", "Hospitality SaaS / payments", KN, "", "mews.com"),
    ("NL", "Framer", "Amsterdam", "Website builder (SaaS)", KN, "", "framer.com"),
    ("NL", "Tiqets", "Amsterdam", "Travel / ticketing marketplace", KN, "", "tiqets.com"),
    # Sweden
    ("SE", "Lovable", "Stockholm", "AI app builder", "+228% headcount (12 mo); $400M round Aug 2026", LB_SE, "lovable.dev"),
    ("SE", "Endra", "Stockholm", "AI for MEP building design", "+567% headcount (12 mo); $50M Series A Jun 2026", LB_SE, "endra.ai"),
    ("SE", "Encube", "Stockholm", "AI for hardware design cost", "+75% headcount (12 mo); $23M Oct 2025", LB_SE, "encube.ai"),
    ("SE", "Rerun", "Stockholm", "Data layer for physical AI / robotics", "+39% headcount (12 mo); $17M seed", LB_SE, "rerun.io"),
    ("SE", "Atlar", "Stockholm", "Treasury management (fintech)", "+28% headcount (12 mo)", LB_SE, "atlar.com"),
    ("SE", "Validio", "Stockholm", "Data quality / observability", "+20% headcount (12 mo); $30M Series A Mar 2026", LB_SE, "validio.io"),
    ("SE", "Intric", "Stockholm", "Sovereign AI for public sector", "+147% headcount (12 mo)", LB_SE, "intric.ai"),
    ("SE", "Aloi", "Stockholm", "Legal knowledge AI", "+23% headcount (12 mo); EUR 6.1M Aug 2026", LB_SE, "aloi.ai"),
    ("SE", "QA.tech", "Stockholm", "AI agents for software testing", "+24% headcount (12 mo)", LB_SE, "qa.tech"),
    ("SE", "Tandem Health", "Stockholm", "AI medical scribe", "$100M round reported 2026 (ArcticStartup)", "https://arcticstartup.com/tag/sweden/", "tandemhealth.ai"),
    ("SE", "Quartr", "Stockholm", "Investor-research platform", "$18M round reported 2026 (ArcticStartup)", "https://arcticstartup.com/tag/sweden/", "quartr.com"),
    ("SE", "Neko Health", "Stockholm", "Preventive health body scans", KN, "", "nekohealth.com"),
    ("SE", "Stegra", "Stockholm", "Green steel", "Top-scored on Seedtable Stockholm list", "https://seedtable.com/companies/city/stockholm", "stegra.com"),
    # Denmark
    ("DK", "Hemab Therapeutics", "Copenhagen", "Biotech (bleeding disorders)", "Top of Seedtable Denmark ranking", SEED_DK, "hemab.com"),
    ("DK", "Dreamdata", "Copenhagen", "B2B revenue attribution SaaS", "Top of Seedtable Copenhagen ranking", SEED_DK, "dreamdata.io"),
    ("DK", "Formalize", "Copenhagen", "Compliance / GRC SaaS", "Top of Seedtable Copenhagen ranking", SEED_DK, "formalize.com"),
    ("DK", "Bactolife", "Copenhagen", "Biotech (gut health)", "Top of Seedtable Copenhagen ranking", SEED_DK, "bactolife.com"),
    ("DK", "SNIPR Biome", "Copenhagen", "Biotech (CRISPR microbiome)", "Top of Seedtable Copenhagen ranking", SEED_DK, "sniprbiome.com"),
    ("DK", "Corti", "Copenhagen", "Healthcare AI", KN, "", "corti.ai"),
    ("DK", "Monta", "Copenhagen", "EV-charging software", KN, "", "monta.com"),
    ("DK", "Veo Technologies", "Copenhagen", "AI sports cameras", KN, "", "veo.co"),
    ("DK", "Leapwork", "Copenhagen", "Test-automation SaaS", KN, "", "leapwork.com"),
    ("DK", "Factbird", "Copenhagen", "Manufacturing analytics SaaS", KN, "", "factbird.com"),
    ("DK", "Copenhagen Atomics", "Copenhagen", "Molten-salt reactors (energy)", KN, "", "copenhagenatomics.com"),
    ("DK", "Pandektes", "Copenhagen", "Legal research AI", "EUR 13.5M Series A Oct 2026 after EUR 2.9M seed Feb 2025", "https://thenextweb.com/news/pandektes-13-5m-series-a-legal-research", "pandektes.com"),
    # Ireland
    ("IE", "Mail Metrics", "Dublin", "Email analytics / marketing tech", "Deloitte Technology Fast 50 Ireland 2025 - #2", D_IE, "mailmetrics.com"),
    ("IE", "Klearcom", "Dublin", "Contact-centre / IVR testing", "Deloitte Technology Fast 50 Ireland 2025 - #3", D_IE, "klearcom.com"),
    ("IE", "Altra", "Dublin", "Payments / fintech", "Deloitte Technology Fast 50 Ireland 2025 - #5", D_IE, "altra.ie"),
    ("IE", "AccountsIQ", "Dublin", "Cloud accounting SaaS", "FT1000 Europe 2026 - #477 (8th Irish company)", "https://www.accountsiq.com/blog/accountsiq-named-477th-in-the-fts-1000-fastest-growing-companies-in-europe", "accountsiq.com"),
    ("IE", "Manna", "Dublin", "Drone delivery", KN, "", "manna.aero"),
    ("IE", "Evervault", "Dublin", "Data-security infrastructure", KN, "", "evervault.com"),
    ("IE", "LearnUpon", "Dublin", "Learning-management SaaS", KN, "", "learnupon.com"),
    ("IE", "Payslip", "Westport", "Global payroll SaaS", KN, "", "payslip.com"),
    ("IE", "Kota", "Dublin", "Embedded benefits / insurtech", KN, "", "kota.io"),
    ("IE", "Trustap", "Dublin", "Payments / escrow", KN, "", "trustap.com"),
    ("IE", "Teamwork.com", "Cork", "Project-management SaaS", KN, "", "teamwork.com"),
    ("IE", "Cubic Telecom", "Dublin", "Connected-car software", KN, "", "cubictelecom.com"),
]

AS = "https://arcticstartup.com/"
SR = "https://www.siliconrepublic.com/start-ups/"
FUNDED = [
    # Netherlands
    ("NL", "Braid", "The Hague", "Embedded connectivity", "Series A EUR 34M (Octopus Ventures, KPN Ventures), Nov 2026", "https://www.finsmes.com/2026/11/braid-raises-38m-in-series-a-funding.html", "braid.tech"),
    ("NL", "Morphotonics", "Veldhoven", "Nanoimprint lithography equipment", "Series B EUR 40M (3M Ventures), 21 Sep 2026; on IND register", "https://blog.mean.ceo/startup-funding-netherlands-news-november-2026/", "morphotonics.com"),
    ("NL", "Keiron Printing Technologies", "Eindhoven", "Laser printing for electronics", "Series A $23M, Jul 2026; on IND register", "https://fundediq.co/funded-startups-series-a-the-netherlands/", "keiron.nl"),
    ("NL", "Vangrid", "Amsterdam", "Energy / grid tech", "Seed $9M, 6 Aug 2026", "https://www.iamsterdam.com/en/business/amsterdam-business-in-september-from-breakthrough-ideas-to-global-growth", "vangrid.com"),
    ("NL", "Neno", "Amsterdam", "AI back office for entrepreneurs", "Seed EUR 6.6M (AlleyCorp), 25 Aug 2026; NOT on IND register (checked Oct)", "https://www.eu-startups.com/2026/08/amsterdams-neno-raises-e6-6-million-to-build-the-ai-native-back-office-suite-for-entrepreneurs/", "neno.com"),
    ("NL", "Cevinio", "Rotterdam", "AI invoice processing", "Series A EUR 8.2M (date unconfirmed)", "https://www.dutchstartup.ai/en/news", "cevinio.com"),
    ("NL", "OWOW Venture Studio", "Eindhoven", "B2B software venture studio", "Seed EUR 2.65M, 24 Sep 2026", "https://blog.mean.ceo/startup-funding-netherlands-news-november-2026/", "owow.io"),
    ("NL", "Phosphoenix", "Amsterdam", "Neuroprosthetics for blindness", "Seed extension EUR 1.3M (seed total EUR 3.3M), Sep 2026", "https://www.iamsterdam.com/en/business/amsterdam-business-in-september-from-breakthrough-ideas-to-global-growth", "phosphoenix.nl"),
    ("NL", "Duqu", "Amsterdam", "Invoice financing / AI credit", "Pre-seed EUR 1.5M (Curiosity VC), 24 Sep 2026", "https://www.eu-startups.com/2026/09/amsterdam-based-duqu-raises-e1-5-million-to-unlock-cash-tied-up-in-unpaid-invoices/", "duqu.com"),
    ("NL", "Boxd", "Amsterdam", "Cloud VMs for AI coding agents", "Pre-seed $2M (BlueYard), 16 Sep 2026", "https://blog.mean.ceo/startup-funding-netherlands-news-november-2026/", "boxd.sh"),
    ("NL", "Eevi", "Amsterdam", "Voice AI language tutor", "Pre-seed (Rockstart), 22 Sep 2026", "https://blog.mean.ceo/startup-funding-netherlands-news-november-2026/", "eevi.app"),
    ("NL", "Custodea", "Amsterdam", "(not stated)", "Seed EUR 350K, 14 Sep 2026 (blog source - verify)", "https://blog.mean.ceo/startup-funding-netherlands-news-november-2026/", "custodea.com"),
    # Sweden
    ("SE", "Green Voltis", "Stockholm", "Battery storage as grid assets", "Series A EUR 13.5M (Lochpine), 6 Nov 2026", AS + "green-voltis-raises-e13-5-million-series-a/", "greenvoltis.com"),
    ("SE", "Ipercept", "Sweden", "Intelligence for CNC machines", "Series A $16.5M, 29 Sep 2026", AS + "ipercept-raises-16-5m-series-a/", "ipercept.com"),
    ("SE", "eMabler", "Sweden", "EV-charging APIs", "Series A EUR 5.5M, autumn 2026", AS + "emabler-secures-e5-5m-series-a/", "emabler.com"),
    ("SE", "Olsaro", "Sweden", "Climate-resilient wheat (agtech)", "Seed EUR 5M, 14 Oct 2026", AS + "olsaro-raises-e5m-seed/", "olsaro.com"),
    ("SE", "Matters", "Stockholm", "AI consumer banking", "Pre-seed $5M, 15 Oct 2026", AS + "matters-raises-5m-pre-seed/", "matters.se"),
    ("SE", "Rebaba", "Sweden", "Second-life EV battery storage", "Seed $4.6M (Sistafund), 15 Sep 2026", AS + "rebaba-closes-4-6-million-seed/", "rebaba.com"),
    ("SE", "imagi", "Sweden", "Edtech (US K-12)", "Seed $4.5M, 5 Aug 2026", AS + "imagi-raises-4-5m-seed/", "imagi.xyz"),
    ("SE", "Fluencify", "Sweden", "Creator-marketing automation", "Pre-seed $4.3M, 7 Sep 2026", AS + "fluencify-raises-oversubscribed-4-3m-pre-seed/", "fluencify.com"),
    ("SE", "Scape", "Sweden", "Proactive AI email inbox", "Seed $3.2M, 5 Aug 2026", AS + "scape-raises-3-2m-seed/", "scape.email"),
    ("SE", "Pixel Systems", "Stockholm", "Verifying AI-generated content", "Seed $3.1M (Unconventional Ventures), Nov 2026", AS + "pixel-systems-raises-3-1-million-seed/", "pixelsystems.ai"),
    ("SE", "Spiich", "Sweden", "Sales-prospecting automation", "Seed EUR 3M, 29 Sep 2026", AS + "spiich-raises-e3m-seed/", "spiich.com"),
    ("SE", "Solace Care", "Sweden", "End-of-life care platform", "Pre-seed EUR 2.1M, 25 Aug 2026", AS + "solace-care-raises-e2-1m-pre-seed/", "solacecare.com"),
    ("SE", "Miracly", "Stockholm", "AI marketing agency alternative", "Pre-seed $2M (Beenext), 19 Oct 2026", AS + "miracly-raises-2m-pre-seed/", "miracly.ai"),
    # Denmark
    ("DK", "Repodo", "Copenhagen", "AI-native audit firm (ex-Lunar founders)", "Pre-seed EUR 8.2M, 25 Aug 2026", AS + "repodo-raises-e8-2m/", "repodo.com"),
    ("DK", "Claimlane", "Copenhagen", "AI aftersales platform", "Series A EUR 5.6M, 6 Nov 2026", AS + "claimlane-raises-e5-6-million/", "claimlane.com"),
    ("DK", "Velatir", "Copenhagen", "AI governance", "Seed EUR 5M, 20 Aug 2026", AS + "velatir-raises-e5-million-in-seed/", "velatir.com"),
    ("DK", "Palette", "Copenhagen", "Multi-model AI software layer", "Pre-seed EUR 3M, 11 Aug 2026", AS + "palette-raises-e3m-pre-seed/", "palette.ai"),
    ("DK", "Plinto", "Copenhagen", "Invoice checks / duplicate payments", "Pre-seed EUR 2.9M, 20 Oct 2026", AS + "plinto-raises-e2-9-million/", "plinto.com"),
    ("DK", "TODAY", "Copenhagen", "AI platform for financial advisors", "Seed EUR 2.8M (HTGF, Insurtech Gateway), 15 Oct 2026", AS + "today-raises-e2-8m-seed/", "today.inc"),
    ("DK", "Monopulse", "Denmark", "(see article)", "Round over EUR 2M, autumn 2026 (stage not stated)", "https://arcticstartup.com/tag/denmark/", "monopulse.com"),
    ("DK", "SmallClaims", "Copenhagen", "AI-powered litigation", "Seed EUR 2M, 13 Oct 2026", AS + "smallclaims-raises-e2-m-seed/", "smallclaims.dk"),
    ("DK", "Aisel Health", "Copenhagen", "AI for psychiatry records", "Pre-seed EUR 1.7M, 19 Aug 2026", AS + "aisel-health-raises-e1-7-million-pre-seed/", "aisel.health"),
    ("DK", "Cortas", "Copenhagen", "Proptech", "Pre-seed EUR 1.47M (PSV Tech, EIFO), Oct 2026", AS + "cortas-raises-e1-47-million-pre-seed/", "cortas.dk"),
    ("DK", "os.energy", "Denmark", "Energy software", "EUR 1M round, autumn 2026 (stage not stated)", "https://arcticstartup.com/tag/denmark/", "os.energy"),
    ("DK", "Lumilab", "Denmark", "Energy-infrastructure operations automation", "Pre-seed (amount not stated), 20 Oct 2026", AS + "lumilab-raises-pre-seed-funding/", "lumilab.dk"),
    # Ireland
    ("IE", "Dubsof", "Dublin", "AI in company workflows", "Seed EUR 5.4M (BlueYard), 13 Oct 2026", "https://dealroom.co/news/162143-dublins-dubsof-raises-5-4-million-seed-to-wire-ai-into-company-workflows/", "dubsof.com"),
    ("IE", "Entity", "Dublin", "Browser-based gaming platform", "Seed EUR 5M, Aug/Sep 2026", SR, "entity.gg"),
    ("IE", "Marc", "Dublin / New York", "AI audit of property vendor invoices", "Seed $5M, 23 Oct 2026", SR + "tud-graduates-ai-start-up-marc-bags-5m-to-fund-us-expansion", "marc.ai"),
    ("IE", "Nettle", "Dublin", "Insurtech", "Seed $4.8M, 6 Oct 2026", SR + "irish-founded-insurtech-nettle-raises-4-8m-seed-round", "nettle.ie"),
    ("IE", "ArrayPatch", "Cork", "Microneedle drug patches (biotech)", "Seed EUR 3.2M total in 2026 (second close 5 Nov)", SR + "arraypatch-cork-biotech-funding-e3-2m-university-college-cork-drug-pharmaceutical", "arraypatch.com"),
    ("IE", "Swaay Technologies", "Mullingar", "Drinks-can printing tech", "EUR 2M equity round (BVP), 23 Oct 2026", SR + "mullingars-swaay-raises-e2m-for-scaling-drinks-cans-printing-tech", "swaay.ie"),
    ("IE", "Overpath", "Dublin", "AI sales execution", "Pre-seed EUR 1.6M (Elkstone), autumn 2026", "https://edoriordan.substack.com/p/the-week-in-irish-startups-943", "overpath.ai"),
    ("IE", "EstateMin", "Dublin / New York", "AI for US estate law firms", "Pre-seed EUR 1M, 21 Oct 2026", SR + "irish-founded-legal-tech-estatemin-raises-e1m-to-scale-in-the-us", "estatemin.com"),
    ("IE", "Go Eve", "Dublin (UCD spin-out)", "Advanced EV charging", "GBP 750K, 21 Oct 2026", SR + "ucd-joint-spin-out-go-eve-taps-750000-for-advanced-ev-charging-tech", "goeve.co.uk"),
    ("IE", "Oghma", "Dublin (TCD spin-out)", "AI R&D", "EUR 500K investment prize, 4 Nov 2026", SR + "irish-ai-rd-project-oghma-bags-e500000-in-berlin-spin-out-contest", "oghma.ai"),
    ("IE", "Galenband", "Galway", "Medtech", "Seed $150K, 28 Sep 2026", "https://fundingwatcher.com/startups/country/ireland/", "galenband.com"),
    ("IE", "TensorX", "Dublin", "AI infrastructure", "Seed, Jun 2026 (older than Aug)", "https://fundingwatcher.com/startups/country/ireland/", "tensorx.ai"),
    ("IE", "Dapple", "Dublin", "(see source)", "Seed, Jun 2026 (older than Aug)", "https://fundingwatcher.com/startups/country/ireland/", "dapple.ie"),
]
