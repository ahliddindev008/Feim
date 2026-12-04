"""Faculty departments and specialty admission information."""

FACULTY_INFO = {
    "name": "Факултети соҳибкорӣ ва менеҷменти байналмилалӣ",
    "foundation_decision": "Қарори Ҳукумати Ҷумҳурии Тоҷикистон аз 26 феврали соли 2026 таҳти №100",
    "specialties_count": 11,
    "students_count": 706,
    "girls_count": 54,
    "boys_count": 652,
    "free_students_count": 181,
    "contract_students_count": 525,
    "teachers_count": 51,
    "main_teachers_count": 25,
    "main_teachers_percent": 49,
    "associate_teachers_count": 26,
    "associate_teachers_percent": 51,
    "academic_degree_teachers_count": 27,
    "study_languages": "Тоҷикӣ ва русӣ",
}


DEPARTMENTS = [
    {
        "slug": "economics",
        "name": "Кафедраи назарияи иқтисодӣ",
        "description": "Назарияи иқтисodӣ, иқтиссодӣ",
        "specialties": [
            {
                "slug": "economic-theory",
                "name": "Назарияи иқтисодӣ",
                "study_language": "Тоҷикӣ",
                "code": "1-250101",
                "groups": "2 гурӯҳ",
                "forms": [
                    {"name": "Рӯзона", "free_seats": None, "paid_seats": None, "contract_fee_tjs": None},
                ],
            },
            {
                "slug": "trade-management-economics",
                "name": "Иқтисодиёт ва идоракунӣ дар корхонаҳои савдо",
                "study_language": "Тоҷикӣ",
                "code": "1-25010705",
                "groups": "1 гурӯҳ",
                "forms": [
                    {"name": "Рӯзона", "free_seats": None, "paid_seats": None, "contract_fee_tjs": None},
                ],
            },
            {
                "slug": "industrial-economics-management",
                "name": "Иқтисодиёт ва идора дар корхонаҳои саноатӣ",
                "study_language": "Тоҷикӣ",
                "code": "1-25010711",
                "groups": "4 гурӯҳ",
                "forms": [
                    {"name": "Рӯзона", "free_seats": None, "paid_seats": None, "contract_fee_tjs": None},
                ],
            },
            {
                "slug": "entrepreneurship-economic-organization",
                "name": "Иқтисодиёт ва ташкили фаъолияти соҳибкорӣ",
                "study_language": "Тоҷикӣ",
                "code": "1-25010731",
                "groups": "3 гурӯҳ",
                "forms": [
                    {"name": "Рӯзона", "free_seats": None, "paid_seats": None, "contract_fee_tjs": None},
                ],
            },
        ],
    },
    {
        "slug": "management",
        "name": "Кафедраи менеҷмент ва маркетинг",
        "description": "Менеҷмент, маркетинг ва идоракунии муассисаҳои кӯтоҳ ва байналмилалӣ.",
        "specialties": [
            {
                "slug": "management",
                "name": "Менеҷмент",
                "study_language": "Тоҷикӣ",
                "code": "1-260202",
                "groups": "6 гурӯҳ",
                "forms": [
                    {"name": "Рӯзона", "free_seats": None, "paid_seats": None, "contract_fee_tjs": None},
                ],
            },
            {
                "slug": "international-management",
                "name": "Менеҷменти байналмилалӣ",
                "study_language": "Русӣ",
                "code": "1-26020202",
                "groups": "2 гурӯҳ",
                "forms": [
                    {"name": "Рӯзона", "free_seats": None, "paid_seats": None, "contract_fee_tjs": None},
                ],
            },
            {
                "slug": "marketing",
                "name": "Маркетинг",
                "study_language": "Тоҷикӣ",
                "code": "1-260203",
                "groups": "2 гурӯҳ",
                "forms": [
                    {"name": "Рӯзона", "free_seats": None, "paid_seats": None, "contract_fee_tjs": None},
                ],
            },
            {
                "slug": "innovative-management",
                "name": "Менеҷменти инноватсионӣ",
                "study_language": "Русӣ",
                "code": "1-26020203",
                "groups": "1 гурӯҳ",
                "forms": [
                    {"name": "Рӯзона", "free_seats": None, "paid_seats": None, "contract_fee_tjs": None},
                ],
            },
        ],
    },
    {
        "slug": "production",
        "name": "Кафедраи Соҳибкори ва иқтисодиёти соҳавӣ",
        "description": "Ташкили истеҳсолот дар соҳаҳои энергетика, саноати сабук ва хӯрокворӣ.",
        "specialties": [
            {
                "slug": "production-organization-energy",
                "name": "Иқтисодиёт ва ташкили истеҳсолот (энергетика)",
                "study_language": "Тоҷикӣ",
                "code": "1-27010110",
                "groups": "4 гурӯҳ",
                "forms": [
                    {"name": "Рӯзона", "free_seats": None, "paid_seats": None, "contract_fee_tjs": None},
                ],
            },
            {
                "slug": "production-organization-light-industry",
                "name": "Иқтисодиёт ва ташкили истеҳсолот (саноати сабук)",
                "study_language": "Тоҷикӣ",
                "code": "1-27010116",
                "groups": "1 гурӯҳ",
                "forms": [
                    {"name": "Рӯзона", "free_seats": None, "paid_seats": None, "contract_fee_tjs": None},
                ],
            },
            {
                "slug": "production-organization-food",
                "name": "Иқтисодиёт ва ташкили истеҳсолот (саноати хӯрокворӣ)",
                "study_language": "Тоҷикӣ",
                "code": "1-27010120",
                "groups": "1 гурӯҳ",
                "forms": [
                    {"name": "Рӯзона", "free_seats": None, "paid_seats": None, "contract_fee_tjs": None},
                ],
            },
        ],
    },
]
