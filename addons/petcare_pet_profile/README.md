# PetCare Hub - Pet Profile (NH08 / UC04)

## Environment

- Odoo 19 Community
- Module: petcare_pet_profile
- Version: 19.0.1.0.0
- Dependencies: petcare_foundation, portal, website

## Features

- Create and edit pet profiles.
- Archive pet profiles instead of permanent deletion.
- Customer-specific access control.
- Server-side data validation.
- Website integration with PetCare Hub.

## Integration contract

Model: petcare.pet
Database table: petcare_pet

| Field | Type / Values |
| --- | --- |
| name | Char, required |
| customer_id | Many2one res.partner, required |
| species | dog, cat |
| breed | Char |
| gender | male, female |
| birth_date | Date |
| weight_kg | Float, greater than zero |
| coat_type | short, long, curly, hairless |
| note | Text |
| active | Boolean |
| image_1920 | Image |

## Security

- Portal customers can create, read and update their own pets.
- Portal customers cannot change pet ownership.
- Portal customers cannot permanently delete pets.
- Internal staff have read access.
- Administrators have read, create and write access.
- Archived pets remain available to their owners.

## Website routes

- GET /petcare/pets redirects to /my/pets
- GET /my/pets
- GET /my/pets/new
- GET /my/pets/<id>/edit
- POST /my/pets/save
- POST /my/pets/<id>/archive

## Installation

After the feature branch is reviewed and merged:

    git checkout main
    git pull origin main
    docker compose stop odoo
    docker compose run --rm --no-deps odoo odoo -d petcare_hub -i petcare_pet_profile --stop-after-init --no-http
    docker compose up -d

Use -u instead of -i when upgrading an installed module.

## Grooming integration

Grooming references petcare.pet through pet_id.
Booking customer_id is related to pet_id.customer_id.
Only active pets owned by the current customer should be
available for booking.

## AI integration

AI should use petcare.pet instead of petcare.demo.pet.
Use customer_id to identify the owner.
Use species, breed, weight_kg and coat_type as input.
Handle hairless explicitly instead of mapping it to curly.

## Verification results

- ORM validation and access control: 13/13 PASS.
- Grooming installation: PASS.
- Grooming model structure checks: 10/10 PASS.
- Website functional checks: 6/6 PASS.
- Total enumerated checks: 29/29 PASS.

## Known limitations

- Website cross-customer tests used an archived pet.
- Active pet isolation was verified at ORM level.
- Full Grooming booking and payment flow was not tested.
- AI integration still requires implementation.
- Legacy demo pet records have not been migrated.
- Legacy Foundation pet routes require integration review.
- Login and 404 pages still use the default Odoo theme.
- NaN and infinity were not separately tested through ORM.
