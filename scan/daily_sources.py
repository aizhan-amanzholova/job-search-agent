"""Where each company in Visa_Sponsor_Companies_200.xlsx (NL/DK/SE/IE, 175 rows) posts its jobs.

Each entry: (sheet #, country, company, priority, source, args...)
  source = an API fetcher in daily_all.py, or
           "browser" -> client-rendered site; the scheduled Claude run checks it with the CLAUDE.md method,
           "manual"  -> no working feed found yet (listed in the report so it can be solved later),
           "skip"    -> company states it does not sponsor visas.
Workday args: host, tenant, site  (searched with the country name, which is how Workday filters reliably).
Built 2026-11-08 by probing each ATS; re-run probes if a company starts returning errors.
"""

WD = "workday"
S = [
    # ---------------- Netherlands ----------------
    (1, "NL", "Booking.com", "A", "booking"),
    (2, "NL", "Adyen", "A", "greenhouse", "adyen"),
    (3, "NL", "ING", "A", WD, "ing.wd3.myworkdayjobs.com", "ing", "ICSGBLCOR"),
    (4, "NL", "ABN AMRO", "A", "manual"),  # werkenbijabnamro.nl; keyword filter ignored, mostly Dutch
    (5, "NL", "Philips", "A", WD, "philips.wd3.myworkdayjobs.com", "philips", "jobs-and-careers"),
    (6, "NL", "Heineken", "A", "heineken"),  # careers.theheinekencompany.com, filtered by NL operating companies
    (7, "NL", "Just Eat Takeaway.com", "A", WD, "wd3.myworkdaysite.com", "takeaway", "JET-ECS-R"),
    (8, "NL", "Uber (EMEA HQ)", "A", "browser"),  # jobs.uber.com fetch('/api/jobs/search/?q=&page=N')
    (9, "NL", "Nike EMEA HQ", "A", WD, "nike.wd1.myworkdayjobs.com", "nike", "nke"),
    (10, "NL", "PVH Europe (Tommy Hilfiger / Calvin Klein)", "A", WD, "pvh.wd1.myworkdayjobs.com", "pvh", "PVH_Careers"),
    (11, "NL", "Wolters Kluwer", "A", WD, "wk.wd3.myworkdayjobs.com", "wk", "External"),
    (12, "NL", "Elsevier (RELX)", "A", WD, "relx.wd3.myworkdayjobs.com", "relx", "ElsevierJobs"),
    (13, "NL", "Backbase", "A", "manual"),
    (14, "NL", "Mollie", "A", "ashby", "mollie"),
    (15, "NL", "Picnic", "A", "smartrecruiters", "picnic"),
    (16, "NL", "ASML", "A", "browser"),  # asml.com/en/careers/find-your-job?job_country=Netherlands&query=<kw>
    (17, "NL", "Unilever", "B", WD, "unilever.wd3.myworkdayjobs.com", "unilever", "Unilever_Experienced_Professionals"),
    (18, "NL", "bunq", "B", "recruitee", "bunq"),
    (19, "NL", "Miro", "B", "ashby", "miro"),
    (20, "NL", "Tesla", "B", "manual"),  # 403 to scripts
    (21, "NL", "Signify", "B", WD, "lighting.wd3.myworkdayjobs.com", "lighting", "jobs-and-careers"),
    (22, "NL", "TomTom", "B", "lever_eu", "tomtom"),
    (23, "NL", "Catawiki", "B", "greenhouse", "catawiki"),
    (24, "NL", "Bitvavo", "B", "ashby", "bitvavo"),
    (25, "NL", "AkzoNobel", "B", "phenom", "https://careers.akzonobel.com/gb/en"),
    (26, "NL", "dsm-firmenich", "B", "manual"),  # Eightfold, API 403
    (27, "NL", "ASICS EMEA", "B", "smartrecruiters", "asics"),
    (28, "NL", "Rituals", "B", WD, "rituals.wd3.myworkdayjobs.com", "rituals", "rituals"),
    (29, "NL", "Randstad", "B", WD, "randstad.wd502.myworkdayjobs.com", "randstad", "randstadCareers"),
    (30, "NL", "Accenture NL", "B", WD, "accenture.wd103.myworkdayjobs.com", "accenture", "AccentureCareers"),
    (31, "NL", "Deloitte NL", "B", "manual"),
    (32, "NL", "Capgemini NL", "B", "capgemini", "nl-nl"),
    (33, "NL", "Cognizant NL", "B", "manual"),
    (34, "NL", "Infosys NL", "B", "manual"),
    (35, "NL", "Tata Consultancy Services NL", "B", "manual"),
    (36, "NL", "Metyis", "B", "manual"),
    (37, "NL", "Expeditors", "B", "smartrecruiters", "expeditors"),
    (38, "NL", "Vanderlande", "B", WD, "vanderlande.wd3.myworkdayjobs.com", "vanderlande", "careers"),
    (39, "NL", "Sendcloud", "B", "teamtailor", "jobs.sendcloud.com"),
    (40, "NL", "Salesforce NL", "B", WD, "salesforce.wd12.myworkdayjobs.com", "salesforce", "External_Career_Site"),
    (41, "NL", "Netflix", "C", "eightfold", "explore.jobs.netflix.net", "netflix.com"),
    (42, "NL", "Prosus", "C", "ashby", "prosus"),
    (43, "NL", "FrieslandCampina", "C", "manual"),
    (44, "NL", "Bird (MessageBird)", "C", "greenhouse", "bird"),
    (45, "NL", "WeTransfer", "C", "manual"),
    (46, "NL", "Databricks NL", "C", "greenhouse", "databricks"),
    (47, "NL", "Elastic", "C", "greenhouse", "elastic"),
    (48, "NL", "Swapfiets", "C", "manual"),
    (49, "NL", "Shell", "C", WD, "shell.wd3.myworkdayjobs.com", "shell", "ShellCareers"),
    (50, "NL", "Rabobank", "C", WD, "rabobank.wd3.myworkdayjobs.com", "rabobank", "Jobs"),
    # ---------------- Denmark ----------------
    (51, "DK", "Novo Nordisk", "A", "successfactors", "https://careers.novonordisk.com"),
    (52, "DK", "A.P. Moller - Maersk", "A", WD, "maersk.wd3.myworkdayjobs.com", "maersk", "maersk_Careers"),
    (53, "DK", "DSV", "A", "successfactors", "https://jobs.dsv.com"),
    (54, "DK", "Carlsberg Group", "A", "sf_tiles", "https://careers.carlsberg.com"),
    (55, "DK", "LEGO Group", "A", WD, "lego.wd103.myworkdayjobs.com", "lego", "lego_External"),
    (56, "DK", "Pandora", "A", "pandora"),
    (57, "DK", "Danske Bank", "A", "oracle", "ejqi.fa.ocs.oraclecloud.eu", "CX_1001"),
    (58, "DK", "Nets (Nexi Group)", "A", "manual"),
    (59, "DK", "Vipps MobilePay", "A", "teamtailor", "vipps.teamtailor.com"),
    (60, "DK", "Mastercard Payment Services DK", "A", WD, "mastercard.wd1.myworkdayjobs.com", "mastercard", "CorporateCareers"),
    (61, "DK", "SimCorp", "A", WD, "simcorp.wd3.myworkdayjobs.com", "simcorp", "simcorp_Jobs"),
    (62, "DK", "Pleo", "A", "ashby", "pleo"),
    (63, "DK", "Trustpilot", "A", "greenhouse", "trustpilot"),
    (64, "DK", "Zendesk", "A", WD, "zendesk.wd1.myworkdayjobs.com", "zendesk", "zendesk"),
    (65, "DK", "Microsoft Development Center Copenhagen", "A", "browser"),
    (66, "DK", "Templafy", "A", "teamtailor", "templafy.teamtailor.com"),
    (67, "DK", "Siteimprove", "A", "lever_eu", "siteimprove"),
    (68, "DK", "Too Good To Go", "A", "ashby", "toogoodtogo"),
    (69, "DK", "Ørsted", "B", "manual"),
    (70, "DK", "Vestas", "B", "successfactors", "https://careers.vestas.com"),
    (71, "DK", "Bestseller", "B", "manual"),
    (72, "DK", "IKEA A/S", "B", "manual"),
    (73, "DK", "Saxo Bank", "B", WD, "saxobank.wd3.myworkdayjobs.com", "saxobank", "CareeratSaxoBank"),
    (74, "DK", "Flatpay", "B", "teamtailor", "jobs.flatpay.com"),
    (75, "DK", "Google Denmark", "B", "browser"),
    (76, "DK", "Unity Technologies", "B", "skip"),  # states no visa sponsorship
    (77, "DK", "Planday (Xero)", "B", "ashby", "xero"),
    (78, "DK", "Coloplast", "B", "successfactors", "https://careers.coloplast.com"),
    (79, "DK", "Genmab", "B", "phenom", "https://careers.genmab.com/global/en"),
    (80, "DK", "Novonesis (Novozymes)", "B", WD, "novonesis.wd103.myworkdayjobs.com", "novonesis", "novonesis_Careers"),
    (81, "DK", "LEO Pharma", "B", "successfactors", "https://jobs.leo-pharma.com"),
    (82, "DK", "Lundbeck", "B", "manual"),
    (83, "DK", "Ambu", "B", "sf_csb", "jobs.ambu.com"),
    (84, "DK", "Demant", "B", "sf_tiles", "https://careers.demant.com"),  # was browser; SF tiles, 10/page (2026-11-09)
    (85, "DK", "GN Store Nord", "B", WD, "gn.wd3.myworkdayjobs.com", "gn", "GN-Careers"),
    (86, "DK", "Grundfos", "B", "sf_csb", "jobs.grundfos.com"),
    (87, "DK", "Danfoss", "B", "sf_csb", "jobs.danfoss.com"),
    (88, "DK", "Accenture Denmark", "B", WD, "accenture.wd103.myworkdayjobs.com", "accenture", "AccentureCareers"),
    (89, "DK", "Kearney", "B", "manual"),
    (90, "DK", "Valcon", "B", "manual"),
    (91, "DK", "NNIT", "B", "manual"),
    (92, "DK", "Workday Denmark", "B", WD, "workday.wd5.myworkdayjobs.com", "workday", "Workday"),
    (93, "DK", "Lunar Bank", "B", "ashby", "lunar"),
    (94, "DK", "BEC Financial Technologies", "B", "manual"),
    (95, "DK", "Canon Danmark", "B", "manual"),
    # ---------------- Sweden ----------------
    (96, "SE", "Spotify", "A", "lever", "spotify"),
    (97, "SE", "Klarna", "A", "manual"),
    (98, "SE", "Electrolux", "A", "manual"),  # Workday tenant electrolux.wd3 exists, site name unknown; career.electroluxgroup.com times out
    (99, "SE", "Ericsson", "A", "manual"),  # Eightfold, API 403
    (100, "SE", "Volvo Cars", "A", "successfactors", "https://jobs.volvocars.com"),
    (101, "SE", "Polestar", "A", "teamtailor", "polestar.teamtailor.com"),
    (102, "SE", "IKEA (Ingka / Inter IKEA)", "A", "manual"),
    (103, "SE", "H&M Group", "A", "smartrecruiters", "HMGroup"),
    (104, "SE", "Tink (Visa)", "A", WD, "visa.wd5.myworkdayjobs.com", "visa", "Visa"),
    (105, "SE", "Trustly", "A", "ashby", "trustly"),
    (106, "SE", "Legora", "A", "ashby", "legora"),
    (107, "SE", "AstraZeneca Sweden", "A", WD, "astrazeneca.wd3.myworkdayjobs.com", "astrazeneca", "Careers"),
    (108, "SE", "edenspiekermann", "A", "teamtailor", "edenspiekermann.teamtailor.com"),
    (109, "SE", "Volvo Group", "A", "successfactors", "https://jobs.volvogroup.com"),
    (110, "SE", "Zettle by PayPal", "A", WD, "paypal.wd1.myworkdayjobs.com", "paypal", "jobs"),
    (111, "SE", "King (Microsoft)", "B", "phenom", "https://careers.king.com/us/en"),
    (112, "SE", "Epidemic Sound", "B", "ashby", "epidemic-sound"),
    (113, "SE", "Truecaller", "B", "greenhouse", "truecaller"),
    (114, "SE", "Kry / Livi", "B", "teamtailor", "career.kry.se"),
    (115, "SE", "Voi", "B", "teamtailor", "careers.voi.com"),
    (116, "SE", "Einride", "B", "manual"),
    (117, "SE", "Sinch", "B", "manual"),
    (118, "SE", "Storytel", "B", "teamtailor", "jobs.storytel.com"),
    (119, "SE", "Scania", "B", "manual"),
    (120, "SE", "Husqvarna Group", "B", "manual"),
    (121, "SE", "Axis Communications", "B", WD, "axis.wd3.myworkdayjobs.com", "axis", "External_Career_Site"),
    (122, "SE", "Nordic Investin Group", "B", "teamtailor", "jobs.nordicinvestin.se"),
    (123, "SE", "Cognizant Sweden", "B", "manual"),
    (124, "SE", "Kearney Stockholm", "B", "manual"),
    (125, "SE", "Stora Enso", "B", WD, "storaenso.wd502.myworkdayjobs.com", "storaenso", "Stora_Enso_site_opportunities"),
    (126, "SE", "Accenture Sweden", "B", WD, "accenture.wd103.myworkdayjobs.com", "accenture", "AccentureCareers"),
    (127, "SE", "Mentimeter", "C", "greenhouse", "mentimeter"),
    (128, "SE", "SKF", "C", "manual"),
    (129, "SE", "Atlas Copco", "C", "manual"),
    (130, "SE", "Paradox Interactive", "C", "smartrecruiters", "paradox"),
    # ---------------- Ireland ----------------
    (156, "IE", "Google (EMEA HQ)", "A", "browser"),  # google.com/about/careers/applications/jobs/results?location=Dublin...
    (157, "IE", "Meta", "A", "browser"),  # metacareers.com/jobs?offices[0]=Dublin%2C%20Ireland
    (158, "IE", "Microsoft Ireland", "A", "browser"),  # apply.careers.microsoft.com (API 403)
    (159, "IE", "Salesforce", "A", WD, "salesforce.wd12.myworkdayjobs.com", "salesforce", "External_Career_Site"),
    (160, "IE", "HubSpot", "A", "greenhouse", "hubspotjobs"),
    (161, "IE", "Stripe", "A", "greenhouse", "stripe"),
    (162, "IE", "Workday", "A", WD, "workday.wd5.myworkdayjobs.com", "workday", "Workday"),
    (163, "IE", "Intercom", "A", "greenhouse", "intercom"),
    (164, "IE", "Fenergo", "A", "workable", "fenergocareers"),
    (165, "IE", "Accenture Ireland", "A", WD, "accenture.wd103.myworkdayjobs.com", "accenture", "AccentureCareers"),
    (166, "IE", "Amazon / AWS", "A", "amazon", "IRL"),
    (167, "IE", "LinkedIn", "A", "manual"),
    (168, "IE", "TikTok", "A", "manual"),
    (169, "IE", "Airbnb", "A", "greenhouse", "airbnb"),
    (170, "IE", "Workhuman", "A", "ashby", "workhuman"),
    (171, "IE", "Mastercard Ireland", "A", WD, "mastercard.wd1.myworkdayjobs.com", "mastercard", "CorporateCareers"),
    (172, "IE", "NTT DATA", "A", "phenom", "https://careers.nttdata.com/global/en"),
    (173, "IE", "Indeed", "B", "manual"),
    (174, "IE", "PayPal", "B", WD, "paypal.wd1.myworkdayjobs.com", "paypal", "jobs"),
    (175, "IE", "Fiserv", "B", WD, "fiserv.wd5.myworkdayjobs.com", "fiserv", "EXT"),
    (176, "IE", "Citi Ireland", "B", WD, "citi.wd5.myworkdayjobs.com", "citi", "2"),
    (177, "IE", "State Street", "B", WD, "statestreet.wd1.myworkdayjobs.com", "statestreet", "Global"),
    (178, "IE", "Northern Trust", "B", WD, "ntrs.wd1.myworkdayjobs.com", "ntrs", "northerntrust"),
    (179, "IE", "BNY", "B", "oracle", "eofe.fa.us2.oraclecloud.com", "CX_1001"),
    (180, "IE", "Davy", "B", "workable", "davy"),
    (181, "IE", "Irish Life", "B", "manual"),
    (182, "IE", "Canada Life", "B", "manual"),
    (183, "IE", "MongoDB", "B", "greenhouse", "mongodb"),
    (184, "IE", "CR2", "B", "manual"),  # BambooHR cr2.bamboohr.com/careers/list (0 openings 2026-11-08)
    (185, "IE", "Siemens Energy Ireland", "B", "manual"),  # Avature jobs.siemens-energy.com, 20/page, no location filter found
    (186, "IE", "Zendesk Ireland", "B", WD, "zendesk.wd1.myworkdayjobs.com", "zendesk", "zendesk"),
    (187, "IE", "ServiceNow", "B", "smartrecruiters", "ServiceNow"),
    (188, "IE", "DoorDash", "B", "greenhouse", "doordashusa"),
    (189, "IE", "Wayflyer", "B", "ashby", "wayflyer"),
    (190, "IE", "Version 1", "B", "smartrecruiters", "version1"),
    (191, "IE", "Deloitte Ireland", "B", WD, "deloitteie.wd3.myworkdayjobs.com", "deloitteie", "Experienced_Professionals"),
    (192, "IE", "PwC Ireland", "B", "skip"),  # "Available for Work Visa Sponsorship: No"
    (193, "IE", "EY Ireland", "B", "skip"),  # same
    (194, "IE", "Medtronic", "B", WD, "medtronic.wd1.myworkdayjobs.com", "medtronic", "medtronicCareers"),
    (195, "IE", "Apple", "B", "browser"),  # jobs.apple.com/en-ie/search?location=ireland-IRL&sort=newest
    (196, "IE", "Primark", "C", "smartrecruiters", "primark"),
    (197, "IE", "Flipdish", "C", "greenhouse", "flipdish"),
    (198, "IE", "Tines", "C", "greenhouse", "tines"),
    (199, "IE", "Boston Scientific", "C", "successfactors", "https://jobs.bostonscientific.com"),
    (200, "IE", "Intel Ireland", "C", WD, "intel.wd1.myworkdayjobs.com", "intel", "External"),
    # ---------------- Startups (Startups_NL_DK_SE_IE.xlsx, added 2026-11-10) ----------------
    (301, "NL", "Intelic", "S", "recruitee", "intelic"),  # startup list: growth
    (302, "NL", "Aquablu", "S", "recruitee", "aquablu"),  # startup list: growth
    (303, "NL", "Fairphone", "S", "personio", "https://fairphone.jobs.personio.de"),  # startup list: growth
    (304, "NL", "LeydenJar", "S", "recruitee", "leydenjar"),  # startup list: growth
    (305, "NL", "QuantWare", "S", "ashby", "quantware"),  # startup list: growth
    (306, "NL", "Qblox", "S", "recruitee", "qblox"),  # startup list: growth
    (307, "NL", "DataSnipper", "S", "ashby", "datasnipper"),  # startup list: growth
    (308, "NL", "Axelera AI", "S", "ashby", "axelera"),  # startup list: growth
    (309, "NL", "Mews", "S", "greenhouse", "mewssystems"),  # startup list: growth
    (310, "SE", "Lovable", "S", "ashby", "lovable"),  # startup list: growth
    (311, "SE", "Endra", "S", "ashby", "endra"),  # startup list: growth
    (312, "SE", "Rerun", "S", "ashby", "rerun"),  # startup list: growth
    (313, "SE", "Atlar", "S", "teamtailor", "careers.atlar.com"),  # startup list: growth
    (314, "SE", "Validio", "S", "ashby", "validio"),  # startup list: growth
    (315, "SE", "Intric", "S", "teamtailor", "careers.intric.ai"),  # startup list: growth
    (316, "SE", "Tandem Health", "S", "ashby", "tandem-health"),  # startup list: growth
    (317, "SE", "Quartr", "S", "teamtailor", "quartr.teamtailor.com"),  # startup list: growth
    (318, "SE", "Neko Health", "S", "ashby", "neko-health"),  # startup list: growth
    (319, "SE", "Stegra", "S", "teamtailor", "stegra.teamtailor.com"),  # startup list: growth
    (320, "DK", "Dreamdata", "S", "workable", "dreamdata"),  # startup list: growth
    (321, "DK", "Formalize", "S", "teamtailor", "formalize.teamtailor.com"),  # startup list: growth
    (322, "DK", "Bactolife", "S", "personio", "https://bactolife.jobs.personio.de"),  # startup list: growth
    (323, "DK", "Corti", "S", "ashby", "corti"),  # startup list: growth
    (324, "DK", "Monta", "S", "teamtailor", "careers.monta.com"),  # startup list: growth
    (325, "DK", "Veo Technologies", "S", "lever", "veo"),  # startup list: growth
    (326, "DK", "Leapwork", "S", "greenhouse", "leapwork"),  # startup list: growth
    (327, "DK", "Pandektes", "S", "ashby", "pandektes"),  # startup list: growth
    (328, "IE", "AccountsIQ", "S", "greenhouse", "accountsiq"),  # startup list: growth
    (329, "IE", "Evervault", "S", "ashby", "evervault"),  # startup list: growth
    (330, "IE", "LearnUpon", "S", "greenhouse", "learnupon"),  # startup list: growth
    (331, "IE", "Payslip", "S", "greenhouse", "payslipltd"),  # startup list: growth
    (332, "IE", "Kota", "S", "ashby", "Kota"),  # startup list: growth
    (333, "IE", "Teamwork.com", "S", "personio", "https://teamwork.jobs.personio.de"),  # startup list: growth
    (334, "DK", "Velatir", "S", "personio", "https://velatir.jobs.personio.de"),  # startup list: funded
]
