"""Maps a page (URL / title) to a department/section so answers can be scoped and labelled."""

DEPARTMENTS = [
    "Admissions", "Programmes", "Computer Engineering", "Information Technology",
    "EXTC", "AI & Data Science", "Academics", "Examination", "Placements",
    "Library", "Research", "IQAC", "Student Life", "About & Governance", "Contact",
]

_RULES = [
    ("Admissions", ["admission", "fee", "scholarship", "brochure", "cut-off", "cutoff", "eligib"]),
    ("Computer Engineering", ["computer-engineering", "computer engineering"]),
    ("Information Technology", ["information-technology", "information technology"]),
    ("EXTC", ["electronics-and-telecommunication", "extc", "electronics and telecommunication"]),
    ("AI & Data Science", ["artificial-intelligence", "data-science", "artificial intelligence"]),
    ("Programmes", ["programme", "phd", "mtech"]),
    ("Examination", ["exam", "result", "ordinance", "hall-ticket", "convocation"]),
    ("Academics", ["academic", "calendar", "teaching", "syllabus", "curriculum"]),
    ("Placements", ["placement", "recruit", "campus-invite", "job-fair", "internship"]),
    ("Library", ["library", "opac"]),
    ("Research", ["research", "project-listing", "icast", "icets", "accomplishment"]),
    ("IQAC", ["iqac", "nirf", "naac", "recognition", "ariia"]),
    ("Student Life", ["student", "alumni", "committee", "sports", "event", "hostel", "extracurricular", "helping-hand"]),
    ("Contact", ["contact", "directory", "faq"]),
    ("About & Governance", ["about", "introduction", "vision", "governance", "mandatory", "handbook", "principal", "organisation", "infrastructure"]),
]


def classify(url: str, title: str = "") -> str:
    hay = f"{url} {title}".lower()
    for dept, keys in _RULES:
        if any(k in hay for k in keys):
            return dept
    return "About & Governance"
