from odoo import http, fields
from odoo.addons.petcare_foundation.controllers.website import PetcareWebsite
from odoo.http import request
from odoo.exceptions import ValidationError
from werkzeug.exceptions import NotFound
import math


class PetProfilePortal(PetcareWebsite):

    @http.route("/petcare/pets", type="http", auth="user",
                website=True, methods=["GET"])
    def pets(self, **kwargs):
        return request.redirect("/my/pets")

    def _pets(self):
        return request.env["petcare.pet"].with_context(active_test=False)

    def _owned_pet(self, pet_id):
        pet = self._pets().search([
            ("id", "=", pet_id),
            ("customer_id", "=", request.env.user.partner_id.id),
        ], limit=1)
        if not pet:
            raise NotFound()
        return pet

    @http.route("/my/pets", type="http", auth="user", website=True)
    def pet_list(self, **kwargs):
        pets = self._pets().search([
            ("customer_id", "=", request.env.user.partner_id.id),
        ])
        return request.render(
            "petcare_pet_profile.portal_pet_list",
            {"pets": pets},
        )

    @http.route("/my/pets/new", type="http", auth="user",
                website=True, methods=["GET"])
    def pet_new(self, **kwargs):
        return request.render(
            "petcare_pet_profile.portal_pet_form",
            {"pet": False, "error": False, "values": {}},
        )

    @http.route("/my/pets/<int:pet_id>/edit", type="http",
                auth="user", website=True, methods=["GET"])
    def pet_edit(self, pet_id, **kwargs):
        pet = self._owned_pet(pet_id)
        values = {
            key: pet[key] or ""
            for key in (
                "name", "species", "breed", "gender",
                "birth_date", "weight_kg", "coat_type", "note",
            )
        }
        return request.render(
            "petcare_pet_profile.portal_pet_form",
            {"pet": pet, "error": False, "values": values},
        )

    @http.route("/my/pets/save", type="http", auth="user",
                website=True, methods=["POST"], csrf=True)
    def pet_save(self, pet_id=None, **post):
        try:
            pet = self._owned_pet(int(pet_id)) if pet_id else False
        except ValueError:
            raise NotFound()

        try:
            weight = float(post.get("weight_kg", "0"))
            if not math.isfinite(weight) or weight <= 0:
                raise ValidationError("Cân nặng phải lớn hơn 0.")

            vals = {
                "name": post.get("name", "").strip(),
                "species": post.get("species"),
                "breed": post.get("breed", "").strip(),
                "gender": post.get("gender") or False,
                "birth_date": fields.Date.to_date(
                    post.get("birth_date")
                ) if post.get("birth_date") else False,
                "weight_kg": weight,
                "coat_type": post.get("coat_type") or False,
                "note": post.get("note", ""),
            }

            with request.env.cr.savepoint():
                if pet:
                    pet.write(vals)
                else:
                    vals["customer_id"] = request.env.user.partner_id.id
                    self._pets().create(vals)

        except (ValueError, ValidationError):
            return request.render(
                "petcare_pet_profile.portal_pet_form",
                {
                    "pet": pet,
                    "error": "Thông tin không hợp lệ. Vui lòng kiểm tra lại.",
                    "values": post,
                },
            )

        return request.redirect("/my/pets")

    @http.route("/my/pets/<int:pet_id>/archive", type="http",
                auth="user", website=True, methods=["POST"], csrf=True)
    def pet_archive(self, pet_id, **post):
        pet = self._owned_pet(pet_id)
        pet.write({"active": False})
        return request.redirect("/my/pets")