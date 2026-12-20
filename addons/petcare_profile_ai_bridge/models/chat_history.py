from odoo import fields, models


class PetcareChatConversation(models.Model):
    _name = 'petcare.chat.conversation'
    _description = 'Lịch sử tư vấn PetCare'
    _order = 'write_date desc, id desc'
    _rec_name = 'customer_id'

    customer_id = fields.Many2one('res.partner', required=True, ondelete='restrict', index=True)
    pet_id = fields.Many2one('petcare.pet', ondelete='restrict', index=True)
    company_id = fields.Many2one('res.company', required=True, index=True)
    message_ids = fields.One2many('petcare.chat.message', 'conversation_id', string='Các lượt tư vấn')


class PetcareChatMessage(models.Model):
    _name = 'petcare.chat.message'
    _description = 'Lượt tư vấn PetCare'
    _order = 'create_date, id'

    conversation_id = fields.Many2one('petcare.chat.conversation', required=True, ondelete='cascade', index=True)
    company_id = fields.Many2one(related='conversation_id.company_id', store=True, index=True)
    question = fields.Text(string='Khách hỏi')
    answer = fields.Text(string='Trợ lý trả lời')
    status = fields.Selection([('catalog', 'Sản phẩm tham khảo'), ('verified', 'Đã kiểm tra theo hồ sơ'),
                               ('none', 'Không có sản phẩm phù hợp'), ('answer', 'Hỏi đáp'),
                               ('error', 'Không trả lời được')], required=True, string='Trạng thái')
    product_ids = fields.Many2many('product.template', string='Sản phẩm đã hiện')
