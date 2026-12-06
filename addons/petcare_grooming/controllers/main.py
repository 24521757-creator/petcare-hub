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
    def grooming_book(self, **kwargs):
        partner = request.env.user.partner_id
        pets = request.env["petcare.pet"].sudo().search([
            ("customer_id", "=", partner.id),
            ("active", "=", True),
        ])
        slots = request.env["petcare.timeslot"].sudo().search([
            ("active", "=", True),
            ("start_datetime", ">", fields.Datetime.now()),
        ])
        slots = slots.filtered(lambda slot: slot.is_available)

        return request.render("petcare_grooming.grooming_booking_form", {
            "error": False,
            "pets": pets,
            "slots": slots,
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
            })

        return request.render("petcare_grooming.grooming_booking_success", {
            "booking": booking,
        })