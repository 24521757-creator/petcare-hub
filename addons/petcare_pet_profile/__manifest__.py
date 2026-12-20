{
    "name": "PetCare Hub - Pet Profile",
    "version": "19.0.1.0.0",
    "summary": "Quan ly ho so thu cung - UC04 / NH08",
    "category": "Website",
    "depends": ["petcare_foundation", "portal", "website"],
    "data": [
        "security/ir.model.access.csv",
        "security/pet_security.xml",
        "views/pet_views.xml",
        "views/portal_templates.xml",
    ],
    "assets": {"web.assets_frontend": ["petcare_pet_profile/static/src/css/pet_photo.css"]},
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}
