{
    "name": "PetCare Hub - Grooming",
    "version": "19.0.1.0.3",
    "depends": ["website_sale", "payment", "petcare_pet_profile"],
    "data": [
    "security/ir.model.access.csv",
    "data/booking_sequence.xml",
    "data/booking_cron.xml",
    "views/product_template_views.xml",
    "views/booking_views.xml",
    "views/timeslot_views.xml",
    "views/service_price_views.xml",
    "views/website_booking_templates.xml",
    ],
    "assets": {"web.assets_frontend": [
        "petcare_grooming/static/src/css/booking_picker.css",
        "petcare_grooming/static/src/js/slot_picker.js",
    ]},
    "installable": True,
    "license": "LGPL-3",
}
