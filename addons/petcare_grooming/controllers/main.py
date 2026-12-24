from odoo import fields, http
from odoo.http import request
from odoo.exceptions import UserError, ValidationError
from werkzeug.exceptions import BadRequest, Forbidden


class GroomingBookingController(http.Controller):

    @http.route(
        "/grooming/book",
        type="http",
        auth="user",
        website=True,
        methods=["GET"],
    )
    def grooming_book(self, pet_id=None, **kwargs):
        partner = request.env.user.partner_id
        pet_domain = [
            ("customer_id", "=", partner.id),
            ("active", "=", True),
        ]
        if kwargs.get("species") in ("dog", "cat"):
            pet_domain.append(("species", "=", kwargs["species"]))
        pets = request.env["petcare.pet"].sudo().search(pet_domain)
        try:
            selected_pet_id = int(pet_id)
        except (TypeError, ValueError):
            selected_pet_id = None
        if selected_pet_id not in pets.ids:
            selected_pet_id = None

        slots = request.env["petcare.timeslot"].sudo().search([
            ("active", "=", True),
            ("start_datetime", ">", fields.Datetime.now()),
        ])
        slots = slots.filtered(lambda slot: slot.is_available)

        return request.render("petcare_grooming.grooming_booking_form", {
            "error": False,
            "pets": pets,
            "slots": slots,
            "selected_pet_id": selected_pet_id,
        })

    @http.route(
        "/grooming/estimate",
        type="http",
        auth="user",
        website=True,
        methods=["GET"],
    )
    def grooming_estimate(self, pet_id=None, service_id=None, **kwargs):
        try:
            pet_id = int(pet_id)
            service_id = int(service_id)
        except (TypeError, ValueError):
            return request.make_json_response(
                {"error": "Chưa chọn thú cưng và dịch vụ."}, status=400
            )

        partner = request.env.user.partner_id
        pet = request.env["petcare.pet"].sudo().browse(pet_id).exists()
        if not pet or not pet.active or pet.customer_id.id != partner.id:
            return request.make_json_response(
                {"error": "Hồ sơ thú cưng không hợp lệ."}, status=403
            )

        service = request.env["product.template"].sudo().browse(service_id).exists()
        if (
            not service
            or not service.active
            or service.type != "service"
            or service.petcare_duration_minutes <= 0
        ):
            return request.make_json_response(
                {"error": "Dịch vụ Grooming không hợp lệ."}, status=400
            )

        currency = request.env.company.currency_id
        try:
            rule = request.env["petcare.service.price"].sudo()._get_applicable_rule(
                service, pet, currency, fields.Date.context_today(pet)
            )
        except (UserError, ValidationError) as exc:
            return request.make_json_response({"error": str(exc)}, status=400)

        return request.make_json_response({
            "price": rule.price,
            "currency_symbol": currency.symbol or currency.name,
        })

    @http.route(
        "/grooming/book",
        type="http",
        auth="user",
        website=True,
        methods=["POST"],
        csrf=True,
    )
    def grooming_book_submit(self, pet_id=None, timeslot_id=None,
                             note=None, **kwargs):
        try:
            pet_id = int(pet_id)
            timeslot_id = int(timeslot_id)
        except (TypeError, ValueError):
            raise BadRequest()

        partner = request.env.user.partner_id
        pet = request.env["petcare.pet"].sudo().browse(pet_id).exists()
        if not pet or not pet.active or pet.customer_id.id != partner.id:
            raise Forbidden()

        slot = request.env["petcare.timeslot"].sudo().browse(timeslot_id).exists()
        if not slot or not slot.active or slot.start_datetime <= fields.Datetime.now():
            raise BadRequest()

        try:
            booking = request.env["petcare.booking"].sudo().create({
                "pet_id": pet.id,
                "timeslot_id": slot.id,
                "note": note or "",
            })
        except (UserError, ValidationError) as exc:
            pets = request.env["petcare.pet"].sudo().search([
                ("customer_id", "=", partner.id),
                ("active", "=", True),
            ])
            slots = request.env["petcare.timeslot"].sudo().search([
                ("active", "=", True),
                ("start_datetime", ">", fields.Datetime.now()),
            ])
            slots = slots.filtered(lambda item: item.is_available)
            return request.render("petcare_grooming.grooming_booking_form", {
                "pets": pets,
                "slots": slots,
                "error": str(exc),
                "selected_pet_id": pet.id,
            })

        return request.render("petcare_grooming.grooming_booking_success", {
            "booking": booking,
        })
