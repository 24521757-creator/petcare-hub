{
    'name': 'PetCare Hub - Hồ sơ chuẩn và trợ lý gợi ý',
    'version': '19.0.1.0.0',
    'license': 'LGPL-3',
    'depends': ['petcare_pet_profile', 'petcare_grooming', 'petcare_ai_assistant'],
    'data': ['security/ir.model.access.csv', 'security/chat_security.xml', 'views/profile_advice.xml', 'views/chat_history.xml', 'views/website_assistant.xml'],
    'installable': True,
}
